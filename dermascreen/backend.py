"""DermaScreen research API: quality metrics only; no clinical model."""
from pathlib import Path
from io import BytesIO
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
from PIL import Image, ImageOps, UnidentifiedImageError
import numpy as np

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="DermaScreen research API", version="0.1.0")
Image.MAX_IMAGE_PIXELS = 40_000_000
DISCLAIMER = "Technical photo properties only. No diagnosis, screening, or triage."

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "index.html")

@app.get("/api/v1/health")
def health():
    return {"status":"ok","model_available":False}

@app.get("/api/v1/model-info")
def model_info():
    return {"model_available":False,"predictions_enabled":False,"validation_metrics":None,"disclaimer":DISCLAIMER}

@app.post("/api/v1/analyze")
async def analyze(image: UploadFile = File(...)):
    try:
        raw = await image.read(10 * 1024 * 1024 + 1)
        if len(raw) > 10 * 1024 * 1024:
            raise HTTPException(413, "Maximum 10 MB")
        try:
            with Image.open(BytesIO(raw)) as im:
                if im.format not in {"JPEG", "PNG", "WEBP"}:
                    raise HTTPException(415, "JPEG, PNG or WebP required")
                if im.width * im.height > 40_000_000:
                    raise HTTPException(422, "Image exceeds pixel limit")
                im = ImageOps.exif_transpose(im).convert("L")
                width, height = im.size
                im.thumbnail((320,320))
                a = np.asarray(im, dtype=np.float32)
        except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
            raise HTTPException(422, "Invalid or unsupported image")
        brightness = float(a.mean())
        lap = 4*a[1:-1,1:-1]-a[:-2,1:-1]-a[2:,1:-1]-a[1:-1,:-2]-a[1:-1,2:]
        edge = float(np.abs(lap).mean()) if lap.size else 0.0
        warnings=[]
        if min(width,height)<384: warnings.append("low_dimensions")
        if brightness<45: warnings.append("very_dark")
        if brightness>225: warnings.append("very_bright")
        if edge<3: warnings.append("low_edge_variation")
        return {"quality":{"width":width,"height":height,"brightness":round(brightness/255,3),"edge_variation":round(edge,3),"warnings":warnings},"clinical_quality_validated":False,"model_available":False,"predictions":[],"heatmap_png_base64":None,"triage":None,"disclaimer":DISCLAIMER}
    finally:
        await image.close()
