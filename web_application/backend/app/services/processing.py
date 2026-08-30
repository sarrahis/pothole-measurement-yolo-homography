from __future__ import annotations

from pathlib import Path
from typing import Any
from uuid import uuid4

import cv2
import numpy as np

from app.config import get_settings
from .annotations import parse_yolo_segmentation_label
from .geometry import compute_homography, dice_score, iou_score, order_quad_points, polygon_area
from .inference import draw_analysis_overlay, run_pothole_segmentation
from .matching import greedy_iou_match



def save_upload(file_bytes: bytes, suffix: str, target_dir: str | Path) -> Path:
    target = Path(target_dir)
    target.mkdir(parents=True, exist_ok=True)
    path = target / f"{uuid4().hex}{suffix}"
    path.write_bytes(file_bytes)
    return path



def load_image_rgb(image_path: str | Path) -> tuple[np.ndarray, np.ndarray]:
    image_bgr = cv2.imread(str(image_path))
    if image_bgr is None:
        raise ValueError("Unable to read uploaded image.")
    image_rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    return image_bgr, image_rgb



def points_to_dict(points: np.ndarray) -> list[dict[str, float]]:
    return [{"x": float(x), "y": float(y)} for x, y in points.tolist()]



def analyze_image(image_path: str | Path, reference_pts: np.ndarray) -> dict[str, Any]:
    settings = get_settings()
    image_bgr, image_rgb = load_image_rgb(image_path)
    h, w = image_rgb.shape[:2]

    reference_pts = order_quad_points(reference_pts)
    H = compute_homography(reference_pts, settings.a4_width_cm, settings.a4_height_cm)
    detections = run_pothole_segmentation(image_path, H, reference_pts)

    overlay = draw_analysis_overlay(image_bgr, reference_pts, detections)
    output_name = f"analysis_{Path(image_path).stem}.jpg"
    output_path = Path(settings.outputs_dir) / output_name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), overlay)

    potholes = [
        {
            "points_px": points_to_dict(det["points_px"]),
            "points_cm": points_to_dict(det["points_cm"]),
            "area_cm2": det["area_cm2"],
            "confidence": det["confidence"],
        }
        for det in detections
    ]

    return {
        "image_width": w,
        "image_height": h,
        "reference_polygon_px": points_to_dict(reference_pts),
        "potholes": potholes,
        "processed_image_url": f"/outputs/{output_name}",
        "report": {
            "reference_object": "A4",
            "reference_size_cm": {"width": settings.a4_width_cm, "height": settings.a4_height_cm},
            "pothole_count": len(detections),
            "areas_cm2": [round(det["area_cm2"], 2) for det in detections],
            "max_area_cm2": round(max((det["area_cm2"] for det in detections), default=0.0), 2),
            "total_area_cm2": round(sum(det["area_cm2"] for det in detections), 2),
        },
    }



def evaluate_image(image_path: str | Path, label_path: str | Path) -> dict[str, Any]:
    settings = get_settings()
    image_bgr, image_rgb = load_image_rgb(image_path)
    h, w = image_rgb.shape[:2]

    parsed = parse_yolo_segmentation_label(
        label_path=label_path,
        img_width=w,
        img_height=h,
        a4_class=settings.a4_class,
        gt_class=settings.gt_class,
    )
    if parsed.reference_pts is None or len(parsed.reference_pts) < 4:
        raise ValueError("Label file does not contain a valid A4/reference polygon.")

    reference_pts = order_quad_points(parsed.reference_pts)
    H = compute_homography(reference_pts, settings.a4_width_cm, settings.a4_height_cm)
    detections = run_pothole_segmentation(image_path, H, reference_pts)

    gt_polygons_cm = [cv2.perspectiveTransform(gt.reshape(-1, 1, 2), H).reshape(-1, 2) for gt in parsed.potholes]
    pred_polygons_cm = [det["points_cm"] for det in detections]

    matches_raw = greedy_iou_match(gt_polygons_cm, pred_polygons_cm)
    matches: list[dict[str, Any]] = []
    matched_gt: set[int] = set()
    matched_pred: set[int] = set()

    for gi, pi, match_iou in matches_raw:
        matched_gt.add(gi)
        matched_pred.add(pi)
        gt_area = polygon_area(gt_polygons_cm[gi])
        pred_area = detections[pi]["area_cm2"]
        matches.append(
            {
                "gt_index": gi,
                "pred_index": pi,
                "iou": match_iou,
                "dice": dice_score(gt_polygons_cm[gi], pred_polygons_cm[pi]),
                "gt_area_cm2": float(gt_area),
                "pred_area_cm2": float(pred_area),
                "error_pct": float(abs(gt_area - pred_area) / gt_area * 100) if gt_area > 0 else 0.0,
            }
        )

    overlay = draw_analysis_overlay(image_bgr, reference_pts, detections, gt_polygons=parsed.potholes)
    output_name = f"evaluation_{Path(image_path).stem}.jpg"
    output_path = Path(settings.outputs_dir) / output_name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(output_path), overlay)

    prediction_payload = [
        {
            "points_px": points_to_dict(det["points_px"]),
            "points_cm": points_to_dict(det["points_cm"]),
            "area_cm2": det["area_cm2"],
            "confidence": det["confidence"],
        }
        for det in detections
    ]
    gt_payload = [
        {
            "points_px": points_to_dict(gt),
            "points_cm": points_to_dict(gt_cm),
            "area_cm2": float(polygon_area(gt_cm)),
            "confidence": None,
        }
        for gt, gt_cm in zip(parsed.potholes, gt_polygons_cm)
    ]

    aggregate = {
        "num_ground_truth": len(parsed.potholes),
        "num_predictions": len(detections),
        "num_matches": len(matches),
        "mean_iou": float(np.mean([m["iou"] for m in matches])) if matches else 0.0,
        "mean_dice": float(np.mean([m["dice"] for m in matches])) if matches else 0.0,
        "mae_cm2": float(np.mean([abs(m["gt_area_cm2"] - m["pred_area_cm2"]) for m in matches])) if matches else 0.0,
    }

    return {
        "image_width": w,
        "image_height": h,
        "reference_polygon_px": points_to_dict(reference_pts),
        "predictions": prediction_payload,
        "ground_truth": gt_payload,
        "matches": matches,
        "unmatched_gt": [i for i in range(len(parsed.potholes)) if i not in matched_gt],
        "unmatched_predictions": [i for i in range(len(detections)) if i not in matched_pred],
        "aggregate": aggregate,
        "processed_image_url": f"/outputs/{output_name}",
    }
