from __future__ import annotations

from typing import Iterable
import cv2
import numpy as np
from shapely.geometry import Polygon


def as_np_points(points: Iterable[tuple[float, float]] | np.ndarray) -> np.ndarray:
    arr = np.asarray(list(points) if not isinstance(points, np.ndarray) else points, dtype=np.float32)
    if arr.ndim != 2 or arr.shape[1] != 2:
        raise ValueError("Points must be shaped as N x 2.")
    return arr


def order_quad_points(pts: np.ndarray) -> np.ndarray:
    pts = as_np_points(pts)
    if len(pts) != 4:
        raise ValueError("Exactly 4 reference points are required.")

    s = pts.sum(axis=1)
    diff = np.diff(pts, axis=1).reshape(-1)

    ordered = np.zeros((4, 2), dtype=np.float32)
    ordered[0] = pts[np.argmin(s)]
    ordered[2] = pts[np.argmax(s)]
    ordered[1] = pts[np.argmin(diff)]
    ordered[3] = pts[np.argmax(diff)]
    return ordered


def compute_homography(reference_pts: np.ndarray, ref_w_cm: float, ref_h_cm: float) -> np.ndarray:
    src = order_quad_points(reference_pts)
    dst = np.array(
        [[0, 0], [ref_w_cm, 0], [ref_w_cm, ref_h_cm], [0, ref_h_cm]],
        dtype=np.float32,
    )
    return cv2.getPerspectiveTransform(src, dst)


def px_to_cm(pts: np.ndarray, H: np.ndarray) -> np.ndarray:
    pts = as_np_points(pts)
    return cv2.perspectiveTransform(pts.reshape(-1, 1, 2), H).reshape(-1, 2)


def polygon_area(pts: np.ndarray) -> float:
    pts = as_np_points(pts)
    if len(pts) < 3:
        return 0.0
    x, y = pts[:, 0], pts[:, 1]
    return float(0.5 * abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1))))


def shapely_polygon(pts: np.ndarray) -> Polygon:
    return Polygon(as_np_points(pts)).buffer(0)


def iou_score(a: np.ndarray, b: np.ndarray) -> float:
    pa = shapely_polygon(a)
    pb = shapely_polygon(b)
    union = pa.union(pb).area
    return float(pa.intersection(pb).area / union) if union > 0 else 0.0


def dice_score(a: np.ndarray, b: np.ndarray) -> float:
    pa = shapely_polygon(a)
    pb = shapely_polygon(b)
    denom = pa.area + pb.area
    return float(2 * pa.intersection(pb).area / denom) if denom > 0 else 0.0


def intersection_polygon(a: np.ndarray, b: np.ndarray) -> np.ndarray | None:
    inter = shapely_polygon(a).intersection(shapely_polygon(b))
    if inter.is_empty or inter.geom_type != "Polygon":
        return None
    return np.array(inter.exterior.coords, dtype=np.float32)
