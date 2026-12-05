"""GlucoPakistan educational public-statistics API. No personal health data."""
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
app=FastAPI(title="GlucoPakistan public data API",version="1.0.0")
ROOT=Path(__file__).resolve().parent
@app.get("/",include_in_schema=False)
def home():
    return FileResponse(ROOT/"index.html")
@app.get("/api/health")
def health():
    return {"status":"ok","scope":"public statistics only"}
@app.get("/api/statistics")
def statistics():
    return {"country":"Pakistan","edition":11,"year":2024,"adults_with_diabetes_million":34.5,"age_standardised_prevalence_percent":31.4,"age_range":"20-79","projected_2050_million":70.2,"impaired_fasting_glucose_million":10.1,"impaired_glucose_tolerance_million":11.2,"source":"https://diabetesatlas.org/data-by-location/country/pakistan/","verification":"Figures transcribed from supplied project brief; independent verification pending."}
@app.get("/api/resources")
def resources():
    return {"resources":[{"name":"IDF Pakistan","url":"https://diabetesatlas.org/data-by-location/country/pakistan/"},{"name":"WHO diabetes","url":"https://www.who.int/news-room/fact-sheets/detail/diabetes"},{"name":"MedlinePlus","url":"https://medlineplus.gov/diabetes.html"},{"name":"Punjab Health Department","url":"https://pshealthpunjab.gov.pk/"}]}
