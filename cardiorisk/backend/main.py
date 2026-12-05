"""CardioRisk research scaffold. No clinical risk engine. No health input storage."""
import os
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

app = FastAPI(title="CardioRisk — research prototype", version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=[s.strip() for s in os.getenv("ALLOWED_ORIGINS","https://nauman-irshad.github.io,http://localhost:8000").split(",") if s.strip()],allow_methods=["GET","POST"],allow_headers=["Content-Type"])

class Assessment(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)
    age: int | None = Field(default=None,ge=30,le=79)
    sex: Literal["male","female"] | None = None
    systolic_bp: float | None = Field(default=None,ge=80,le=260)
    total_cholesterol_mgdl: float | None = Field(default=None,gt=0,le=2000)
    hdl_mgdl: float | None = Field(default=None,gt=0,le=2000)
    smoker: bool | None = None
    diabetes: bool | None = None
    height_cm: float | None = Field(default=None,ge=80,le=250)
    weight_kg: float | None = Field(default=None,ge=20,le=350)
    on_bp_medication: bool | None = None
    family_history: bool | None = None
    symptoms: list[str] = Field(default_factory=list,max_length=20)

@app.exception_handler(RequestValidationError)
async def invalid(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"detail":"Invalid input. No risk estimate calculated."})

@app.get("/api/v1/health")
def health():
    return {"service":"cardiorisk","status":"ok","model_ready":False}

@app.get("/api/v1/ready")
def ready():
    raise HTTPException(503,"Clinical risk model is not selected or validated")

@app.get("/api/v1/model-info")
def model_info():
    return {"model_version":"research-scaffold-0.1","score_name":None,"model_ready":False,"clinical_use":False}

@app.post("/api/v1/assess")
def assess(data: Assessment):
    if data.symptoms:
        return {"risk_band":None,"status":"symptoms_reported","next_step":"This prototype cannot assess symptoms. If you have chest pain, shortness of breath, fainting, sudden weakness or speech trouble, seek emergency medical care now.","model_version":"research-scaffold-0.1"}
    raise HTTPException(503,detail={"risk_band":None,"message":"No validated score installed. No risk estimate can be calculated.","model_version":"research-scaffold-0.1"})
