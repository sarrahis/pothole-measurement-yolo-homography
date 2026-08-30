from __future__ import annotations

import json
from pathlib import Path
import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import get_settings
from app.schemas import AnalyzeResponse, EvaluateResponse
from app.services.processing import analyze_image, evaluate_image, save_upload

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze(
    image: UploadFile = File(...),
    reference_points_json: str = Form(...),
) -> dict:
    settings = get_settings()
    try:
        points_raw = json.loads(reference_points_json)
        reference_pts = np.array([[float(p["x"]), float(p["y"])] for p in points_raw], dtype=np.float32)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=400, detail=f"Invalid reference_points_json payload: {exc}") from exc

    if len(reference_pts) != 4:
        raise HTTPException(status_code=400, detail="Exactly 4 reference points are required.")

    suffix = Path(image.filename or "upload.jpg").suffix or ".jpg"
    image_path = save_upload(await image.read(), suffix, settings.uploads_dir)

    try:
        result = analyze_image(image_path, reference_pts)
        return {"mode": "analyze", **result}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/evaluate", response_model=EvaluateResponse)
async def evaluate(
    image: UploadFile = File(...),
    label_file: UploadFile = File(...),
) -> dict:
    settings = get_settings()
    image_suffix = Path(image.filename or "upload.jpg").suffix or ".jpg"
    label_suffix = Path(label_file.filename or "label.txt").suffix or ".txt"

    image_path = save_upload(await image.read(), image_suffix, settings.uploads_dir)
    label_path = save_upload(await label_file.read(), label_suffix, settings.uploads_dir)

    try:
        result = evaluate_image(image_path, label_path)
        return {"mode": "evaluate", **result}
    except FileNotFoundError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
