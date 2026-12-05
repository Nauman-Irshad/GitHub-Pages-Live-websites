"""PSL2Urdu research readiness API. Fails closed; no sign model or clinical claims."""
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
app=FastAPI(title="PSL2Urdu Clinic Prototype",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=[s.strip() for s in os.getenv("ALLOWED_ORIGINS","https://nauman-irshad.github.io,http://localhost:8000").split(",") if s.strip()],allow_methods=["GET","POST"],allow_headers=["Content-Type"])
class Sequence(BaseModel):
    frames: list[list[float]]=Field(max_length=120)
@app.get("/health")
def health():
    return {"service":"psl2urdu-clinic","status":"ok","model_ready":False,"mode":"manual-only"}
@app.get("/vocabulary")
def vocab():
    return {"reviewed":False,"phrases":[{"id":0,"group":"Pain","english":"I have pain","urdu":"مجھے درد ہے"},{"id":1,"group":"Pain","english":"Fever","urdu":"بخار"},{"id":2,"group":"Pain","english":"Cough","urdu":"کھانسی"},{"id":3,"group":"Pain","english":"Vomiting","urdu":"الٹی"},{"id":4,"group":"Pain","english":"Dizziness","urdu":"چکر"},{"id":5,"group":"Body","english":"Head","urdu":"سر"},{"id":6,"group":"Body","english":"Stomach","urdu":"پیٹ"},{"id":7,"group":"Body","english":"Chest","urdu":"سینہ"},{"id":8,"group":"Body","english":"Tooth","urdu":"دانت"},{"id":9,"group":"Time","english":"Since yesterday","urdu":"کل سے"},{"id":10,"group":"Time","english":"Since many days","urdu":"کئی دنوں سے"},{"id":11,"group":"Medicine","english":"I am allergic to medicine","urdu":"مجھے دوا سے الرجی ہے"},{"id":12,"group":"Medicine","english":"I take medicine","urdu":"میں دوا لیتا ہوں"},{"id":13,"group":"Family","english":"I am pregnant","urdu":"میں حاملہ ہوں"},{"id":14,"group":"Family","english":"My child is sick","urdu":"میرا بچہ بیمار ہے"},{"id":15,"group":"Control","english":"Yes","urdu":"ہاں"},{"id":16,"group":"Control","english":"No","urdu":"نہیں"},{"id":17,"group":"Control","english":"Repeat","urdu":"دوبارہ"},{"id":18,"group":"Control","english":"I do not understand","urdu":"مجھے سمجھ نہیں آیا"},{"id":19,"group":"Control","english":"I need an interpreter","urdu":"مجھے مترجم چاہیے"}]}
@app.post("/predict")
def predict(seq:Sequence):
    raise HTTPException(status_code=503,detail={"reason":"No validated model is installed","message_en":"Not sure, please call a qualified interpreter","message_ur":"یقین نہیں ہے، براہ کرم مستند مترجم کو بلائیں"})
