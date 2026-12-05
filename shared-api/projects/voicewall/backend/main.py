"""VoiceWall prototype API: explicit-time parsing and overlap checks; no LLM or storage."""
import os
import re
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

app = FastAPI(title='VoiceWall API', version='0.1.0')
app.add_middleware(CORSMiddleware, allow_origins=os.getenv('ALLOWED_ORIGINS', 'https://nauman-irshad.github.io,http://localhost:8000').split(','), allow_methods=['GET','POST'], allow_headers=['Content-Type'])

class Plan(BaseModel):
    text: str = Field(max_length=20000)

def minute(s):
    m = re.fullmatch(r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?', s.strip(), re.I)
    if not m: return None
    h, n, a = int(m[1]), int(m[2] or 0), (m[3] or '').lower()
    if n > 59 or h > 23 or (a and not 1 <= h <= 12) or (not a and not m[2]): return None
    if a: h = h % 12 + (12 if a == 'pm' else 0)
    return 60*h+n

@app.get('/health')
def health():
    return {'status':'ok','service':'voicewall','llm_enabled':False}

@app.post('/api/parse')
def parse(plan: Plan):
    tasks, unparsed = [], []
    for line in re.split(r'[\n;,]+', plan.text):
        line = line.strip()
        if not line: continue
        m = re.fullmatch(r'(.+?)\s+(?:at|from|by)\s+(\d{1,2}(?::\d{2})?\s*(?:am|pm)?)(?:\s+(?:to|until)\s+(\d{1,2}(?::\d{2})?\s*(?:am|pm)?))?',line,re.I)
        if not m: unparsed.append(line); continue
        start = minute(m[2]); end = minute(m[3]) if m[3] else (min(1439,start+30) if start is not None else None)
        if start is None or end is None or end <= start: unparsed.append(line); continue
        tasks.append({'title':m[1].strip()[:90],'start':start,'end':end,'done':False})
    clashes = [{'first':a['title'],'second':b['title']} for i,a in enumerate(tasks) for b in tasks[i+1:] if max(a['start'],b['start']) < min(a['end'],b['end'])]
    return {'tasks':tasks,'unparsed':unparsed,'clashes':clashes,'requires_review':True}
