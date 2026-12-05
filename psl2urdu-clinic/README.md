# PSL2Urdu Clinic web prototype

This site implements local camera preview with consent, a manually selected bilingual phrase board, explicit confirmation, and optional browser Urdu speech where a voice is installed. No PSL recognition model or automatic landmark extraction is installed. All predictions are disabled. Do not use as an interpreter or for unsupervised clinical care.

GitHub Pages hosts the static site. The included separate FastAPI readiness API can be run from backend/ with pip install -r requirements.txt and uvicorn main:app --host 127.0.0.1 --port 8080. /health and /vocabulary work as designed; /predict fails closed. Deploy the Dockerfile to a separate HTTPS host if needed; the website accepts its origin for health checks. No video upload or storage is implemented. The suggested vocabulary requires review by deaf signers, interpreters and clinicians. Training requires consented data, signer-disjoint splits, calibrated rejection and clinical review. No measured accuracy claims.

Based on the supplied PSL2Urdu Clinic design guide. See the web research resource section for selected references.
