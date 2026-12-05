# SehatAgent AI

Independent public healthcare navigation prototype. Built before the AICD development window; do not present as an eligible hackathon build without organizer approval.

## Frontend
Static `index.html` uses no API keys and can be hosted on GitHub Pages. Enable Pages in repository Settings > Pages, Deploy from a branch, main, /(root). The project is in the `sehatagent-ai/` subfolder. Do not change an existing deployment setting without checking the other portfolio pages.

## Backend
From this directory, run `python -m pip install -r requirements.txt` then `uvicorn backend:app --host 0.0.0.0 --port 8000`. Open the root URL for the website or /docs for the OpenAPI interface. The frontend first tries /api/facilities and then falls back to the shared GitHub Pages facilities.json and embedded snapshot. API routes: /api/health, /api/facilities, /api/stats, /api/helplines, /api/navigation. The navigation demo itself runs in the browser; its API equivalent is available separately. No LLM is connected.

## Hosting
GitHub Pages is static. To run the Python backend, use a Python-capable host with root directory sehatagent-ai, build command pip install -r requirements.txt and start command uvicorn backend:app --host 0.0.0.0 --port $PORT. The API serves the same frontend and requires no secret keys. No backend hosting has been provisioned.

## Interface
Animated heart illustration, responsive cards, facility-by-city chart, coverage chart, CSV export and workflow status indicators. Reduced-motion accessibility is supported.

## Sources
- https://zakat.punjab.gov.pk/provincial-level-hospitals
- https://pshealthpunjab.gov.pk/
- https://www.rescue.gov.pk/

Public directory snapshot checked 2026-12-06. Confirm services directly. No diagnosis, treatment, real booking or collection of patient information. Speech synthesis depends on browser support. No clinical validation.
