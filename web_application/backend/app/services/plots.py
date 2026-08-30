from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath
from shapely.geometry import Polygon as ShapelyPolygon


def save_area_difference_figure(
    matches: list[dict[str, Any]],
    output_path: str | Path,
    figure_title: str = "Figure 4: Area Difference",
) -> str:
    
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not matches:
        fig, ax = plt.subplots(figsize=(8, 5))
        fig.suptitle(figure_title, fontsize=16, fontweight="bold")
        ax.text(
            0.5,
            0.5,
            "No GT/prediction matches available",
            ha="center",
            va="center",
            fontsize=14,
            fontweight="bold",
        )
        ax.axis("off")
        plt.tight_layout()
        plt.savefig(output_path, dpi=130, bbox_inches="tight")
        plt.close(fig)
        return str(output_path)

    count = len(matches)
    cols = 2
    rows = int(np.ceil(count / cols))

    fig, axes = plt.subplots(rows, cols, figsize=(14, max(6, rows * 4.8)))
    fig.suptitle(figure_title, fontsize=18, fontweight="bold")

    if rows == 1 and cols == 1:
        axes = np.array([[axes]])
    elif rows == 1:
        axes = np.array([axes])
    elif cols == 1:
        axes = np.array([[ax] for ax in axes])

    flat_axes = axes.flatten()

    for ax, match in zip(flat_axes, matches):
        gt_pts = np.asarray(match["gt_cm"], dtype=np.float32)
        pred_pts = np.asarray(match["pred_cm"], dtype=np.float32)
        title = match.get("title", f"Pothole_{match['gt_index'] + 1}")

        gt_shape = ShapelyPolygon(gt_pts).buffer(0)
        pred_shape = ShapelyPolygon(pred_pts).buffer(0)
        sym_diff = gt_shape.symmetric_difference(pred_shape)
        diff_area = float(sym_diff.area)

        ax.set_facecolor("white")

        if not sym_diff.is_empty:
            polys = [sym_diff] if sym_diff.geom_type == "Polygon" else list(sym_diff.geoms)
            for poly in polys:
                verts, codes = [], []

                ext = list(poly.exterior.coords)
                verts += ext
                codes += [MplPath.MOVETO] + [MplPath.LINETO] * (len(ext) - 2) + [MplPath.CLOSEPOLY]

                for interior in poly.interiors:
                    hole = list(interior.coords)
                    verts += hole
                    codes += [MplPath.MOVETO] + [MplPath.LINETO] * (len(hole) - 2) + [MplPath.CLOSEPOLY]

                patch = PathPatch(
                    MplPath(verts, codes),
                    facecolor="#3498db",
                    alpha=0.5,
                    edgecolor="none",
                )
                ax.add_patch(patch)

        gt_closed = np.vstack([gt_pts, gt_pts[0]])
        pred_closed = np.vstack([pred_pts, pred_pts[0]])

        ax.plot(gt_closed[:, 0], gt_closed[:, 1], color="#2ecc71", linewidth=2, label="GT P1")
        ax.plot(pred_closed[:, 0], pred_closed[:, 1], color="#e74c3c", linewidth=2, linestyle="--", label="YOLO P1")

        ax.text(
            (gt_pts[:, 0].mean() + pred_pts[:, 0].mean()) / 2,
            (gt_pts[:, 1].mean() + pred_pts[:, 1].mean()) / 2,
            f"Diff: {diff_area:.1f} cm²",
            fontsize=10,
            ha="center",
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.9),
        )

        all_x = list(gt_pts[:, 0]) + list(pred_pts[:, 0])
        all_y = list(gt_pts[:, 1]) + list(pred_pts[:, 1])

        pad = 5
        ax.set_xlim(min(all_x) - pad, max(all_x) + pad)
        ax.set_ylim(max(all_y) + pad, min(all_y) - pad)
        ax.set_xlabel("cm")
        ax.set_ylabel("cm")
        ax.set_title(title, fontsize=10, fontweight="bold")
        ax.legend(fontsize=8)
        ax.grid(alpha=0.3)

    for ax in flat_axes[count:]:
        ax.axis("off")

    plt.tight_layout()
    plt.savefig(output_path, dpi=130, bbox_inches="tight")
    plt.close(fig)
    return str(output_path)