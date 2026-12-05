# DermaScreen

Research-only image-quality prototype based on the supplied DermaScreen specification. No trained classifier, OOD filter, Grad-CAM, calibrated confidence or clinical triage is available. Do not use it for medical decisions.

## Frontend
Open index.html or serve this folder using GitHub Pages. Images are checked in browser memory and are not uploaded. The synthetic sample is a generated test pattern, not a lesion.

## Backend
Run `pip install -r requirements.txt` and `uvicorn backend:app --host 0.0.0.0 --port 8000` from this folder. API documentation: `/docs`. Endpoints: `/api/v1/health`, `/api/v1/model-info`, `/api/v1/analyze` (technical quality metrics only; multipart image field). The browser UI does not send files to this endpoint. Use non-sensitive test images only; review hosting, temporary upload spooling, rate limiting and privacy protections before any external upload service is made available.

## Deployment
GitHub Pages supports the static frontend only. Use a separate Python-capable host for the API, with root directory dermascreen, build command `pip install -r requirements.txt` and start command `uvicorn backend:app --host 0.0.0.0 --port $PORT`. No live Python host has been provisioned.

## Release gates
Train and calibrate a suitable model with properly licensed data, grouped splits and external smartphone-image evaluation. Validate OOD rejection, skin-tone subgroup performance and explainability. Require clinical and regulatory review before enabling medical screening. No medical metrics are claimed.

## Backend v0.2 verification
The homepage includes an API test console. On a Python host it checks `/api/v1/health` and runs `/api/v1/demo` using a generated non-medical test pattern. No personal image is sent by the frontend. In GitHub Pages mode the server test is disabled because Pages cannot run Python. Local TestClient checks passed for health, model-info, demo, documentation, dark synthetic upload and invalid upload rejection. Production hosting and browser rendering have not been verified.
