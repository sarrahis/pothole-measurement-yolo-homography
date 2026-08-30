from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class Point(BaseModel):
    x: float
    y: float


class PolygonData(BaseModel):
    points_px: list[Point]
    points_cm: list[Point] | None = None
    area_cm2: float | None = None
    confidence: float | None = None


class ReferencePayload(BaseModel):
    kind: Literal["a4", "manual"] = "a4"
    corners_px: list[Point] = Field(..., min_length=4, max_length=4)


class PairMetrics(BaseModel):
    gt_index: int
    pred_index: int
    iou: float
    dice: float
    gt_area_cm2: float
    pred_area_cm2: float
    error_pct: float


class AnalyzeResponse(BaseModel):
    mode: Literal["analyze"] = "analyze"
    image_width: int
    image_height: int
    reference_polygon_px: list[Point]
    potholes: list[PolygonData]
    processed_image_url: str | None = None
    report: dict[str, Any]


class EvaluateResponse(BaseModel):
    mode: Literal["evaluate"] = "evaluate"
    image_width: int
    image_height: int
    reference_polygon_px: list[Point]
    predictions: list[PolygonData]
    ground_truth: list[PolygonData]
    matches: list[PairMetrics]
    unmatched_gt: list[int]
    unmatched_predictions: list[int]
    aggregate: dict[str, Any]
    processed_image_url: str | None = None
