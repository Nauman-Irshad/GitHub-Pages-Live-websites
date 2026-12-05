"""Independent SehatAgent public directory API. No patient data accepted."""
from fastapi import FastAPI, Query
app = FastAPI(title="SehatAgent Directory API", version="0.1.0")
SOURCE = "https://zakat.punjab.gov.pk/provincial-level-hospitals"
GROUPS = {
"Lahore": ["Mayo Hospital", "Jinnah Hospital", "Services Hospital", "Sir Ganga Ram Hospital", "Lahore General Hospital", "Punjab Institute of Cardiology", "Children Hospital, Institute of Child Health"],
"Rawalpindi": ["Benazir Bhutto Hospital", "Rawalpindi Institute of Cardiology", "Cantonment General Hospital"],
"Faisalabad": ["Allied Hospital", "Faisalabad Institute of Cardiology", "PINUM Cancer Hospital"],
"Multan": ["Nishtar Hospital", "Children Hospital Complex"],
"Sahiwal": ["District Headquarter Hospital"], "Rahim Yar Khan": ["Sheikh Zayed Hospital"],
"Bahawalpur": ["Bahawal Victoria Hospital", "Institute of Nuclear Medicine and Oncology (BINO)"],
"Sargodha": ["District Headquarter Hospital"], "Gujrat": ["Kidney Center Gujrat"]}
@app.get("/")
def root():
    return {"status":"ok","mode":"public directory prototype","docs":"/docs"}
@app.get("/facilities")
def facilities(city: str = Query("", max_length=80), q: str = Query("", max_length=100)):
    rows = [{"city":c,"name":n,"source":SOURCE} for c, names in GROUPS.items() for n in names if (not city or city.casefold()==c.casefold()) and q.casefold() in (n+" "+c).casefold()]
    return {"count":len(rows),"facilities":rows,"snapshot":"2026-12-06","note":"Confirm availability directly; not live capacity."}
@app.get("/helplines")
def helplines():
    return {"emergency":{"number":"1122","source":"https://www.rescue.gov.pk/"},"health":{"number":"1033","source":"https://pshealthpunjab.gov.pk/"}}
