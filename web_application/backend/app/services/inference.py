from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from ultralytics import YOLO

from app.config import get_settings
from .geometry import polygon_area, px_to_cm, shapely_polygon


@lru_cache
def get_model() -> YOLO:
    settings = get_settings()
    model_path = Path(settings.model_path)
    if not model_path.exists():
        raise FileNotFoundError(
            f"Model not found at '{model_path}'. Set MODEL_PATH in .env or place best.pt in the project root."
        )
    return YOLO(str(model_path))



def run_pothole_segmentation(
    image_path: str | Path,
    H: np.ndarray,
    reference_pts: np.ndarray,
) -> list[dict[str, Any]]:
    settings = get_settings()
    model = get_model()
    result = model(str(image_path), verbose=False)[0]

    detections: list[dict[str, Any]] = []
    if result.masks is None:
        return detections

    reference_shape = shapely_polygon(reference_pts)

    for mask, box in zip(result.masks.xy, result.boxes):
        cls = int(box.cls)
        conf = float(box.conf)
        if cls != settings.yolo_class or conf < settings.min_confidence:
            continue

        polygon_px = mask.astype(np.float32)
        poly_shape = shapely_polygon(polygon_px)
        area_px = poly_shape.area
        if area_px <= 0:
            continue

        overlap_ratio = poly_shape.intersection(reference_shape).area / area_px
        if overlap_ratio > settings.max_reference_overlap:
            continue

        polygon_cm = px_to_cm(polygon_px, H)
        area_cm2 = polygon_area(polygon_cm)
        if area_cm2 > settings.max_area_cm2:
            continue

        detections.append(
            {
                "points_px": polygon_px,
                "points_cm": polygon_cm,
                "area_cm2": float(area_cm2),
                "confidence": conf,
                "reference_overlap": float(overlap_ratio),
            }
        )

    return detections



def draw_analysis_overlay(
    image_bgr: np.ndarray,
    reference_pts: np.ndarray,
    detections: list[dict[str, Any]],
    gt_polygons: list[np.ndarray] | None = None,
) -> np.ndarray:
    canvas = image_bgr.copy()

    ref_int = reference_pts.astype(np.int32).reshape(-1, 1, 2)
    cv2.polylines(canvas, [ref_int], isClosed=True, color=(255, 0, 0), thickness=3)
    cv2.putText(canvas, "Reference", tuple(ref_int[0][0]), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 0), 2)

    if gt_polygons:
        for idx, poly in enumerate(gt_polygons, start=1):
            p = poly.astype(np.int32).reshape(-1, 1, 2)
            cv2.polylines(canvas, [p], isClosed=True, color=(0, 255, 0), thickness=2)
            anchor = tuple(p[0][0])
            cv2.putText(canvas, f"GT {idx}", anchor, cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

    for idx, det in enumerate(detections, start=1):
        poly = det["points_px"].astype(np.int32).reshape(-1, 1, 2)
        cv2.polylines(canvas, [poly], isClosed=True, color=(0, 0, 255), thickness=3)
        area = det["area_cm2"]
        conf = det["confidence"]
        anchor = tuple(poly[0][0])
        cv2.putText(
            canvas,
            f"P{idx} {area:.1f} cm2 | {conf:.2f}",
            anchor,
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (0, 0, 255),
            2,
        )

    return canvas
