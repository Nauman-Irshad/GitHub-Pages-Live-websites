"""Public directory API and static frontend. No patient data or real bookings."""
import json
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "facilities.json").read_text(encoding="utf-8"))
app = FastAPI(title="SehatAgent Directory API", version="0.2.0")
@app.get("/", include_in_schema=False)
def website():
    return FileResponse(ROOT / "index.html")
@app.get("/facilities.json", include_in_schema=False)
def dataset():
    return FileResponse(ROOT / "facilities.json", media_type="application/json")
@app.get("/api/health")
def health():
    return {"status":"ok","mode":"public directory prototype","llm_connected":False}
@app.get("/api/facilities")
@app.get("/facilities")
def facilities(city: str = Query("", max_length=80), q: str = Query("", max_length=100)):
    rows = [f for f in DATA["facilities"] if (not city or city.casefold()==f["city"].casefold()) and q.casefold() in (f["name"]+" "+f["city"]).casefold()]
    return {"count":len(rows),"facilities":rows,"source":DATA["source"],"note":DATA["note"]}
@app.get("/api/stats")
def stats():
    counts = {}
    for f in DATA["facilities"]:
        counts[f["city"]] = counts.get(f["city"], 0) + 1
    return {"total":sum(counts.values()),"cities":len(counts),"by_city":counts,"scope":"Selected listings, not all hospitals"}
@app.get("/api/helplines")
@app.get("/helplines")
def helplines():
    return {"emergency":{"number":"1122","source":"https://www.rescue.gov.pk/"},"health":{"number":"1033","source":"https://pshealthpunjab.gov.pk/"}}
@app.get("/api/navigation")
def navigation(city: str = Query(..., max_length=80), service: Literal["general","child","heart","urgent"]="general"):
    if service == "urgent":
        return {"message":"Call Rescue 1122 in an emergency. Do not wait for this demo.","approval_required":False,"simulation":True}
    terms = {"child":"children","heart":"cardiology"}
    rows = [f for f in DATA["facilities"] if f["city"].casefold()==city.casefold() and (service=="general" or terms[service] in f["name"].casefold())]
    return {"steps":["Select requested directory","Find listed facilities","Present options for review"],"facilities":rows,"approval_required":bool(rows),"simulation":True,"note":"No medical assessment or real appointment."}
