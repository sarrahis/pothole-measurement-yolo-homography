from __future__ import annotations

import numpy as np
from .geometry import iou_score


def greedy_iou_match(gt_polygons_cm: list[np.ndarray], pred_polygons_cm: list[np.ndarray]) -> list[tuple[int, int, float]]:
    candidates: list[tuple[float, int, int]] = []
    for gi, gt in enumerate(gt_polygons_cm):
        for pi, pred in enumerate(pred_polygons_cm):
            score = iou_score(gt, pred)
            candidates.append((score, gi, pi))

    candidates.sort(key=lambda x: x[0], reverse=True)
    used_gt: set[int] = set()
    used_pred: set[int] = set()
    matches: list[tuple[int, int, float]] = []

    for score, gi, pi in candidates:
        if gi in used_gt or pi in used_pred:
            continue
        used_gt.add(gi)
        used_pred.add(pi)
        matches.append((gi, pi, float(score)))

    return matches
