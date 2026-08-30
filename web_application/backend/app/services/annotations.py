from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import numpy as np


@dataclass
class AnnotationParseResult:
    reference_pts: np.ndarray | None
    potholes: list[np.ndarray]



def parse_yolo_segmentation_label(
    label_path: str | Path,
    img_width: int,
    img_height: int,
    a4_class: int,
    gt_class: int,
) -> AnnotationParseResult:
    path = Path(label_path)
    if not path.exists():
        return AnnotationParseResult(reference_pts=None, potholes=[])

    reference_pts: np.ndarray | None = None
    potholes: list[np.ndarray] = []

    for line in path.read_text(encoding="utf-8").splitlines():
        raw = line.strip().split()
        if len(raw) < 7:
            continue
        vals = list(map(float, raw))
        cls = int(vals[0])
        coords = vals[1:]
        pts = np.array(
            [[coords[i] * img_width, coords[i + 1] * img_height] for i in range(0, len(coords) - 1, 2)],
            dtype=np.float32,
        )
        if cls == a4_class:
            reference_pts = pts
        elif cls == gt_class:
            potholes.append(pts)

    return AnnotationParseResult(reference_pts=reference_pts, potholes=potholes)
