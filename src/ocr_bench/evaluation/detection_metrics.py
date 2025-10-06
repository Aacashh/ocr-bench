from __future__ import annotations
from typing import List, Tuple

try:
    from shapely.geometry import Polygon as ShapelyPolygon  # type: ignore
except Exception:
    ShapelyPolygon = None


def iou_boxes(a: Tuple[float, float, float, float], b: Tuple[float, float, float, float]) -> float:
    # a,b: (x,y,w,h)
    ax1, ay1, aw, ah = a
    bx1, by1, bw, bh = b
    ax2, ay2 = ax1 + aw, ay1 + ah
    bx2, by2 = bx1 + bw, by1 + bh
    inter_w = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    inter_h = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = inter_w * inter_h
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0