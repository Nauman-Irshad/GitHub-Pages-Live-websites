from pathlib import Path
import json, math, re, importlib.util
from collections import Counter
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
app=FastAPI(title="Research Portfolio API",version="1.0")
app.add_middleware(CORSMiddleware,allow_origins=["https://nauman-irshad.github.io","http://localhost:8000"],allow_methods=["GET","POST"],allow_headers=["Content-Type"])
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
