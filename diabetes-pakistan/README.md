# GlucoPakistan
Independent educational prototype based on the supplied Diabetes in Pakistan fact sheet. Dark navy, violet and cyan dashboard; animated national charts; session-only glucose journal, synthetic examples and CSV export. No medical risk scoring, diagnosis or medication advice. No journal data is transmitted to the backend.
## Deploy
GitHub Pages serves index.html in diabetes-pakistan/. Python hosting is separate. From this folder: pip install -r requirements.txt; uvicorn backend:app --host 0.0.0.0 --port 8000. On a cloud host set root directory diabetes-pakistan, build pip install -r requirements.txt, start uvicorn backend:app --host 0.0.0.0 --port $PORT.
API endpoints: /api/health, /api/statistics, /api/resources, /docs. The frontend checks backend status on Python hosting; chart figures are embedded from the brief.
## Limitations
Primary IDF country report could not be independently accessed. Figures are attributed to the supplied brief and must be verified before publication as confirmed statistics. Cost and mortality estimates are secondary reports. No live backend host was provisioned or browser rendering tested.
