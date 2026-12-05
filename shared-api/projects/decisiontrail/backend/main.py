"""Stateless explicit-marker extraction API; no model calls or storage."""
import re
import json
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title="DecisionTrail prototype", version="0.1.0")
app.add_middleware(CORSMiddleware,
    allow_origins=[x.strip() for x in os.getenv("ALLOWED_ORIGINS", "https://nauman-irshad.github.io,http://localhost:8000").split(",") if x.strip()],
    allow_methods=["GET", "POST"], allow_headers=["Content-Type"])

class Chat(BaseModel):
    text: str = Field(max_length=1000000)

def parse(raw):
    try:
        j = json.loads(raw)
        rows = j if isinstance(j, list) else j.get("messages") if isinstance(j, dict) else None
    except ValueError:
        rows = None
    if isinstance(rows, list):
        result = []
        for i, m in enumerate(rows[:10000], 1):
            if not isinstance(m, dict): continue
            author = m.get("author")
            content = m.get("content")
            text = content if isinstance(content, str) else m.get("text")
            if not text and isinstance(content, dict) and isinstance(content.get("parts"), list):
                text = " ".join(str(p) for p in content["parts"])
            if text:
                result.append(dict(id=i, speaker=str(m.get("speaker") or (author.get("name") if isinstance(author, dict) else None) or m.get("role") or "Unknown"), date=str(m.get("date") or m.get("timestamp") or ""), text=str(text).strip()))
        return result
    result = []
    for i, line in enumerate([x for x in raw.splitlines() if x.strip()][:10000], 1):
        m = re.match(r"^(?:\[([^\]]+)\]\s*)?([^:]{1,70}):\s*(.*)$", line)
        result.append(dict(id=i, speaker=m[2] if m else "Unknown", date=(m[1] or "") if m else "", text=m[3] if m else line))
    return result

def extract(raw):
    messages, ledger, questions, active = parse(raw), [], [], {}
    for m in messages:
        x = re.match(r"^(DECISION|DECIDED|APPROVED|SUPERSEDE|REVERSE|OPEN)\s*\[([^\]]+)\]\s*:\s*(.+)$", m["text"], re.I)
        if not x:
            if m["text"].endswith("?"): questions.append(dict(text=m["text"], source=m["id"]))
            continue
        kind, topic, body = x[1].upper(), x[2].strip(), x[3]
        key = topic.lower()
        parts = re.split(r"\s*\|\s*", body)
        d = dict(id=len(ledger)+1, topic=topic, text=parts[0], status="open" if kind in ("OPEN","REVERSE") else "active", speaker=m["speaker"], date=m["date"], reason="", alternatives="", evidence=[m["id"]], supersededBy=None)
        for p in parts[1:]:
            a = re.match(r"^(reason|alternatives):\s*(.*)$", p, re.I)
            if a: d[a[1].lower()] = a[2]
        prev = active.get(key)
        if prev and kind in ("REVERSE","SUPERSEDE"):
            prev["status"] = "reversed" if kind == "REVERSE" else "superseded"
            prev["evidence"].append(m["id"])
            prev["supersededBy"] = d["id"]
            del active[key]
        elif prev and d["status"] == "active":
            d["status"] = "open"
            d["reason"] += ("; " if d["reason"] else "") + f"Possible conflict with D{prev['id']} — review manually"
        if d["status"] == "active": active[key] = d
        ledger.append(d)
    return dict(messages=messages, ledger=ledger, questions=questions, engine="explicit-marker parser")

@app.get("/health")
def health():
    return {"status":"ok", "service":"decisiontrail", "llm_enabled":False}

@app.post("/api/analyze")
def analyze(chat: Chat):
    return extract(chat.text)
