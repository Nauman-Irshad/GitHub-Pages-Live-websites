# CardioRisk research prototype

Static educational website based on the uploaded CardioRisk screening/deployment guide. The public website **does not calculate clinical risk bands or percentages**. It offers a local form with current-symptom warning, fictional example, information completeness, a clinician discussion sheet, English-only interface, and print/text export. No localStorage, analytics, or health-input upload is implemented in the frontend. No clinical claims.

## Run locally

Serve this folder with `python -m http.server 8000`. Open http://localhost:8000. The optional backend can run separately: from backend/ install requirements with `pip install -r requirements.txt`; run `uvicorn main:app --host 127.0.0.1 --port 8080`. The API health check can be accessed from the website by entering http://127.0.0.1:8080. The assessment endpoint rejects score requests (503) and the readiness endpoint intentionally reports not ready. No database or trained model is included.

## Hosting
GitHub Pages serves the static site only. For separate API hosting use backend/Dockerfile and configure ALLOWED_ORIGINS for approved frontend origins. Do not expose health endpoints to real patient use without clinical/regulatory review, input and proxy limits, security testing, monitoring, and a validated region-appropriate risk engine. No secrets or health records should be committed.

## Clinical gates
Choose an appropriate validated score with a clinician, implement exactly as published, reproduce worked examples, evaluate local population fit, calibration, subgroup results and lab/no-lab mode. Document limitations, consent, review and sign-off before any clinical use. No measured performance or risk estimates are claimed.

## Public dataset
The real UCI Cleveland subset (303 records, 14 attributes) is provided in data/cleveland.csv and data/cleveland.json; provenance and limitations are in data/metadata.json. The browser dashboard computes descriptive summaries from JSON. No predictive clinical model has been fitted or validated.
