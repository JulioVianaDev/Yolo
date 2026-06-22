"""
Funções de desenho usadas para a visualização ao vivo:
zonas (estações e baias), esqueleto da pose, caixas de tracking
e painel lateral com os contadores de produção.
"""

import cv2
import numpy as np

from pose_utils import SKELETON_EDGES

PALETTE = [
    (66, 135, 245), (52, 168, 83), (251, 188, 5), (234, 67, 53),
    (171, 71, 188), (0, 172, 193), (255, 112, 67), (158, 158, 158),
]


def color_for(idx: int):
    return PALETTE[idx % len(PALETTE)]


def draw_zones(frame, zone_manager):
    overlay = frame.copy()

    for i, ws in enumerate(zone_manager.workstations):
        pts = np.array(ws.polygon.exterior.coords, dtype=np.int32)
        cv2.fillPoly(overlay, [pts], color_for(i))
        cv2.polylines(frame, [pts], True, color_for(i), 2)
        cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
        cv2.putText(frame, ws.employee_name, (int(cx) - 30, int(cy)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    for bay in zone_manager.bays:
        pts = np.array(bay.polygon.exterior.coords, dtype=np.int32)
        cv2.fillPoly(overlay, [pts], (255, 255, 255))
        cv2.polylines(frame, [pts], True, (255, 255, 255), 2)
        cx, cy = pts[:, 0].mean(), pts[:, 1].mean()
        cv2.putText(frame, bay.name, (int(cx) - 25, int(cy)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

    cv2.addWeighted(overlay, 0.15, frame, 0.85, 0, frame)
    return frame


def draw_pose(frame, keypoints, conf_threshold: float = 0.3, color=(0, 255, 255)):
    for x, y, c in keypoints:
        if c >= conf_threshold:
            cv2.circle(frame, (int(x), int(y)), 3, color, -1)

    for a, b in SKELETON_EDGES:
        xa, ya, ca = keypoints[a]
        xb, yb, cb = keypoints[b]
        if ca >= conf_threshold and cb >= conf_threshold:
            cv2.line(frame, (int(xa), int(ya)), (int(xb), int(yb)), color, 2)


def draw_track_box(frame, box, track_id: int, employee_name: str | None = None):
    x1, y1, x2, y2 = map(int, box)
    label = employee_name if employee_name else f"id:{track_id}"
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 200, 0), 2)
    cv2.putText(frame, label, (x1, max(0, y1 - 8)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 200, 0), 2)


def draw_counters_panel(frame, counters: dict, fps: float | None = None, panel_width: int = 260):
    h = frame.shape[0]
    panel = np.full((h, panel_width, 3), (30, 30, 30), dtype=np.uint8)

    y = 30
    cv2.putText(panel, "PRODUCAO", (15, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
    y += 35

    if fps is not None:
        cv2.putText(panel, f"FPS: {fps:.1f}", (15, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (180, 180, 180), 1)
        y += 30

    if not counters:
        cv2.putText(panel, "(sem dados ainda)", (15, y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (140, 140, 140), 1)

    for name, count in sorted(counters.items(), key=lambda kv: -kv[1]):
        cv2.putText(panel, str(name), (15, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        cv2.putText(panel, str(count), (panel_width - 60, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        y += 28

    return np.hstack([frame, panel])
