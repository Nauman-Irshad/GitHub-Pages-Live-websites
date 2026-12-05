from pathlib import Path
import json, math, re, importlib.util
from collections import Counter
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
app=FastAPI(title="Research Portfolio API",version="1.0")
app.add_middleware(CORSMiddleware,allow_origins=["https://nauman-irshad.github.io"],allow_methods=["GET","POST"],allow_headers=["Content-Type"])
NAMES=["cardiorisk","dermascreen","diabetes-pakistan","psl2urdu-clinic","sehatagent-ai","rescuefuel-ai","distillery-ai","decisiontrail","voicewall"]
def folder(n):
    if n not in NAMES: raise HTTPException(404,"Unknown project")
    return HERE/"projects"/n if n in NAMES[-3:] else ROOT/n
def read(n,filename):
    return json.loads((folder(n)/filename).read_text())
MODELS={n:read(n,"results.json" if n=="rescuefuel-ai" else "data/ml-model.json") for n in NAMES}
METRICS={n:read(n,"results.json" if n=="rescuefuel-ai" else "data/ml-results.json") for n in NAMES}
def tree(x,t):
    while "feature" in t: t=t["left"] if x[t["feature"]]<=t["threshold"] else t["right"]
    return t.get("label",t.get("p"))
def scaled(x,p):
    return [(v-m)/s for v,m,s in zip(x,p["mean"],p["sd"])]
def text_predict(text,p):
    cs=p["class_counts"];vocab=set().union(*(set(c["words"]) for c in cs.values()))
    tokens=[w for w in re.findall("[a-z0-9]+",text.lower()) if w in vocab]
    if not tokens: return {"status":"no_known_tokens"}
    total=sum(c["count"] for c in cs.values())
    scores={k:math.log(c["count"]/total)+sum(math.log((c["words"].get(w,0)+1)/(c["total"]+p["vocabulary_size"])) for w in tokens) for k,c in cs.items()}
    return {"class":max(sorted(scores),key=scores.get),"known_tokens":len(tokens)}
def example(n):
    m=MODELS[n];p=m.get("parameters",m)
    if n in ("cardiorisk","diabetes-pakistan"):
        x=scaled(m["median"],m);z=m["logistic"]["intercept"]+sum(a*b for a,b in zip(x,m["logistic"]["weights"]))
        return {"example":"training-feature medians, not a patient","logistic_output":1/(1+math.exp(-z)),"tree_output":tree(x,m["tree"])}
    if n in ("dermascreen","psl2urdu-clinic"):
        x=scaled(p["median"],p)
        return {"example":"training-feature medians, not a patient or live gesture","tree_class":tree(x,p["tree"])}
    if n=="distillery-ai":
        p=m["student"];x=scaled(p["med"],p)
        return {"example":"Iris feature medians","student_class":tree(x,p["tr"])}
    if n=="rescuefuel-ai":
        d,t,s,q=5,.5,40,1
        return {"example":"synthetic roadside conditions","eta_minutes":round(sum(a*b for a,b in zip([1,d/20,t,s/60,q/3,3*d/s],m["weights"])),2)}
    samples={"decisiontrail":"we decided to approve the design","voicewall":"set my alarm for seven tomorrow","sehatagent-ai":"evidence based practice vaccine prevention"}
    return {"example":samples[n],**text_predict(samples[n],p)}
@app.get("/")
@app.get("/health")
def health():
    return {"status":"ok","projects":NAMES,"scope":"research and competition demos"}
@app.get("/api/{name}/model-results")
def results(name:str):
    folder(name)
    return METRICS[name]
@app.get("/api/{name}/demo")
def demo(name:str):
    folder(name)
    return {"project":name,"status":"ok","result":example(name),"clinical_use":False,"scope":"fixed benchmark example only"}
def mount(name,path):
    spec=importlib.util.spec_from_file_location("project_"+name.replace("-","_"),path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    app.mount("/services/"+name,module.app)
for n,p in {"dermascreen":"backend.py","diabetes-pakistan":"backend.py","sehatagent-ai":"backend.py","distillery-ai":"backend/main.py","decisiontrail":"backend/main.py","voicewall":"backend/main.py"}.items():
    mount(n,folder(n)/p)

# Public competition API: least privilege, bounded resource usage, no browser secrets.
import time, asyncio
from collections import OrderedDict, deque
from fastapi import Request
from fastapi.responses import Response

MAX_CLIENTS=2048
WINDOW=60
PER_CLIENT=60
GLOBAL_LIMIT=300
clients=OrderedDict()
global_requests=deque()
slots=asyncio.Semaphore(8)
ORIGIN="https://nauman-irshad.github.io"
PUBLIC_GET={"/","/health","/docs","/openapi.json","/redoc",
    "/services/dermascreen/api/v1/health","/services/dermascreen/api/v1/model-info","/services/dermascreen/api/v1/demo",
    "/services/diabetes-pakistan/api/health","/services/diabetes-pakistan/api/statistics","/services/diabetes-pakistan/api/resources",
    "/services/sehatagent-ai/api/health","/services/sehatagent-ai/api/facilities","/services/sehatagent-ai/facilities",
    "/services/sehatagent-ai/api/stats","/services/sehatagent-ai/api/helplines","/services/sehatagent-ai/helplines","/services/sehatagent-ai/api/navigation",
    "/services/distillery-ai/health","/services/decisiontrail/health","/services/voicewall/health"}
PUBLIC_POST={"/services/distillery-ai/api/roi","/services/decisiontrail/api/analyze","/services/voicewall/api/parse"}
def allowed(path,method):
    return (method in ("GET","HEAD") and (path in PUBLIC_GET or path in {"/api/"+n+"/"+a for n in NAMES for a in ("demo","model-results")})) or (method=="POST" and path in PUBLIC_POST)

@app.middleware("http")
async def protect(request:Request,call_next):
    def finish(response):
        for k,v in {"X-Content-Type-Options":"nosniff","X-Frame-Options":"DENY","Referrer-Policy":"no-referrer","Permissions-Policy":"camera=(), microphone=(), geolocation=()","Strict-Transport-Security":"max-age=31536000","Cache-Control":"no-store"}.items():
            response.headers[k]=v
        if request.url.path not in ("/docs","/redoc"):
            response.headers["Content-Security-Policy"]="default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
        if request.headers.get("origin")==ORIGIN:
            response.headers["Access-Control-Allow-Origin"]=ORIGIN
            response.headers["Vary"]="Origin"
        return response
    def reject(code,msg):
        return finish(JSONResponse({"detail":msg},status_code=code))
    origin=request.headers.get("origin")
    if origin and origin!=ORIGIN: return reject(403,"Origin not allowed")
    method=request.method
    if method=="OPTIONS":
        if origin!=ORIGIN or not allowed(request.url.path,request.headers.get("access-control-request-method","")): return reject(403,"Preflight denied")
        return finish(Response(status_code=204,headers={"Access-Control-Allow-Methods":"GET, POST, HEAD","Access-Control-Allow-Headers":"Content-Type","Access-Control-Max-Age":"600"}))
    if not allowed(request.url.path,method): return reject(404,"Endpoint unavailable")
    if len(request.scope.get("query_string",b""))>1024: return reject(414,"Query too long")
    # Do not trust arbitrary caller-supplied forwarded-IP headers.
    key=request.client.host if request.client else "unknown"
    now=time.monotonic()
    while global_requests and global_requests[0]<=now-WINDOW: global_requests.popleft()
    if len(global_requests)>=GLOBAL_LIMIT: return reject(429,"Rate limit reached")
    q=clients.setdefault(key,deque())
    clients.move_to_end(key)
    if len(clients)>MAX_CLIENTS: clients.popitem(last=False)
    while q and q[0]<=now-WINDOW: q.popleft()
    if len(q)>=PER_CLIENT: return reject(429,"Rate limit reached")
    q.append(now);global_requests.append(now)
    if method=="POST":
        if request.headers.get("content-type","").split(";")[0].strip().lower()!="application/json": return reject(415,"JSON required")
        try:
            declared=int(request.headers.get("content-length","0"))
        except ValueError: return reject(400,"Invalid length")
        if declared<0 or declared>32768: return reject(413,"Request too large")
        body=bytearray()
        try:
            async with asyncio.timeout(8):
                async for chunk in request.stream():
                    body.extend(chunk)
                    if len(body)>32768: return reject(413,"Request too large")
        except TimeoutError: return reject(408,"Request timeout")
        # Starlette replays cached request body to downstream ASGI.
        request._body=bytes(body)
    try:
        await asyncio.wait_for(slots.acquire(),timeout=1)
    except TimeoutError: return reject(503,"Service busy")
    try:
        response=await call_next(request)
        return finish(response)
    except Exception:
        return reject(500,"Request could not be completed")
    finally:
        slots.release()
