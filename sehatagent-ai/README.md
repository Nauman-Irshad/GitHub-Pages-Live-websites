# SehatAgent AI

Independent public healthcare navigation prototype. Built before the AICD development window; do not present as an eligible hackathon build without organizer approval.

## Frontend
Static `index.html` uses no API keys and can be hosted on GitHub Pages. Enable Pages in repository Settings > Pages, Deploy from a branch, main, /(root). The project is in the `sehatagent-ai/` subfolder. Do not change an existing deployment setting without checking the other portfolio pages.

## Backend
`python -m pip install fastapi uvicorn` then `uvicorn backend:app --host 0.0.0.0 --port 8000` from this directory. API docs at `/docs`. A separate Python-capable host is required. The frontend currently uses a local directory snapshot and is not connected to the backend. No LLM is connected.

## Sources
- https://zakat.punjab.gov.pk/provincial-level-hospitals
- https://pshealthpunjab.gov.pk/
- https://www.rescue.gov.pk/

Public directory snapshot checked 2026-12-06. Confirm services directly. No diagnosis, treatment, real booking or collection of patient information. Speech synthesis depends on browser support. No clinical validation.
