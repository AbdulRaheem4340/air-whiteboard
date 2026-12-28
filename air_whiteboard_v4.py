# ==============================================================================
# CELL 1: ENVIRONMENT SANITIZER & DEPENDENCIES
# ==============================================================================
import sys
import os
import shutil
import urllib.request

def sanitize_environment():
    """Programmatically cleans up corrupted/locked Windows installation files."""
    site_packages = [p for p in sys.path if "site-packages" in p]
    if not site_packages:
        return
    target_dir = site_packages[0]
    cleaned = False
    
    for folder in os.listdir(target_dir):
        if folder.startswith("~") or "google" in folder and os.path.exists(os.path.join(target_dir, folder, "~upb")):
            try:
                shutil.rmtree(os.path.join(target_dir, folder), ignore_errors=True)
                cleaned = True
            except Exception:
                pass
    if cleaned:
        print("[SANITIZER] Leftover locked folders deleted successfully.")

try:
    import google.protobuf
    import mediapipe as mp
    print(f"[ENV OK] MediaPipe {mp.__version__} and Protobuf {google.protobuf.__version__} loaded successfully.")
except (ImportError, TypeError, Exception) as e:
    raise RuntimeError(
        f"MediaPipe/protobuf import failed: {e}\n"
        "Fix: python -m pip install --upgrade protobuf mediapipe"
    ) from e

# --- Verify Core Imports ---
import cv2
import numpy as np
from collections import deque
import time
import threading

# Verify model file presence
MODEL_PATH = "hand_landmarker.task"
MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task"

if not os.path.exists(MODEL_PATH):
    print(f"[MODEL] '{MODEL_PATH}' not found. Downloading from Google APIs...")
    urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)
    print("[MODEL] Download finished successfully!")
else:
    print("[MODEL] 'hand_landmarker.task' verified in local workspace.")

# # # ==============================================================================
# # # CELL 2: CONSTANTS, LAYOUT & UI DRAWING ENGINE
# # # ==============================================================================

# # FRAME_W = 1280
# # FRAME_H = 720

# # # ── Glassmorphic Light Toolbar Theme ──
# # TB = {
# #     "bg":          (255, 255, 255),
# #     "border":      (228, 228, 228),
# #     "shadow":      (205, 205, 205),
# #     "divider":     (220, 220, 220),
# #     "icon":        (75,  75,  75),
# #     "icon_blue":   (219, 122,  66),   # Selected pencil accent
# #     "selected_bg": (253, 243, 232),   # Cream selection
# #     "text":        (90,  90,  90),
# #     "danger":      (72,  72, 220),    # Soft red accent
# #     "hover_bg":    (245, 245, 245),
# # }

# # # Chrome HUD styling
# # M = {
# #     "surface":     (30, 30, 30),
# #     "on_surface":  (225, 225, 225),
# #     "error":       (121, 102, 207),
# #     "secondary":   (198, 218, 3),
# #     "success":     (80, 200, 80),
# # }

# # PALETTE = [
# #     ("Black",  (20,  20,  20)),
# #     ("Red",    (60,  60, 230)),
# #     ("Blue",   (230, 120, 40)),
# #     ("Green",  (70,  190, 70)),
# #     ("Yellow", (40,  210, 240)),
# # ]

# # RAINBOW_CYCLE = [
# #     (0, 140, 255), (255, 0, 128), (180, 20, 255),
# #     (255, 255, 0), (42, 42, 165), (0, 200, 200)
# # ]

# # SIZE_PRESETS = [6, 12, 18, 26]
# # SHAPE_KINDS  = ["line", "rect", "circle", "triangle"]

# # # ── Rounded Rectangle Primitives ──
# # def _rounded_fill(img, x1, y1, x2, y2, color, radius=12):
# #     x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
# #     radius = int(max(1, min(radius, (x2 - x1) // 2, (y2 - y1) // 2)))
# #     cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
# #     cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)
# #     for cx, cy in ((x1 + radius, y1 + radius), (x2 - radius, y1 + radius),
# #                    (x1 + radius, y2 - radius), (x2 - radius, y2 - radius)):
# #         cv2.circle(img, (cx, cy), radius, color, -1, cv2.LINE_AA)

# # def _rounded_outline(img, x1, y1, x2, y2, color, radius=12, thick=1):
# #     x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
# #     radius = int(max(1, min(radius, (x2 - x1) // 2, (y2 - y1) // 2)))
# #     cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thick, cv2.LINE_AA)
# #     cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thick, cv2.LINE_AA)
# #     cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thick, cv2.LINE_AA)
# #     cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thick, cv2.LINE_AA)
# #     for cx, cy, a1, a2 in (
# #         (x1 + radius, y1 + radius, 180, 270),
# #         (x2 - radius, y1 + radius, 270, 360),
# #         (x1 + radius, y2 - radius,  90, 180),
# #         (x2 - radius, y2 - radius,   0,  90),
# #     ):
# #         cv2.ellipse(img, (cx, cy), (radius, radius), 0, a1, a2, color, thick, cv2.LINE_AA)

# # # ── UI Icon Vector Engines ──
# # def icon_image(img, cx, cy, color, t=2):
# #     _rounded_outline(img, cx - 9, cy - 7, cx + 9, cy + 7, color, 2, t)
# #     cv2.circle(img, (cx - 4, cy - 2), 2, color, -1, cv2.LINE_AA)
# #     pts = np.array([[cx - 8, cy + 6], [cx - 2, cy - 1], [cx + 2, cy + 3], [cx + 8, cy + 6]], np.int32)
# #     cv2.polylines(img, [pts], False, color, t, cv2.LINE_AA)

# # def icon_pencil(img, cx, cy, color, t=2):
# #     p1, p2 = (cx - 7, cy + 7), (cx + 4, cy - 4)
# #     cv2.line(img, p1, p2, color, t + 1, cv2.LINE_AA)
# #     tip = np.array([[cx + 4, cy - 4], [cx + 8, cy - 8], [cx + 8, cy - 2]], np.int32)
# #     cv2.fillConvexPoly(img, tip, color)
# #     cv2.line(img, (cx - 7, cy + 7), (cx - 4, cy + 9), color, t, cv2.LINE_AA)

# # def icon_eraser(img, cx, cy, color, t=2):
# #     box = np.array([[cx - 8, cy], [cx - 2, cy - 7], [cx + 8, cy - 2], [cx + 2, cy + 5]], np.int32)
# #     cv2.polylines(img, [box], True, color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx - 2, cy - 7), (cx + 2, cy + 5), color, 1, cv2.LINE_AA)

# # def icon_minus(img, cx, cy, color, t=2):
# #     cv2.line(img, (cx - 6, cy), (cx + 6, cy), color, t, cv2.LINE_AA)

# # def icon_plus(img, cx, cy, color, t=2):
# #     cv2.line(img, (cx - 6, cy), (cx + 6, cy), color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx, cy - 6), (cx, cy + 6), color, t, cv2.LINE_AA)

# # def icon_hand(img, cx, cy, color, t=2):
# #     cv2.ellipse(img, (cx, cy + 4), (7, 6), 0, 0, 180, color, t, cv2.LINE_AA)
# #     for dx in (-5, -2, 1, 4):
# #         cv2.line(img, (cx + dx, cy + 2), (cx + dx, cy - 7), color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx - 7, cy + 2), (cx - 7, cy - 2), color, t, cv2.LINE_AA)

# # def icon_zoom(img, cx, cy, color, t=2):
# #     cv2.circle(img, (cx - 2, cy - 2), 7, color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx + 3, cy + 3), (cx + 9, cy + 9), color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx - 5, cy - 2), (cx + 1, cy - 2), color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx - 2, cy - 5), (cx - 2, cy + 1), color, t, cv2.LINE_AA)

# # def icon_users(img, cx, cy, color, t=2):
# #     cv2.circle(img, (cx - 4, cy - 4), 4, color, t, cv2.LINE_AA)
# #     cv2.circle(img, (cx + 5, cy - 2), 3, color, t, cv2.LINE_AA)
# #     cv2.ellipse(img, (cx - 4, cy + 6), (7, 5), 0, 180, 360, color, t, cv2.LINE_AA)
# #     cv2.ellipse(img, (cx + 5, cy + 7), (5, 4), 0, 180, 360, color, t, cv2.LINE_AA)

# # def icon_grid(img, cx, cy, color, t=2):
# #     s = 7
# #     cv2.rectangle(img, (cx - s, cy - s), (cx + s, cy + s), color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx, cy - s), (cx, cy + s), color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx - s, cy), (cx + s, cy), color, t, cv2.LINE_AA)

# # def icon_shape(img, cx, cy, color, t=2):
# #     pts = np.array([[cx, cy - 8], [cx + 8, cy + 7], [cx - 8, cy + 7]], np.int32)
# #     cv2.polylines(img, [pts], True, color, t, cv2.LINE_AA)

# # def icon_undo(img, cx, cy, color, t=2):
# #     cv2.ellipse(img, (cx + 1, cy + 1), (7, 7), 0, 40, 260, color, t, cv2.LINE_AA)
# #     cv2.arrowedLine(img, (cx - 5, cy - 6), (cx - 8, cy - 1), color, t, tipLength=0.6, line_type=cv2.LINE_AA)

# # def icon_redo(img, cx, cy, color, t=2):
# #     cv2.ellipse(img, (cx - 1, cy + 1), (7, 7), 0, 280, 140, color, t, cv2.LINE_AA)
# #     cv2.arrowedLine(img, (cx + 5, cy - 6), (cx + 8, cy - 1), color, t, tipLength=0.6, line_type=cv2.LINE_AA)

# # def icon_trash(img, cx, cy, color, t=2):
# #     cv2.line(img, (cx - 6, cy - 4), (cx + 6, cy - 4), color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx - 3, cy - 7), (cx + 3, cy - 7), color, t, cv2.LINE_AA)
# #     cv2.rectangle(img, (cx - 5, cy - 4), (cx + 5, cy + 8), color, t, cv2.LINE_AA)
# #     cv2.line(img, (cx - 1, cy - 1), (cx - 1, cy + 5), color, 1, cv2.LINE_AA)
# #     cv2.line(img, (cx + 1, cy - 1), (cx + 1, cy + 5), color, 1, cv2.LINE_AA)

# # def icon_rainbow(img, cx, cy):
# #     rings = [(11, (40, 40, 220)), (8, (0, 210, 230)), (5, (40, 190, 40)), (2, (0, 90, 230))]
# #     for r, c in rings:
# #         cv2.circle(img, (cx, cy), r, c, -1, cv2.LINE_AA)

# # ICONS = {
# #     "image": icon_image, "pencil": icon_pencil, "eraser": icon_eraser,
# #     "minus": icon_minus, "plus": icon_plus, "hand": icon_hand,
# #     "zoom": icon_zoom, "users": icon_users, "grid": icon_grid, "shape": icon_shape,
# #     "undo": icon_undo, "redo": icon_redo, "trash": icon_trash
# # }

# # # ── Dynamic Layout Engine ──
# # TB_Y, TB_H = 12, 64
# # TB_X, TB_W = 0, 0
# # TOOLBAR_ITEMS = []

# # def _add_item(items, x, kind, iid, w, extra=None):
# #     cy = TB_Y + TB_H // 2
# #     pad_y = 8
# #     it = {"id": iid, "type": kind, "x1": x, "y1": TB_Y + pad_y, "x2": x + w, "y2": TB_Y + TB_H - pad_y, "cx": x + w // 2, "cy": cy}
# #     if extra: it.update(extra)
# #     items.append(it)
# #     return x + w

# # def build_toolbar_layout():
# #     global TB_X, TB_W, TOOLBAR_ITEMS
# #     items = []
# #     x = 0
# #     ICON, COL, ACT = 40, 34, 70
# #     GAP, DIV = 4, 14

# #     def divider(pos_x):
# #         items.append({"id": "div", "type": "divider", "x1": pos_x + DIV // 2, "y1": TB_Y + 14, "x2": pos_x + DIV // 2, "y2": TB_Y + TB_H - 14, "cx": pos_x + DIV // 2, "cy": TB_Y + TB_H // 2})
# #         return pos_x + DIV

# #     x += 16
# #     x = _add_item(items, x, "action", "IMAGE", ICON, {"icon": "image"})
# #     x = divider(x)

# #     x = _add_item(items, x, "tool", "DRAW", ICON, {"icon": "pencil"})
# #     x += GAP
# #     x = _add_item(items, x, "tool", "ERASE", ICON, {"icon": "eraser"})
# #     x = divider(x)

# #     for i, (name, bgr) in enumerate(PALETTE):
# #         x = _add_item(items, x, "color", f"COL_{i}", COL, {"color_idx": i, "bgr": bgr, "name": name})
# #         x += 2
# #     x = _add_item(items, x, "color", "COL_RAINBOW", COL, {"color_idx": 5})
# #     x = divider(x)

# #     x = _add_item(items, x, "size", "SIZE_MINUS", COL, {"icon": "minus"})
# #     x += 2
# #     for i, sz in enumerate(SIZE_PRESETS):
# #         x = _add_item(items, x, "size", f"SIZE_{i}", COL, {"size_idx": i, "radius": 2 + i * 2})
# #         x += 2
# #     x = _add_item(items, x, "size", "SIZE_PLUS", COL, {"icon": "plus"})
# #     x = divider(x)

# #     x = _add_item(items, x, "tool", "PAN", ICON, {"icon": "hand", "label": "Pan"})
# #     x += GAP
# #     x = _add_item(items, x, "toggle", "GRID", ICON, {"icon": "grid"})
# #     x += GAP
# #     x = _add_item(items, x, "tool", "SHAPE", ICON, {"icon": "shape", "label": "Shape"})
# #     x = divider(x)

# #     x = _add_item(items, x, "action", "UNDO", ACT, {"icon": "undo", "label": "Undo"})
# #     x += 6
# #     x = _add_item(items, x, "action", "REDO", ACT, {"icon": "redo", "label": "Redo"})
# #     x += 6
# #     x = _add_item(items, x, "action", "CLEAR", ACT, {"icon": "trash", "label": "Clear", "danger": True})
# #     x += 16

# #     TB_W = x
# #     TB_X = (FRAME_W - TB_W) // 2
# #     for it in items:
# #         it["x1"] += TB_X; it["x2"] += TB_X; it["cx"] += TB_X
# #     TOOLBAR_ITEMS = items
# #     return items

# # build_toolbar_layout()

# # def point_in_toolbar(pt):
# #     if pt is None: return False
# #     return (TB_X <= pt[0] <= TB_X + TB_W) and (TB_Y <= pt[1] <= TB_Y + TB_H)

# # def hit_toolbar(pt):
# #     if not point_in_toolbar(pt): return None
# #     for it in TOOLBAR_ITEMS:
# #         if it["type"] == "divider": continue
# #         if it["x1"] <= pt[0] <= it["x2"] and it["y1"] <= pt[1] <= it["y2"]:
# #             return it
# #     return None

# # def draw_toolbar(frame, tool, color_idx, size_idx, grid_on, hover_pt):
# #     x1, y1, x2, y2 = TB_X, TB_Y, TB_X + TB_W, TB_Y + TB_H
# #     r = TB_H // 2
# #     for off, col in ((5, (215, 215, 215)), (3, (225, 225, 225)), (1, (235, 235, 235))):
# #         _rounded_fill(frame, x1 + 1, y1 + off, x2 + 1, y2 + off, col, r)
# #     _rounded_fill(frame, x1, y1, x2, y2, TB["bg"], r)
# #     _rounded_outline(frame, x1, y1, x2, y2, TB["border"], r, 1)

# #     hover = hit_toolbar(hover_pt)
# #     for it in TOOLBAR_ITEMS:
# #         if it["type"] == "divider":
# #             cv2.line(frame, (it["cx"], it["y1"]), (it["cx"], it["y2"]), TB["divider"], 1, cv2.LINE_AA)
# #             continue
# #         selected = (
# #             (it["type"] == "tool"   and it["id"] == tool) or
# #             (it["type"] == "color"  and it.get("color_idx") == color_idx) or
# #             (it["type"] == "size"   and it.get("size_idx") == size_idx) or
# #             (it["type"] == "toggle" and it["id"] == "GRID" and grid_on)
# #         )
# #         hovered = (hover is not None and hover["id"] == it["id"])
# #         if selected or hovered:
# #             bg = TB["selected_bg"] if selected else TB["hover_bg"]
# #             _rounded_fill(frame, it["x1"], it["y1"], it["x2"], it["y2"], bg, 12)
# #             if selected:
# #                 _rounded_outline(frame, it["x1"], it["y1"], it["x2"], it["y2"], TB["icon_blue"], 12, 1)
# #         cx, cy = it["cx"], it["cy"]
# #         icon_col = TB["icon_blue"] if selected else TB["icon"]
# #         if it.get("danger"): icon_col = TB["danger"]

# #         if it["type"] == "color":
# #             if it["id"] == "COL_RAINBOW": icon_rainbow(frame, cx, cy)
# #             else:
# #                 cv2.circle(frame, (cx, cy), 10, it["bgr"], -1, cv2.LINE_AA)
# #                 cv2.circle(frame, (cx, cy), 10, (200, 200, 200), 1, cv2.LINE_AA)
# #             continue
# #         if it["type"] == "size" and "radius" in it:
# #             cv2.circle(frame, (cx, cy), it["radius"], (30, 30, 30), -1, cv2.LINE_AA)
# #             continue
# #         if "icon" in it:
# #             if it.get("label"):
# #                 ICONS[it["icon"]](frame, it["x1"] + 14, cy, icon_col)
# #                 col = TB["danger"] if it.get("danger") else TB["text"]
# #                 cv2.putText(frame, it["label"], (it["x1"] + 26, cy + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.38, col, 1, cv2.LINE_AA)
# #             else:
# #                 ICONS[it["icon"]](frame, cx, cy, icon_col)
                
# # print("[CELL 2] Graphics Engine Initialized. Toolbar mapped at horizontal offset:", TB_X)

# # ==============================================================================


# # ==============================================================================
# # CELL 2: CONSTANTS, LAYOUT & UI DRAWING ENGINE (Optimized for OpenCV 5)
# # ==============================================================================
# from typing import Tuple, List, Dict, Optional, Any
# import cv2
# import numpy as np

# # Frame Specifications
# FRAME_W: int = 1280
# FRAME_H: int = 720

# # ── Glassmorphic Light Toolbar Theme ──
# TB: Dict[str, Any] = {
#     "bg":           (255, 255, 255),
#     "bg_alpha":     0.85,            # Frosted glass transparency
#     "border":       (220, 220, 220),
#     "shadow":       (0, 0, 0),       # High-performance alpha shadow
#     "shadow_alpha": 0.10,
#     "divider":      (210, 210, 210),
#     "icon":         (80, 80, 80),
#     "icon_active":  (219, 122, 66),  # Modern warm accent
#     "selected_bg":  (254, 241, 228), # Selected item pill background
#     "selected_ring":(219, 140, 80),  # Active border ring
#     "text":         (80, 80, 80),
#     "text_light":   (140, 140, 140),
#     "danger":       (60, 60, 220),   # Soft red for clear actions
#     "hover_bg":     (242, 242, 242),
#     "tooltip_bg":   (33, 33, 33),
#     "tooltip_text": (245, 245, 245),
# }

# # Modern Dark Chrome HUD (Bottom-Left UI)
# M: Dict[str, Tuple[int, int, int]] = {
#     "surface":    (26, 26, 26),
#     "on_surface": (230, 230, 230),
#     "error":      (120, 100, 210),
#     "secondary":  (195, 215, 5),
#     "success":    (75, 195, 75),
# }

# # Master Palette (Name, BGR Color)
# PALETTE: List[Tuple[str, Tuple[int, int, int]]] = [
#     ("Black",  (20,  20,  20)),
#     ("Red",    (55,  55, 225)),
#     ("Blue",   (225, 115,  35)),
#     ("Green",  (65,  185,  65)),
#     ("Yellow", (35,  205, 235)),
# ]

# RAINBOW_CYCLE: List[Tuple[int, int, int]] = [
#     (0, 140, 255), (255, 0, 128), (180, 20, 255),
#     (255, 255, 0), (42, 42, 165), (0, 200, 200)
# ]

# SIZE_PRESETS: List[int] = [4, 10, 18, 28]
# SHAPE_KINDS: List[str]  = ["line", "rect", "circle", "triangle"]

# TOOL_LABELS: Dict[str, str] = {
#     "DRAW": "Pencil", "ERASE": "Eraser", "PAN": "Pan Mode",
#     "SHAPE": "Shapes", "GRID": "Grid Overlay", "IMAGE": "Load Image",
#     "UNDO": "Undo Action", "REDO": "Redo Action", "CLEAR": "Clear All",
# }

# # ──────────────────────────────────────────────────────────────────────────────
# #  OPENCV 5 ULTRA-PERFORMANCE COMPOSITING & SHADOWS
# # ──────────────────────────────────────────────────────────────────────────────

# def _alpha_blend_roi(frame: np.ndarray, x1: int, y1: int, x2: int, y2: int, 
#                      overlay: np.ndarray, alpha: float) -> None:
#     """High-speed vectorized alpha blending using in-place operations."""
#     x1, y1 = max(0, x1), max(0, y1)
#     x2, y2 = min(frame.shape[1], x2), min(frame.shape[0], y2)
#     if x2 <= x1 or y2 <= y1:
#         return
    
#     # Slice views to eliminate array copies
#     roi = frame[y1:y2, x1:x2]
#     ov  = overlay[0:y2 - y1, 0:x2 - x1]
    
#     # Modernized weighted blending
#     cv2.addWeighted(roi, 1.0 - alpha, ov, alpha, 0.0, dst=roi)


# def _draw_soft_shadow(frame: np.ndarray, x1: int, y1: int, x2: int, y2: int, 
#                       radius: int = 16, offset_y: int = 4, 
#                       blur_k: int = 25, alpha: float = 0.10) -> None:
#     """Draws a smooth, physically accurate Gaussian shadow under UI elements."""
#     h, w = frame.shape[:2]
#     pad = blur_k + abs(offset_y) + 4
    
#     sx1, sy1 = max(0, x1 - pad), max(0, y1 - pad)
#     sx2, sy2 = min(w, x2 + pad), min(h, y2 + pad + offset_y)
#     if sx2 <= sx1 or sy2 <= sy1:
#         return

#     shadow_layer = np.zeros((sy2 - sy1, sx2 - sx1, 3), dtype=np.uint8)
#     _rounded_fill(shadow_layer, 
#                   x1 - sx1, y1 - sy1 + offset_y, 
#                   x2 - sx1, y2 - sy1 + offset_y, 
#                   (0, 0, 0), radius)
    
#     # Fast Gaussian Blur on pre-allocated layer
#     k = blur_k if blur_k % 2 == 1 else blur_k + 1
#     cv2.GaussianBlur(shadow_layer, (k, k), 0.0, dst=shadow_layer)
#     _alpha_blend_roi(frame, sx1, sy1, sx2, sy2, shadow_layer, alpha)


# def _glass_panel(frame: np.ndarray, x1: int, y1: int, x2: int, y2: int, 
#                  color: Tuple[int, int, int], alpha: float = 0.85, 
#                  blur_k: int = 15, radius: int = 16) -> None:
#     """Frosted Glass: Blurs the background content and applies an alpha-tint."""
#     h, w = frame.shape[:2]
#     x1, y1 = max(0, x1), max(0, y1)
#     x2, y2 = min(w, x2), min(h, y2)
#     if x2 <= x1 or y2 <= y1:
#         return

#     roi = frame[y1:y2, x1:x2].copy()
    
#     # Modernized Gaussian blur call for CV5
#     k = blur_k if blur_k % 2 == 1 else blur_k + 1
#     cv2.GaussianBlur(roi, (k, k), 0.0, dst=roi)
    
#     # Fast overlay calculation
#     tint = np.full_like(roi, color, dtype=np.uint8)
#     cv2.addWeighted(roi, 1.0 - alpha, tint, alpha, 0.0, dst=roi)

#     # Dynamic rounded mask creation
#     mask = np.zeros((y2 - y1, x2 - x1), dtype=np.uint8)
#     _rounded_fill(mask, 0, 0, x2 - x1, y2 - y1, 255, radius)
    
#     # Mask optimization using bitwise select
#     mask_3d = cv2.merge([mask, mask, mask])
#     np.putmask(frame[y1:y2, x1:x2], mask_3d > 0, roi)


# # ──────────────────────────────────────────────────────────────────────────────
# #  ROUNDED RECTANGLE PRIMITIVES (Strict Int Casting for OpenCV 5 API)
# # ──────────────────────────────────────────────────────────────────────────────

# def _rounded_fill(img: np.ndarray, x1: int, y1: int, x2: int, y2: int, 
#                   color: Any, radius: int = 12) -> None:
#     x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
#     radius = int(max(1, min(radius, (x2 - x1) // 2, (y2 - y1) // 2)))
    
#     cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
#     cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)
    
#     for cx, cy in ((x1 + radius, y1 + radius), (x2 - radius, y1 + radius),
#                    (x1 + radius, y2 - radius), (x2 - radius, y2 - radius)):
#         cv2.circle(img, (cx, cy), radius, color, -1, cv2.LINE_AA)


# def _rounded_outline(img: np.ndarray, x1: int, y1: int, x2: int, y2: int, 
#                      color: Tuple[int, int, int], radius: int = 12, thick: int = 1) -> None:
#     x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
#     radius = int(max(1, min(radius, (x2 - x1) // 2, (y2 - y1) // 2)))
    
#     cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thick, cv2.LINE_AA)
#     cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thick, cv2.LINE_AA)
#     cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thick, cv2.LINE_AA)
#     cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thick, cv2.LINE_AA)
    
#     for cx, cy, a1, a2 in (
#         (x1 + radius, y1 + radius, 180, 270),
#         (x2 - radius, y1 + radius, 270, 360),
#         (x1 + radius, y2 - radius,  90, 180),
#         (x2 - radius, y2 - radius,   0,  90),
#     ):
#         cv2.ellipse(img, (cx, cy), (radius, radius), 0.0, a1, a2, color, thick, cv2.LINE_AA)


# # ──────────────────────────────────────────────────────────────────────────────
# #  VECTOR ICON ENGINES
# # ──────────────────────────────────────────────────────────────────────────────

# def icon_image(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     _rounded_outline(img, cx - 9, cy - 7, cx + 9, cy + 7, color, 3, t)
#     cv2.circle(img, (cx - 4, cy - 2), 2, color, -1, cv2.LINE_AA)
#     pts = np.array([[cx - 8, cy + 6], [cx - 2, cy - 1],
#                     [cx + 2, cy + 3], [cx + 8, cy + 6]], np.int32)
#     cv2.polylines(img, [pts], False, color, t, cv2.LINE_AA)


# def icon_pencil(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.line(img, (cx - 6, cy + 6), (cx + 5, cy - 5), color, t + 1, cv2.LINE_AA)
#     tip = np.array([[cx + 5, cy - 5], [cx + 8, cy - 8], [cx + 8, cy - 3]], np.int32)
#     cv2.fillConvexPoly(img, tip, color)
#     cv2.line(img, (cx - 6, cy + 6), (cx - 8, cy + 8), color, t, cv2.LINE_AA)
#     cv2.line(img, (cx - 8, cy + 8), (cx - 5, cy + 8), color, 1, cv2.LINE_AA)


# def icon_eraser(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     box = np.array([[cx - 8, cy + 1], [cx - 2, cy - 7],
#                     [cx + 8, cy - 2], [cx + 2, cy + 6]], np.int32)
#     cv2.polylines(img, [box], True, color, t, cv2.LINE_AA)
#     cv2.line(img, (cx - 2, cy - 7), (cx + 2, cy + 6), color, 1, cv2.LINE_AA)
#     cv2.line(img, (cx - 6, cy + 8), (cx - 3, cy + 8), color, 1, cv2.LINE_AA)
#     cv2.line(img, (cx + 1, cy + 8), (cx + 4, cy + 8), color, 1, cv2.LINE_AA)


# def icon_minus(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.line(img, (cx - 6, cy), (cx + 6, cy), color, t, cv2.LINE_AA)


# def icon_plus(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.line(img, (cx - 6, cy), (cx + 6, cy), color, t, cv2.LINE_AA)
#     cv2.line(img, (cx, cy - 6), (cx, cy + 6), color, t, cv2.LINE_AA)


# def icon_hand(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.ellipse(img, (cx, cy + 4), (7, 5), 0.0, 0, 180, color, t, cv2.LINE_AA)
#     for dx in (-5, -2, 1, 4):
#         cv2.line(img, (cx + dx, cy + 2), (cx + dx, cy - 6), color, t, cv2.LINE_AA)
#         cv2.circle(img, (cx + dx, cy - 6), 1, color, -1, cv2.LINE_AA)
#     cv2.line(img, (cx - 7, cy + 2), (cx - 8, cy - 2), color, t, cv2.LINE_AA)


# def icon_zoom(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.circle(img, (cx - 2, cy - 2), 6, color, t, cv2.LINE_AA)
#     cv2.line(img, (cx + 3, cy + 3), (cx + 8, cy + 8), color, t + 1, cv2.LINE_AA)
#     cv2.line(img, (cx - 5, cy - 2), (cx + 1, cy - 2), color, 1, cv2.LINE_AA)
#     cv2.line(img, (cx - 2, cy - 5), (cx - 2, cy + 1), color, 1, cv2.LINE_AA)


# def icon_users(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.circle(img, (cx - 4, cy - 4), 3, color, t, cv2.LINE_AA)
#     cv2.ellipse(img, (cx - 4, cy + 5), (6, 4), 0.0, 180, 360, color, t, cv2.LINE_AA)
#     cv2.circle(img, (cx + 5, cy - 3), 3, color, t, cv2.LINE_AA)
#     cv2.ellipse(img, (cx + 5, cy + 6), (5, 3), 0.0, 180, 360, color, t, cv2.LINE_AA)


# def icon_grid(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     s = 7
#     _rounded_outline(img, cx - s, cy - s, cx + s, cy + s, color, 2, t)
#     cv2.line(img, (cx, cy - s), (cx, cy + s), color, 1, cv2.LINE_AA)
#     cv2.line(img, (cx - s, cy), (cx + s, cy), color, 1, cv2.LINE_AA)


# def icon_shape(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     pts = np.array([[cx - 2, cy - 7], [cx + 7, cy + 6], [cx - 7, cy + 6]], np.int32)
#     cv2.polylines(img, [pts], True, color, t, cv2.LINE_AA)
#     cv2.circle(img, (cx + 4, cy - 3), 3, color, 1, cv2.LINE_AA)


# def icon_undo(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.ellipse(img, (cx + 1, cy + 1), (7, 7), 0.0, 40, 260, color, t, cv2.LINE_AA)
#     cv2.arrowedLine(img, (cx - 5, cy - 5), (cx - 8, cy), color, t, tipLength=0.5, line_type=cv2.LINE_AA)


# def icon_redo(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.ellipse(img, (cx - 1, cy + 1), (7, 7), 0.0, 280, 140, color, t, cv2.LINE_AA)
#     cv2.arrowedLine(img, (cx + 5, cy - 5), (cx + 8, cy), color, t, tipLength=0.5, line_type=cv2.LINE_AA)


# def icon_trash(img: np.ndarray, cx: int, cy: int, color: Tuple[int, int, int], t: int = 2) -> None:
#     cv2.line(img, (cx - 7, cy - 4), (cx + 7, cy - 4), color, t, cv2.LINE_AA)
#     cv2.line(img, (cx - 2, cy - 7), (cx + 2, cy - 7), color, t, cv2.LINE_AA)
#     cv2.line(img, (cx - 2, cy - 7), (cx - 2, cy - 4), color, 1, cv2.LINE_AA)
#     cv2.line(img, (cx + 2, cy - 7), (cx + 2, cy - 4), color, 1, cv2.LINE_AA)
#     _rounded_outline(img, cx - 5, cy - 4, cx + 5, cy + 8, color, 2, t)
#     cv2.line(img, (cx - 2, cy - 1), (cx - 2, cy + 5), color, 1, cv2.LINE_AA)
#     cv2.line(img, (cx + 2, cy - 1), (cx + 2, cy + 5), color, 1, cv2.LINE_AA)


# def icon_rainbow(img: np.ndarray, cx: int, cy: int, color: Optional[Tuple[int, int, int]] = None, t: int = 2) -> None:
#     """Safe signature compatible with other general-purpose icons."""
#     rings = [(10, (40, 40, 220)), (7, (0, 200, 230)),
#              (4, (40, 190, 40)),  (2, (0, 80, 230))]
#     for r, c in rings:
#         cv2.circle(img, (cx, cy), r, c, -1, cv2.LINE_AA)


# ICONS: Dict[str, Any] = {
#     "image": icon_image, "pencil": icon_pencil, "eraser": icon_eraser,
#     "minus": icon_minus, "plus": icon_plus, "hand": icon_hand,
#     "zoom": icon_zoom, "users": icon_users, "grid": icon_grid,
#     "shape": icon_shape, "undo": icon_undo, "redo": icon_redo,
#     "trash": icon_trash, "rainbow": icon_rainbow
# }

# # ──────────────────────────────────────────────────────────────────────────────
# #  DYNAMIC LAYOUT ENGINE
# # ──────────────────────────────────────────────────────────────────────────────

# TB_Y: int = 14
# TB_H: int = 60
# TB_X: int = 0
# TB_W: int = 0
# TOOLBAR_ITEMS: List[Dict[str, Any]] = []


# def _add_item(items: List[Dict[str, Any]], x: int, kind: str, iid: str, w: int, extra: Optional[Dict[str, Any]] = None) -> int:
#     cy = int(TB_Y + TB_H // 2)
#     pad = 6
#     it = {
#         "id": iid, "type": kind,
#         "x1": x, "y1": int(TB_Y + pad), "x2": x + w, "y2": int(TB_Y + TB_H - pad),
#         "cx": int(x + w // 2), "cy": cy
#     }
#     if extra:
#         it.update(extra)
#     items.append(it)
#     return x + w


# def build_toolbar_layout() -> List[Dict[str, Any]]:
#     global TB_X, TB_W, TOOLBAR_ITEMS
#     items: List[Dict[str, Any]] = []
#     x = 0
#     ICON, COL, ACT = 40, 32, 72
#     GAP, DIV = 4, 16

#     def divider(pos_x: int) -> int:
#         items.append({
#             "id": "div", "type": "divider",
#             "x1": pos_x + DIV // 2, "y1": int(TB_Y + 14),
#             "x2": pos_x + DIV // 2, "y2": int(TB_Y + TB_H - 14),
#             "cx": pos_x + DIV // 2, "cy": int(TB_Y + TB_H // 2)
#         })
#         return pos_x + DIV

#     x += 14
#     x = _add_item(items, x, "action", "IMAGE", ICON, {"icon": "image"})
#     x = divider(x)

#     x = _add_item(items, x, "tool", "DRAW", ICON, {"icon": "pencil"})
#     x += GAP
#     x = _add_item(items, x, "tool", "ERASE", ICON, {"icon": "eraser"})
#     x = divider(x)

#     for i, (name, bgr) in enumerate(PALETTE):
#         x = _add_item(items, x, "color", f"COL_{i}", COL, {"color_idx": i, "bgr": bgr, "name": name})
#         x += 2
#     x = _add_item(items, x, "color", "COL_RAINBOW", COL, {"color_idx": 5})
#     x = divider(x)

#     x = _add_item(items, x, "size", "SIZE_MINUS", COL, {"icon": "minus"})
#     x += 2
#     for i, sz in enumerate(SIZE_PRESETS):
#         x = _add_item(items, x, "size", f"SIZE_{i}", COL, {"size_idx": i, "radius": 3 + i * 3})
#         x += 2
#     x = _add_item(items, x, "size", "SIZE_PLUS", COL, {"icon": "plus"})
#     x = divider(x)

#     x = _add_item(items, x, "tool", "PAN", ICON, {"icon": "hand", "label": "Pan"})
#     x += GAP
#     x = _add_item(items, x, "toggle", "GRID", ICON, {"icon": "grid"})
#     x += GAP
#     x = _add_item(items, x, "tool", "SHAPE", ICON, {"icon": "shape", "label": "Shape"})
#     x = divider(x)

#     x = _add_item(items, x, "action", "UNDO", ACT, {"icon": "undo", "label": "Undo"})
#     x += 4
#     x = _add_item(items, x, "action", "REDO", ACT, {"icon": "redo", "label": "Redo"})
#     x += 4
#     x = _add_item(items, x, "action", "CLEAR", ACT, {"icon": "trash", "label": "Clear", "danger": True})
#     x += 14

#     TB_W = x
#     TB_X = int((FRAME_W - TB_W) // 2)
#     for it in items:
#         it["x1"] += TB_X
#         it["x2"] += TB_X
#         it["cx"] += TB_X
#     TOOLBAR_ITEMS = items
#     return items


# # Initialize layout structure
# build_toolbar_layout()

# # ──────────────────────────────────────────────────────────────────────────────
# #  STRICT TYPE-SAFE HIT DETECTION
# # ──────────────────────────────────────────────────────────────────────────────

# def point_in_toolbar(pt: Optional[Tuple[int, int]]) -> bool:
#     if pt is None:
#         return False
#     return (TB_X - 4 <= pt[0] <= TB_X + TB_W + 4) and \
#            (TB_Y - 4 <= pt[1] <= TB_Y + TB_H + 4)


# def hit_toolbar(pt: Optional[Tuple[int, int]]) -> Optional[Dict[str, Any]]:
#     if not point_in_toolbar(pt):
#         return None
#     px, py = int(pt[0]), int(pt[1])
#     for it in TOOLBAR_ITEMS:
#         if it["type"] == "divider":
#             continue
#         # Perfect circular detection for swatches
#         if it["type"] == "color":
#             if (px - it["cx"]) ** 2 + (py - it["cy"]) ** 2 <= 14 ** 2:
#                 return it
#             continue
#         if it["x1"] <= px <= it["x2"] and it["y1"] <= py <= it["y2"]:
#             return it
#     return None


# # ──────────────────────────────────────────────────────────────────────────────
# #  TOOLTIP & COMPOSITED INTERFACE DRAWING ENGINE
# # ──────────────────────────────────────────────────────────────────────────────

# def _draw_tooltip(frame: np.ndarray, text: str, anchor_x: int, anchor_y: int) -> None:
#     font = cv2.FONT_HERSHEY_SIMPLEX
#     scale, thick = 0.40, 1
#     (tw, th), _ = cv2.getTextSize(text, font, scale, thick)
#     pad_x, pad_y = 8, 5
#     bw, bh = tw + pad_x * 2, th + pad_y * 2
#     bx = int(anchor_x - bw // 2)
#     by = int(anchor_y - bh - 8)
    
#     # Boundary clamps
#     bx = max(4, min(bx, frame.shape[1] - bw - 4))
#     by = max(4, by)
    
#     _rounded_fill(frame, bx, by, bx + bw, by + bh, TB["tooltip_bg"], 6)
#     cv2.putText(frame, text, (bx + pad_x, by + pad_y + th),
#                 font, scale, TB["tooltip_text"], thick, cv2.LINE_AA)


# def draw_toolbar(frame: np.ndarray, tool: str, color_idx: int, size_idx: int, 
#                  grid_on: bool, hover_pt: Optional[Tuple[int, int]]) -> None:
#     x1, y1 = TB_X, TB_Y
#     x2, y2 = TB_X + TB_W, TB_Y + TB_H
#     r = int(TB_H // 2)

#     # 1) Soft blurred depth shadow
#     _draw_soft_shadow(frame, x1, y1, x2, y2, radius=r, offset_y=5, blur_k=25, alpha=TB["shadow_alpha"])

#     # 2) Composited background pane
#     _glass_panel(frame, x1, y1, x2, y2, color=TB["bg"], alpha=TB["bg_alpha"], blur_k=13, radius=r)

#     # 3) Precise outline
#     _rounded_outline(frame, x1, y1, x2, y2, TB["border"], r, 1)

#     # 4) Dynamic item drawing loops
#     hover = hit_toolbar(hover_pt)
#     for it in TOOLBAR_ITEMS:
#         if it["type"] == "divider":
#             cv2.line(frame, (it["cx"], it["y1"]), (it["cx"], it["y2"]), TB["divider"], 1, cv2.LINE_AA)
#             continue

#         selected = (
#             (it["type"] == "tool"   and it["id"] == tool) or
#             (it["type"] == "color"  and it.get("color_idx") == color_idx) or
#             (it["type"] == "size"   and it.get("size_idx") == size_idx) or
#             (it["type"] == "toggle" and it["id"] == "GRID" and grid_on)
#         )
#         hovered = (hover is not None and hover["id"] == it["id"])

#         if selected or hovered:
#             bg_color = TB["selected_bg"] if selected else TB["hover_bg"]
#             _rounded_fill(frame, it["x1"], it["y1"], it["x2"], it["y2"], bg_color, 10)
#             if selected:
#                 _rounded_outline(frame, it["x1"], it["y1"], it["x2"], it["y2"], TB["selected_ring"], 10, 1)

#         cx, cy = int(it["cx"]), int(it["cy"])
#         icon_col = TB["icon_active"] if selected else TB["icon"]
#         if it.get("danger"):
#             icon_col = TB["danger"]

#         if it["type"] == "color":
#             if it["id"] == "COL_RAINBOW":
#                 icon_rainbow(frame, cx, cy)
#             else:
#                 swatch_r = 9
#                 cv2.circle(frame, (cx, cy), swatch_r, it["bgr"], -1, cv2.LINE_AA)
#                 ring_col = TB["icon_active"] if selected else (190, 190, 190)
#                 ring_thickness = 2 if selected else 1
#                 cv2.circle(frame, (cx, cy), swatch_r + 1, ring_col, ring_thickness, cv2.LINE_AA)
#             continue

#         if it["type"] == "size" and "radius" in it:
#             dot_r = int(it["radius"])
#             dot_col = TB["icon_active"] if selected else (60, 60, 60)
#             cv2.circle(frame, (cx, cy), dot_r, dot_col, -1, cv2.LINE_AA)
#             if selected:
#                 cv2.circle(frame, (cx, cy), dot_r + 2, TB["selected_ring"], 1, cv2.LINE_AA)
#             continue

#         if "icon" in it:
#             if it.get("label"):
#                 ICONS[it["icon"]](frame, int(it["x1"] + 14), cy, icon_col)
#                 text_col = TB["danger"] if it.get("danger") else TB["text"]
#                 cv2.putText(frame, it["label"], (int(it["x1"] + 28), cy + 4),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.36, text_col, 1, cv2.LINE_AA)
#             else:
#                 ICONS[it["icon"]](frame, cx, cy, icon_col)

#     # 5) Overlay tooltip
#     if hover and hover["type"] != "divider":
#         label = hover.get("label") or hover.get("name") or TOOL_LABELS.get(hover["id"], hover["id"].title())
#         _draw_tooltip(frame, label, hover["cx"], hover["y1"])


# # ──────────────────────────────────────────────────────────────────────────────
# #  REFINED INTERACTIVE CURSOR OVERLAYS
# # ──────────────────────────────────────────────────────────────────────────────

# def draw_cursor_overlay(frame: np.ndarray, pt: Optional[Tuple[int, int]], 
#                         tool: str, color_bgr: Tuple[int, int, int], brush_radius: int) -> None:
#     """Renders real-time feedback at the user's interaction point."""
#     if pt is None or point_in_toolbar(pt):
#         return
#     x, y = int(pt[0]), int(pt[1])
#     r = int(max(2, brush_radius))

#     if tool == "DRAW":
#         cv2.circle(frame, (x, y), r, color_bgr, 1, cv2.LINE_AA)
#         cv2.circle(frame, (x, y), 1, color_bgr, -1, cv2.LINE_AA)
#     elif tool == "ERASE":
#         cv2.circle(frame, (x, y), r, (120, 120, 120), 1, cv2.LINE_AA)
#         cv2.line(frame, (x - 3, y), (x + 3, y), (120, 120, 120), 1, cv2.LINE_AA)
#         cv2.line(frame, (x, y - 3), (x, y + 3), (120, 120, 120), 1, cv2.LINE_AA)
#     elif tool == "SHAPE":
#         cv2.line(frame, (x - 10, y), (x + 10, y), (90, 90, 90), 1, cv2.LINE_AA)
#         cv2.line(frame, (x, y - 10), (x, y + 10), (90, 90, 90), 1, cv2.LINE_AA)
#         cv2.circle(frame, (x, y), 3, (90, 90, 90), 1, cv2.LINE_AA)


# # ──────────────────────────────────────────────────────────────────────────────
# #  COMPACT SYSTEM HUD
# # ──────────────────────────────────────────────────────────────────────────────

# def draw_status_hud(frame: np.ndarray, tool: str, color_name: str, 
#                     brush_size: int, grid_on: bool, fps: float = 0.0) -> None:
#     """Draws a glassy HUD summary inside the canvas space."""
#     lines = [
#         f"Tool: {TOOL_LABELS.get(tool, tool)}",
#         f"Color: {color_name}  |  Size: {brush_size}px",
#         f"Grid: {'ON' if grid_on else 'OFF'}",
#     ]
#     if fps > 0.0:
#         lines.append(f"FPS: {fps:.0f}")

#     font, scale, thick = cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1
#     pad_x, pad_y, line_h = 10, 8, 18
#     max_w = max(cv2.getTextSize(line, font, scale, thick)[0][0] for line in lines)
#     bw = max_w + pad_x * 2
#     bh = line_h * len(lines) + pad_y * 2
#     bx, by = 12, int(FRAME_H - bh - 12)

#     # Blend a glassy dark backplate
#     overlay = frame.copy()
#     _rounded_fill(overlay, bx, by, bx + bw, by + bh, M["surface"], 8)
#     cv2.addWeighted(overlay, 0.75, frame, 0.25, 0.0, dst=frame)

#     for i, line in enumerate(lines):
#         ty = int(by + pad_y + (i + 1) * line_h - 4)
#         col = M["success"] if i == 0 else M["on_surface"]
#         cv2.putText(frame, line, (bx + pad_x, ty), font, scale, col, thick, cv2.LINE_AA)


# # ──────────────────────────────────────────────────────────────────────────────
# print(f"[CELL 2] OpenCV 5 Architecture Engaged. UI scale mapping absolute.")


# ==============================================================================
# CELL 2 — UI ENGINE  |  Vertical Toolbar with Slider  (OpenCV 5 ready)
# ==============================================================================
"""
Air Whiteboard – User Interface Layer

This module defines:
    • Global visual theme and palette constants
    • Rounded-rectangle primitives and glassmorphism compositing
    • Vector icon library (all icons share the signature img, cx, cy, color, t)
    • Dynamic vertical toolbar layout on the left edge
    • Draggable brush-size slider with drag-state tracking
    • Hit-testing, tooltips, cursor overlays, and a compact status HUD

Public API used by Cell 5 (orchestration loop):
    build_toolbar_layout()          - rebuilds TOOLBAR_ITEMS
    point_in_toolbar(pt)            - True if pt is inside panel
    hit_toolbar(pt)                 - returns hit item dict or None
    draw_toolbar(...)               - draws the entire left panel
    draw_cursor_overlay(...)        - live pointer preview
    draw_status_hud(...)            - bottom status readout
    brush_slider                    - SliderState instance (has .value)
"""

from typing import Tuple, List, Dict, Optional, Any, Callable
import cv2
import numpy as np

# ─────────────────────────────────────────────────────────────────────────────
#  GLOBAL CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
FRAME_W: int = 1280
FRAME_H: int = 720

# Theme — Glassmorphic light UI with warm amber accent
TB: Dict[str, Any] = {
    "bg":                 (250, 250, 250),
    "bg_alpha":           0.88,
    "border":             (215, 215, 215),
    "shadow_alpha":       0.10,
    "divider":            (220, 220, 220),
    "icon":               (95,  95,  95),
    "icon_active":        (219, 122, 66),
    "selected_bg":        (254, 241, 228),
    "selected_ring":      (219, 140, 80),
    "text":               (75,  75,  75),
    "text_light":         (150, 150, 150),
    "danger":             (60,  60,  220),
    "hover_bg":           (240, 240, 240),
    "tooltip_bg":         (33,  33,  33),
    "tooltip_text":       (245, 245, 245),
    "slider_track":       (215, 215, 215),
    "slider_fill":        (219, 140, 80),
    "slider_knob":        (219, 122, 66),
    "slider_knob_border": (180, 100, 50),
    "section_label":      (145, 145, 145),
}

# Dark HUD colors (bottom status bar)
M: Dict[str, Tuple[int, int, int]] = {
    "surface":    (28,  28,  28),
    "on_surface": (232, 232, 232),
    "success":    (75,  195, 75),
    "accent":     (219, 140, 80),
    "error":      (60,  60,  220),
    "secondary":  (198, 218, 3),
}

# Drawing color palette (BGR)
PALETTE: List[Tuple[str, Tuple[int, int, int]]] = [
    ("Black",  (20,  20,  20)),
    ("Red",    (55,  55,  225)),
    ("Blue",   (225, 115, 35)),
    ("Green",  (65,  185, 65)),
    ("Yellow", (35,  205, 235)),
    ("White",  (240, 240, 240)),
]

RAINBOW_CYCLE: List[Tuple[int, int, int]] = [
    (0, 140, 255), (255, 0, 128), (180, 20, 255),
    (255, 255, 0), (42, 42, 165), (0, 200, 200),
]
RAINBOW_INDEX: int = len(PALETTE)  # rainbow slot id

# Brush size range (continuous slider)
BRUSH_MIN: int = 2
BRUSH_MAX: int = 40
BRUSH_DEFAULT: int = 8

# Human-readable tool labels
TOOL_LABELS: Dict[str, str] = {
    "DRAW":  "Pencil",
    "ERASE": "Eraser",
    "PAN":   "Pan",
    "GRID":  "Grid",
    "IMAGE": "Image",
    "UNDO":  "Undo",
    "REDO":  "Redo",
    "CLEAR": "Clear",
}


# ═════════════════════════════════════════════════════════════════════════════
#  ROUNDED-RECTANGLE PRIMITIVES
# ═════════════════════════════════════════════════════════════════════════════

def _rounded_fill(img: np.ndarray, x1: int, y1: int, x2: int, y2: int,
                  color: Any, radius: int = 12) -> None:
    """Fill a rounded rectangle with the given color."""
    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
    if x2 <= x1 or y2 <= y1:
        return
    radius = int(max(1, min(radius, (x2 - x1) // 2, (y2 - y1) // 2)))
    cv2.rectangle(img, (x1 + radius, y1), (x2 - radius, y2), color, -1)
    cv2.rectangle(img, (x1, y1 + radius), (x2, y2 - radius), color, -1)
    for cx, cy in ((x1 + radius, y1 + radius), (x2 - radius, y1 + radius),
                   (x1 + radius, y2 - radius), (x2 - radius, y2 - radius)):
        cv2.circle(img, (cx, cy), radius, color, -1, cv2.LINE_AA)


def _rounded_outline(img: np.ndarray, x1: int, y1: int, x2: int, y2: int,
                     color: Tuple[int, int, int], radius: int = 12,
                     thick: int = 1) -> None:
    """Draw the outline of a rounded rectangle."""
    x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
    if x2 <= x1 or y2 <= y1:
        return
    radius = int(max(1, min(radius, (x2 - x1) // 2, (y2 - y1) // 2)))
    cv2.line(img, (x1 + radius, y1), (x2 - radius, y1), color, thick, cv2.LINE_AA)
    cv2.line(img, (x1 + radius, y2), (x2 - radius, y2), color, thick, cv2.LINE_AA)
    cv2.line(img, (x1, y1 + radius), (x1, y2 - radius), color, thick, cv2.LINE_AA)
    cv2.line(img, (x2, y1 + radius), (x2, y2 - radius), color, thick, cv2.LINE_AA)
    for cx, cy, a1, a2 in (
        (x1 + radius, y1 + radius, 180, 270),
        (x2 - radius, y1 + radius, 270, 360),
        (x1 + radius, y2 - radius,  90, 180),
        (x2 - radius, y2 - radius,   0,  90),
    ):
        cv2.ellipse(img, (cx, cy), (radius, radius), 0.0, a1, a2,
                    color, thick, cv2.LINE_AA)


# ═════════════════════════════════════════════════════════════════════════════
#  COMPOSITING (shadow, glass, alpha)
# ═════════════════════════════════════════════════════════════════════════════

def _draw_soft_shadow(frame: np.ndarray, x1: int, y1: int, x2: int, y2: int,
                      radius: int = 14, offset_x: int = 3, offset_y: int = 4,
                      blur_k: int = 21, alpha: float = 0.10) -> None:
    """Draw a Gaussian-blurred drop shadow behind a rounded panel."""
    h, w = frame.shape[:2]
    pad = blur_k + max(abs(offset_x), abs(offset_y)) + 4
    sx1, sy1 = max(0, x1 - pad), max(0, y1 - pad)
    sx2, sy2 = min(w, x2 + pad), min(h, y2 + pad)
    if sx2 <= sx1 or sy2 <= sy1:
        return
    shadow = np.zeros((sy2 - sy1, sx2 - sx1, 3), dtype=np.uint8)
    _rounded_fill(shadow, x1 - sx1 + offset_x, y1 - sy1 + offset_y,
                  x2 - sx1 + offset_x, y2 - sy1 + offset_y,
                  (0, 0, 0), radius)
    k = blur_k if blur_k % 2 == 1 else blur_k + 1
    cv2.GaussianBlur(shadow, (k, k), 0.0, dst=shadow)
    roi = frame[sy1:sy2, sx1:sx2]
    cv2.addWeighted(roi, 1.0, shadow, -alpha, 0.0, dst=roi)


def _glass_panel(frame: np.ndarray, x1: int, y1: int, x2: int, y2: int,
                 color: Tuple[int, int, int], alpha: float = 0.88,
                 blur_k: int = 11, radius: int = 14) -> None:
    """Frosted glass panel: blur background → tint → rounded mask."""
    h, w = frame.shape[:2]
    x1, y1 = max(0, int(x1)), max(0, int(y1))
    x2, y2 = min(w, int(x2)), min(h, int(y2))
    if x2 <= x1 or y2 <= y1:
        return
    roi = frame[y1:y2, x1:x2].copy()
    k = blur_k if blur_k % 2 == 1 else blur_k + 1
    cv2.GaussianBlur(roi, (k, k), 0.0, dst=roi)
    tint = np.full_like(roi, color, dtype=np.uint8)
    cv2.addWeighted(roi, 1.0 - alpha, tint, alpha, 0.0, dst=roi)
    mask = np.zeros((y2 - y1, x2 - x1), dtype=np.uint8)
    _rounded_fill(mask, 0, 0, x2 - x1, y2 - y1, 255, radius)
    mask3 = cv2.merge([mask, mask, mask])
    np.putmask(frame[y1:y2, x1:x2], mask3 > 0, roi)


def _alpha_rect(frame: np.ndarray, x1: int, y1: int, x2: int, y2: int,
                color: Tuple[int, int, int], alpha: float,
                radius: int = 0) -> None:
    """Simple alpha-blended rounded rect (no blur)."""
    h, w = frame.shape[:2]
    x1, y1 = max(0, int(x1)), max(0, int(y1))
    x2, y2 = min(w, int(x2)), min(h, int(y2))
    if x2 <= x1 or y2 <= y1:
        return
    roi = frame[y1:y2, x1:x2]
    patch = np.full_like(roi, color, dtype=np.uint8)
    if radius > 0:
        mask = np.zeros((y2 - y1, x2 - x1), dtype=np.uint8)
        _rounded_fill(mask, 0, 0, x2 - x1, y2 - y1, 255, radius)
        m = cv2.merge([mask, mask, mask]).astype(np.float32) / 255.0
        blended = (roi.astype(np.float32) * (1.0 - alpha * m) +
                   patch.astype(np.float32) * (alpha * m)).astype(np.uint8)
        frame[y1:y2, x1:x2] = blended
    else:
        cv2.addWeighted(roi, 1.0 - alpha, patch, alpha, 0.0, dst=roi)


# ═════════════════════════════════════════════════════════════════════════════
#  VECTOR ICONS  (unified signature: img, cx, cy, color, t=2)
# ═════════════════════════════════════════════════════════════════════════════

def icon_pencil(img, cx, cy, color, t=2):
    cv2.line(img, (cx - 6, cy + 6), (cx + 5, cy - 5), color, t + 1, cv2.LINE_AA)
    tip = np.array([[cx + 5, cy - 5], [cx + 8, cy - 8], [cx + 8, cy - 3]], np.int32)
    cv2.fillConvexPoly(img, tip, color)
    cv2.line(img, (cx - 6, cy + 6), (cx - 8, cy + 8), color, t, cv2.LINE_AA)


def icon_eraser(img, cx, cy, color, t=2):
    box = np.array([[cx - 8, cy + 1], [cx - 2, cy - 7],
                    [cx + 8, cy - 2], [cx + 2, cy + 6]], np.int32)
    cv2.polylines(img, [box], True, color, t, cv2.LINE_AA)
    cv2.line(img, (cx - 2, cy - 7), (cx + 2, cy + 6), color, 1, cv2.LINE_AA)


def icon_hand(img, cx, cy, color, t=2):
    cv2.ellipse(img, (cx, cy + 4), (7, 5), 0.0, 0, 180, color, t, cv2.LINE_AA)
    for dx in (-5, -2, 1, 4):
        cv2.line(img, (cx + dx, cy + 2), (cx + dx, cy - 6), color, t, cv2.LINE_AA)
        cv2.circle(img, (cx + dx, cy - 6), 1, color, -1, cv2.LINE_AA)
    cv2.line(img, (cx - 7, cy + 2), (cx - 8, cy - 2), color, t, cv2.LINE_AA)


def icon_grid(img, cx, cy, color, t=2):
    s = 7
    _rounded_outline(img, cx - s, cy - s, cx + s, cy + s, color, 2, t)
    cv2.line(img, (cx, cy - s), (cx, cy + s), color, 1, cv2.LINE_AA)
    cv2.line(img, (cx - s, cy), (cx + s, cy), color, 1, cv2.LINE_AA)


def icon_image(img, cx, cy, color, t=2):
    _rounded_outline(img, cx - 9, cy - 7, cx + 9, cy + 7, color, 3, t)
    cv2.circle(img, (cx - 4, cy - 2), 2, color, -1, cv2.LINE_AA)
    pts = np.array([[cx - 8, cy + 6], [cx - 2, cy - 1],
                    [cx + 2, cy + 3], [cx + 8, cy + 6]], np.int32)
    cv2.polylines(img, [pts], False, color, t, cv2.LINE_AA)


def icon_undo(img, cx, cy, color, t=2):
    cv2.ellipse(img, (cx + 1, cy + 1), (7, 7), 0.0, 40, 260, color, t, cv2.LINE_AA)
    cv2.arrowedLine(img, (cx - 5, cy - 5), (cx - 8, cy), color, t,
                    tipLength=0.5, line_type=cv2.LINE_AA)


def icon_redo(img, cx, cy, color, t=2):
    cv2.ellipse(img, (cx - 1, cy + 1), (7, 7), 0.0, 280, 140, color, t, cv2.LINE_AA)
    cv2.arrowedLine(img, (cx + 5, cy - 5), (cx + 8, cy), color, t,
                    tipLength=0.5, line_type=cv2.LINE_AA)


def icon_trash(img, cx, cy, color, t=2):
    cv2.line(img, (cx - 7, cy - 4), (cx + 7, cy - 4), color, t, cv2.LINE_AA)
    cv2.line(img, (cx - 2, cy - 7), (cx + 2, cy - 7), color, t, cv2.LINE_AA)
    _rounded_outline(img, cx - 5, cy - 4, cx + 5, cy + 8, color, 2, t)
    cv2.line(img, (cx - 2, cy - 1), (cx - 2, cy + 5), color, 1, cv2.LINE_AA)
    cv2.line(img, (cx + 2, cy - 1), (cx + 2, cy + 5), color, 1, cv2.LINE_AA)


def icon_rainbow(img, cx, cy, color=None, t=2):
    """Signature-compatible; ignores color/t."""
    for r, c in [(10, (40, 40, 220)), (7, (0, 200, 230)),
                 (4, (40, 190, 40)),  (2, (0, 80, 230))]:
        cv2.circle(img, (cx, cy), r, c, -1, cv2.LINE_AA)


ICONS: Dict[str, Callable] = {
    "pencil": icon_pencil, "eraser": icon_eraser, "hand": icon_hand,
    "grid": icon_grid, "image": icon_image, "undo": icon_undo,
    "redo": icon_redo, "trash": icon_trash, "rainbow": icon_rainbow,
}


# ═════════════════════════════════════════════════════════════════════════════
#  VERTICAL LAYOUT ENGINE
# ═════════════════════════════════════════════════════════════════════════════

PANEL_X: int = 12
PANEL_Y: int = 12
PANEL_W: int = 76
PANEL_R: int = 18

SLIDER_TRACK_H: int = 130
SLIDER_KNOB_R:  int = 9

TOOLBAR_ITEMS: List[Dict[str, Any]] = []
PANEL_H: int = 0

# Declarative section structure — Shapes removed
SECTIONS: List[Dict[str, Any]] = [
    {
        "label": "TOOLS",
        "items": [
            {"id": "DRAW",  "type": "tool", "icon": "pencil"},
            {"id": "ERASE", "type": "tool", "icon": "eraser"},
            {"id": "PAN",   "type": "tool", "icon": "hand"},
        ],
    },
    {
        "label": "COLORS",
        "items": [
            *[{"id": f"COL_{i}", "type": "color", "color_idx": i,
               "bgr": bgr, "name": name}
              for i, (name, bgr) in enumerate(PALETTE)],
            {"id": "COL_RAINBOW", "type": "color",
             "color_idx": RAINBOW_INDEX, "name": "Rainbow"},
        ],
    },
    {
        "label": "SIZE",
        "items": [{"id": "SLIDER", "type": "slider"}],
    },
    {
        "label": "VIEW",
        "items": [
            {"id": "GRID",  "type": "toggle", "icon": "grid"},
            {"id": "IMAGE", "type": "action", "icon": "image"},
        ],
    },
    {
        "label": "EDIT",
        "items": [
            {"id": "UNDO",  "type": "action", "icon": "undo"},
            {"id": "REDO",  "type": "action", "icon": "redo"},
            {"id": "CLEAR", "type": "action", "icon": "trash", "danger": True},
        ],
    },
]


def build_toolbar_layout() -> List[Dict[str, Any]]:
    """Compute pixel positions for every toolbar item and update PANEL_H."""
    global TOOLBAR_ITEMS, PANEL_H

    items: List[Dict[str, Any]] = []
    y = PANEL_Y + 10
    cx = PANEL_X + PANEL_W // 2

    ITEM_H = 44          # tool / action button height
    LABEL_H = 16         # section header height
    COLOR_ROW_H = 30     # per row (2 swatches / row)
    SECTION_GAP = 8

    for sec_idx, section in enumerate(SECTIONS):
        # Section label
        items.append({
            "id": f"LABEL_{sec_idx}", "type": "label",
            "text": section["label"],
            "x1": PANEL_X + 10, "y1": y,
            "x2": PANEL_X + PANEL_W - 10, "y2": y + LABEL_H,
            "cx": cx, "cy": y + LABEL_H // 2,
        })
        y += LABEL_H + 4

        color_row_y = y
        for i, item_def in enumerate(section["items"]):
            itype = item_def["type"]

            if itype == "slider":
                track_y1 = y + 8
                track_y2 = track_y1 + SLIDER_TRACK_H
                items.append({
                    **item_def,
                    "x1": PANEL_X + 12, "y1": track_y1 - SLIDER_KNOB_R - 2,
                    "x2": PANEL_X + PANEL_W - 12, "y2": track_y2 + SLIDER_KNOB_R + 2,
                    "track_x": cx, "track_y1": track_y1, "track_y2": track_y2,
                    "cx": cx, "cy": (track_y1 + track_y2) // 2,
                })
                preview_y = track_y2 + SLIDER_KNOB_R + 22
                items.append({
                    "id": "SIZE_PREVIEW", "type": "size_preview",
                    "x1": PANEL_X + 4, "y1": preview_y - 18,
                    "x2": PANEL_X + PANEL_W - 4, "y2": preview_y + 18,
                    "cx": cx, "cy": preview_y,
                })
                y = preview_y + 22

            elif itype == "color":
                col_in_row = i % 2
                if col_in_row == 0:
                    color_row_y = y
                swatch_cx = PANEL_X + 22 + col_in_row * (PANEL_W - 44)
                swatch_cy = color_row_y + COLOR_ROW_H // 2
                items.append({
                    **item_def,
                    "x1": swatch_cx - 14, "y1": swatch_cy - 14,
                    "x2": swatch_cx + 14, "y2": swatch_cy + 14,
                    "cx": swatch_cx, "cy": swatch_cy,
                })
                if col_in_row == 1 or i == len(section["items"]) - 1:
                    y = color_row_y + COLOR_ROW_H + 4

            else:  # tool, action, toggle
                items.append({
                    **item_def,
                    "x1": PANEL_X + 6, "y1": y,
                    "x2": PANEL_X + PANEL_W - 6, "y2": y + ITEM_H,
                    "cx": cx, "cy": y + ITEM_H // 2,
                })
                y += ITEM_H + 4

        # Divider between sections
        if sec_idx < len(SECTIONS) - 1:
            y += SECTION_GAP // 2
            items.append({
                "id": f"DIV_{sec_idx}", "type": "divider",
                "x1": PANEL_X + 16, "y1": y,
                "x2": PANEL_X + PANEL_W - 16, "y2": y,
                "cx": cx, "cy": y,
            })
            y += SECTION_GAP

    y += 8
    PANEL_H = y - PANEL_Y
    TOOLBAR_ITEMS = items
    return items


build_toolbar_layout()


# ═════════════════════════════════════════════════════════════════════════════
#  SLIDER STATE MACHINE
# ═════════════════════════════════════════════════════════════════════════════

class SliderState:
    """
    Manages the brush-size slider.

    The slider consumes a pointer + 'active' flag each frame:
        active = True when the user is drawing/pinching on the slider
    """

    def __init__(self, min_val: int = BRUSH_MIN, max_val: int = BRUSH_MAX,
                 default: int = BRUSH_DEFAULT):
        self.min_val = min_val
        self.max_val = max_val
        self.value = default
        self.dragging = False
        self._item_cache: Optional[Dict[str, Any]] = None

    @property
    def item(self) -> Optional[Dict[str, Any]]:
        if self._item_cache is None:
            for it in TOOLBAR_ITEMS:
                if it["type"] == "slider":
                    self._item_cache = it
                    break
        return self._item_cache

    def knob_y(self) -> int:
        si = self.item
        if si is None:
            return 0
        t = (self.value - self.min_val) / max(1, self.max_val - self.min_val)
        return int(si["track_y2"] - t * (si["track_y2"] - si["track_y1"]))

    def value_from_y(self, y: int) -> int:
        si = self.item
        if si is None:
            return self.value
        y = max(si["track_y1"], min(si["track_y2"], int(y)))
        t = (si["track_y2"] - y) / max(1, si["track_y2"] - si["track_y1"])
        return int(round(self.min_val + t * (self.max_val - self.min_val)))

    def in_hitbox(self, pt: Tuple[int, int]) -> bool:
        si = self.item
        if si is None:
            return False
        px, py = int(pt[0]), int(pt[1])
        return (si["x1"] <= px <= si["x2"] and
                si["y1"] <= py <= si["y2"])

    def handle(self, pt: Optional[Tuple[int, int]], active: bool) -> bool:
        """
        Called every frame. Returns True if the slider consumed the interaction
        (so the caller should NOT dispatch other toolbar actions).
        """
        if pt is None or not active:
            self.dragging = False
            return False
        if self.dragging:
            self.value = self.value_from_y(int(pt[1]))
            return True
        if self.in_hitbox(pt):
            self.dragging = True
            self.value = self.value_from_y(int(pt[1]))
            return True
        return False


brush_slider = SliderState()


# ═════════════════════════════════════════════════════════════════════════════
#  HIT DETECTION
# ═════════════════════════════════════════════════════════════════════════════

def point_in_toolbar(pt: Optional[Tuple[int, int]]) -> bool:
    if pt is None:
        return False
    return (PANEL_X - 4 <= pt[0] <= PANEL_X + PANEL_W + 4 and
            PANEL_Y - 4 <= pt[1] <= PANEL_Y + PANEL_H + 4)


def hit_toolbar(pt: Optional[Tuple[int, int]]) -> Optional[Dict[str, Any]]:
    if not point_in_toolbar(pt):
        return None
    px, py = int(pt[0]), int(pt[1])
    for it in TOOLBAR_ITEMS:
        t = it["type"]
        if t in ("divider", "label", "size_preview"):
            continue
        if t == "color":
            if (px - it["cx"]) ** 2 + (py - it["cy"]) ** 2 <= 15 ** 2:
                return it
            continue
        if it["x1"] <= px <= it["x2"] and it["y1"] <= py <= it["y2"]:
            return it
    return None


# ═════════════════════════════════════════════════════════════════════════════
#  TOOLTIP
# ═════════════════════════════════════════════════════════════════════════════

def _draw_tooltip(frame: np.ndarray, text: str,
                  anchor_x: int, anchor_y: int) -> None:
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale, thick = 0.40, 1
    (tw, th), _ = cv2.getTextSize(text, font, scale, thick)
    pad_x, pad_y = 10, 6
    bw, bh = tw + pad_x * 2, th + pad_y * 2
    bx = int(anchor_x + 12)
    by = int(anchor_y - bh // 2)
    bx = max(4, min(bx, frame.shape[1] - bw - 4))
    by = max(4, min(by, frame.shape[0] - bh - 4))
    _alpha_rect(frame, bx, by, bx + bw, by + bh, TB["tooltip_bg"], 0.92, 6)
    cv2.putText(frame, text, (bx + pad_x, by + pad_y + th),
                font, scale, TB["tooltip_text"], thick, cv2.LINE_AA)


# ═════════════════════════════════════════════════════════════════════════════
#  MAIN TOOLBAR RENDERER
# ═════════════════════════════════════════════════════════════════════════════

def draw_toolbar(frame: np.ndarray, tool: str, color_idx: int,
                 grid_on: bool, hover_pt: Optional[Tuple[int, int]]) -> None:
    """Render the entire vertical toolbar panel."""
    x1, y1 = PANEL_X, PANEL_Y
    x2, y2 = PANEL_X + PANEL_W, PANEL_Y + PANEL_H

    _draw_soft_shadow(frame, x1, y1, x2, y2, radius=PANEL_R,
                      offset_x=3, offset_y=5, blur_k=23,
                      alpha=TB["shadow_alpha"])
    _glass_panel(frame, x1, y1, x2, y2, color=TB["bg"],
                 alpha=TB["bg_alpha"], blur_k=11, radius=PANEL_R)
    _rounded_outline(frame, x1, y1, x2, y2, TB["border"], PANEL_R, 1)

    hover = hit_toolbar(hover_pt)

    for it in TOOLBAR_ITEMS:
        itype = it["type"]

        # ─── Section label ────────────────────────────────────────────────
        if itype == "label":
            cv2.putText(frame, it["text"],
                        (int(it["x1"]), int(it["y2"] - 3)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.30,
                        TB["section_label"], 1, cv2.LINE_AA)
            continue

        # ─── Divider ──────────────────────────────────────────────────────
        if itype == "divider":
            cv2.line(frame, (int(it["x1"]), int(it["cy"])),
                     (int(it["x2"]), int(it["cy"])),
                     TB["divider"], 1, cv2.LINE_AA)
            continue

        # ─── Slider ───────────────────────────────────────────────────────
        if itype == "slider":
            tx = int(it["track_x"])
            ty1, ty2 = int(it["track_y1"]), int(it["track_y2"])
            ky = brush_slider.knob_y()

            # Track
            cv2.line(frame, (tx, ty1), (tx, ty2),
                     TB["slider_track"], 4, cv2.LINE_AA)
            # Filled portion (top → knob)
            cv2.line(frame, (tx, ty1), (tx, ky),
                     TB["slider_fill"], 4, cv2.LINE_AA)
            # Tick marks
            for tf in (0.0, 0.25, 0.5, 0.75, 1.0):
                tick_y = int(ty2 - tf * (ty2 - ty1))
                cv2.line(frame, (tx + 8, tick_y), (tx + 12, tick_y),
                         TB["slider_track"], 1, cv2.LINE_AA)
            # Knob
            cv2.circle(frame, (tx, ky), SLIDER_KNOB_R + 3,
                       (0, 0, 0), -1, cv2.LINE_AA)  # base shadow
            cv2.circle(frame, (tx, ky), SLIDER_KNOB_R + 2,
                       (200, 200, 200), -1, cv2.LINE_AA)
            knob_col = (TB["selected_ring"] if brush_slider.dragging
                        else TB["slider_knob"])
            cv2.circle(frame, (tx, ky), SLIDER_KNOB_R, knob_col,
                       -1, cv2.LINE_AA)
            cv2.circle(frame, (tx, ky), SLIDER_KNOB_R,
                       TB["slider_knob_border"], 2, cv2.LINE_AA)
            cv2.circle(frame, (tx, ky), 3, (255, 255, 255),
                       -1, cv2.LINE_AA)
            continue

        # ─── Size preview ─────────────────────────────────────────────────
        if itype == "size_preview":
            preview_r = max(2, min(16, brush_slider.value // 2))
            cv2.circle(frame, (int(it["cx"]), int(it["cy"])),
                       preview_r, TB["icon"], -1, cv2.LINE_AA)
            val_text = f"{brush_slider.value}px"
            (tw, _), _ = cv2.getTextSize(val_text,
                                         cv2.FONT_HERSHEY_SIMPLEX, 0.34, 1)
            cv2.putText(frame, val_text,
                        (int(it["cx"] - tw // 2),
                         int(it["cy"] + preview_r + 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.34,
                        TB["text_light"], 1, cv2.LINE_AA)
            continue

        # ─── Selection / hover state ─────────────────────────────────────
        selected = (
            (itype == "tool"   and it["id"] == tool) or
            (itype == "color"  and it.get("color_idx") == color_idx) or
            (itype == "toggle" and it["id"] == "GRID" and grid_on)
        )
        hovered = hover is not None and hover["id"] == it["id"]
        cx, cy = int(it["cx"]), int(it["cy"])

        # ─── Color swatch ────────────────────────────────────────────────
        if itype == "color":
            if selected:
                cv2.circle(frame, (cx, cy), 15, TB["selected_ring"],
                           2, cv2.LINE_AA)
            elif hovered:
                cv2.circle(frame, (cx, cy), 14, TB["hover_bg"],
                           -1, cv2.LINE_AA)
            if it["id"] == "COL_RAINBOW":
                icon_rainbow(frame, cx, cy)
            else:
                active_palette = LIGHT_PALETTE if is_light_mode else DARK_PALETTE
                swatch_bgr = active_palette[it["color_idx"]][1]
                it["bgr"] = swatch_bgr
                it["name"] = active_palette[it["color_idx"]][0]
                cv2.circle(frame, (cx, cy), 11, swatch_bgr,
                           -1, cv2.LINE_AA)
                ring = TB["selected_ring"] if selected else (195, 195, 195)
                cv2.circle(frame, (cx, cy), 11, ring, 1, cv2.LINE_AA)
            continue

        # ─── Icon buttons (tool / action / toggle) ───────────────────────
        if selected or hovered:
            bg = TB["selected_bg"] if selected else TB["hover_bg"]
            _rounded_fill(frame, it["x1"], it["y1"],
                          it["x2"], it["y2"], bg, 10)
            if selected:
                cv2.line(frame,
                         (int(it["x1"]) + 2, int(it["y1"]) + 8),
                         (int(it["x1"]) + 2, int(it["y2"]) - 8),
                         TB["icon_active"], 3, cv2.LINE_AA)

        icon_col = TB["icon_active"] if selected else TB["icon"]
        if it.get("danger"):
            icon_col = TB["danger"]

        if "icon" in it:
            ICONS[it["icon"]](frame, cx, cy - 4, icon_col)
            label = TOOL_LABELS.get(it["id"], "")
            if label:
                (tw, _), _ = cv2.getTextSize(label,
                                             cv2.FONT_HERSHEY_SIMPLEX,
                                             0.28, 1)
                text_col = TB["icon_active"] if selected else TB["text_light"]
                if it.get("danger"):
                    text_col = TB["danger"]
                cv2.putText(frame, label,
                            (int(cx - tw // 2), int(cy + 14)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.28,
                            text_col, 1, cv2.LINE_AA)

    # ─── Tooltip on hover ────────────────────────────────────────────────
    if hover and hover["type"] not in ("divider", "label",
                                        "size_preview", "slider"):
        label = hover.get("name") or TOOL_LABELS.get(hover["id"], hover["id"])
        _draw_tooltip(frame, label, int(hover["x2"]), int(hover["cy"]))


# ═════════════════════════════════════════════════════════════════════════════
#  CURSOR OVERLAY
# ═════════════════════════════════════════════════════════════════════════════

def draw_cursor_overlay(frame: np.ndarray, pt: Optional[Tuple[int, int]],
                        tool: str, color_bgr: Tuple[int, int, int],
                        brush_radius: int) -> None:
    """Real-time pointer feedback in the canvas area."""
    if pt is None or point_in_toolbar(pt):
        return
    x, y = int(pt[0]), int(pt[1])
    r = int(max(2, brush_radius))

    if tool == "DRAW":
        cv2.circle(frame, (x, y), r, color_bgr, 1, cv2.LINE_AA)
        cv2.circle(frame, (x, y), 2, color_bgr, -1, cv2.LINE_AA)
    elif tool == "ERASE":
        cv2.circle(frame, (x, y), r, (130, 130, 130), 1, cv2.LINE_AA)
        cv2.line(frame, (x - 5, y), (x + 5, y),
                 (130, 130, 130), 1, cv2.LINE_AA)
        cv2.line(frame, (x, y - 5), (x, y + 5),
                 (130, 130, 130), 1, cv2.LINE_AA)
    elif tool == "PAN":
        for dx, dy in ((0, -10), (0, 10), (-10, 0), (10, 0)):
            cv2.arrowedLine(frame, (x, y), (x + dx, y + dy),
                            M["accent"], 2, tipLength=0.5,
                            line_type=cv2.LINE_AA)


# ═════════════════════════════════════════════════════════════════════════════
#  STATUS HUD  (bottom-left, right of panel)
# ═════════════════════════════════════════════════════════════════════════════

# def draw_status_hud(frame: np.ndarray, tool: str, color_name: str,
#                     brush_size: int, grid_on: bool,
#                     fps: float = 0.0, hands: int = 0) -> None:
#     """Compact bottom-left readout of current session state."""
#     lines: List[str] = [TOOL_LABELS.get(tool, tool)]
#     lines.append(f"{color_name}  |  {brush_size}px")
#     if grid_on:
#         lines.append("Grid: ON")
#     if hands > 0:
#         lines.append(f"Hands: {hands}")
#     if fps > 0.0:
#         lines.append(f"FPS: {fps:.0f}")

#     font, scale, thick = cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1
#     pad_x, pad_y, line_h = 12, 8, 18
#     max_w = max(cv2.getTextSize(l, font, scale, thick)[0][0] for l in lines)
#     bw = max_w + pad_x * 2
#     bh = line_h * len(lines) + pad_y * 2
#     bx = PANEL_X + PANEL_W + 14
#     by = int(FRAME_H - bh - 14)

#     _alpha_rect(frame, bx, by, bx + bw, by + bh, M["surface"], 0.78, 10)

#     for i, line in enumerate(lines):
#         ty = int(by + pad_y + (i + 1) * line_h - 4)
#         col = M["accent"] if i == 0 else M["on_surface"]
#         cv2.putText(frame, line, (bx + pad_x, ty),
#                     font, scale, col, thick, cv2.LINE_AA)


# # ═════════════════════════════════════════════════════════════════════════════
# print(f"[CELL 2] UI Ready  |  Panel {PANEL_W}x{PANEL_H} @ ({PANEL_X},{PANEL_Y})  "
#       f"|  Items: {len(TOOLBAR_ITEMS)}  |  Brush: {BRUSH_MIN}-{BRUSH_MAX}px")


def draw_status_hud(frame: np.ndarray, tool: str, color_name: str,
                    brush_size: int, grid_on: bool,
                    fps: float = 0.0, hands: int = 0) -> None:
    """Compact bottom-left readout, safely clamped inside the frame."""
    lines: List[str] = [TOOL_LABELS.get(tool, tool)]
    lines.append(f"{color_name}  |  {brush_size}px")
    if grid_on:
        lines.append("Grid: ON")
    if hands > 0:
        lines.append(f"Hands: {hands}")
    if fps > 0.0:
        lines.append(f"FPS: {fps:.0f}")

    font, scale, thick = cv2.FONT_HERSHEY_SIMPLEX, 0.36, 1
    pad_x, pad_y, line_h = 10, 6, 16

    max_w = max(cv2.getTextSize(l, font, scale, thick)[0][0] for l in lines)
    bw = max_w + pad_x * 2
    bh = line_h * len(lines) + pad_y * 2

    # Anchor to the right of the toolbar panel, clamped inside frame
    bx = PANEL_X + PANEL_W + 12
    by = FRAME_H - bh - 12
    bx = max(4, min(bx, FRAME_W - bw - 4))
    by = max(4, min(by, FRAME_H - bh - 4))

    _alpha_rect(frame, bx, by, bx + bw, by + bh, M["surface"], 0.78, 10)

    for i, line in enumerate(lines):
        ty = int(by + pad_y + (i + 1) * line_h - 4)
        col = M["accent"] if i == 0 else M["on_surface"]
        cv2.putText(frame, line, (bx + pad_x, ty),
                    font, scale, col, thick, cv2.LINE_AA)

# ==============================================================================
# CELL 3: MULTI-HAND GESTURE ENGINE & TRANSFORM MATH
# ==============================================================================

MAX_HANDS = 4
GESTURE_MATCH_PX = 150
ZOOM_MIN = 0.45
ZOOM_MAX = 3.2

# Set to True later to re-enable two-finger gesture zoom.
GESTURE_ZOOM_ENABLED = False

# Global Tracking States
zoom_state = {"scale": 1.0, "distance": None, "anchor": None}
hand_tracks = [
    {"last_wrist": None, "prev_draw": None, "stroke_open": False, "shape_start": None}
    for _ in range(MAX_HANDS)
]

def finger_states(lm):
    """Calculates boolean states [Thumb, Index, Middle, Ring, Pinky] (True = Raised)"""
    f = [lm[4].x < lm[3].x] # Thumb orientation
    for tip in (8, 12, 16, 20):
        f.append(lm[tip].y < lm[tip - 2].y)
    return f

def px(lm, i, w, h):
    return (int(lm[i].x * w), int(lm[i].y * h))

def dist(a, b):
    return float(np.hypot(b[0] - a[0], b[1] - a[1]))

def gesture_features(lm, w, h):
    f_states = finger_states(lm)
    return {
        "lm": lm,
        "fingers": f_states,
        "idx": px(lm, 8, w, h),
        "mid": px(lm, 12, w, h),
        "wrist": px(lm, 0, w, h),
        "palm": px(lm, 9, w, h),
    }

def is_open_palm(f):  return all(f["fingers"])
def is_closed_hand(f): return not any(f["fingers"])
def is_two_finger(f):
    fs = f["fingers"]
    return fs[1] and fs[2] and not fs[0] and not fs[3] and not fs[4]
def is_draw_finger(f):
    fs = f["fingers"]
    return fs[1] and not fs[2] and not fs[3] and not fs[4]

def match_hand_tracks(features, tracks):
    """Greedy Nearest-Neighbor matching tracking IDs between frames."""
    assigned = {}
    free = set(range(MAX_HANDS))
    pairs = []
    for fi, f in enumerate(features):
        for ti in range(MAX_HANDS):
            if tracks[ti]["last_wrist"] is None: continue
            d = dist(f["wrist"], tracks[ti]["last_wrist"])
            if d <= GESTURE_MATCH_PX:
                pairs.append((d, fi, ti))
    for _, fi, ti in sorted(pairs):
        if fi in assigned or ti not in free: continue
        assigned[fi] = ti
        free.remove(ti)
    for fi in range(len(features)):
        if fi not in assigned and free:
            ti = min(free)
            assigned[fi] = ti
            free.remove(ti)
    return assigned

def reset_track(track):
    track["last_wrist"] = None
    track["prev_draw"] = None
    track["stroke_open"] = False
    track["shape_start"] = None

# ── Matrix Transform Actions ──
def pan_canvas(canvas, dx, dy):
    M_pan = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(canvas, M_pan, (FRAME_W, FRAME_H),
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))

def zoom_canvas(canvas, anchor, scale):
    """Smooth scale affine transform around an arbitrary hand centroid."""
    scale = float(np.clip(scale, ZOOM_MIN / max(zoom_state["scale"], 1e-6),
                          ZOOM_MAX / max(zoom_state["scale"], 1e-6)))
    cx, cy = anchor
    Mz = np.float32([[scale, 0, (1 - scale) * cx],
                     [0, scale, (1 - scale) * cy]])
    return cv2.warpAffine(canvas, Mz, (FRAME_W, FRAME_H),
                          flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))

print("[CELL 3] Gesture features, affine matrices, and tracking loops built successfully.")

# ==============================================================================
# CELL 4: MEDIAPIPE TASKS LIVE-STREAM WORKER
# ==============================================================================

# Expose Tasks APIs
BaseOptions           = mp.tasks.BaseOptions
HandLandmarker        = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
HandLandmarkerResult  = mp.tasks.vision.HandLandmarkerResult
VisionRunningMode     = mp.tasks.vision.RunningMode

latest_result = None
result_lock   = threading.Lock()

def hand_result_callback(result: HandLandmarkerResult, output_image, ts: int): # type: ignore
    """Asynchronous pipeline callback invoked on finished track frames."""
    global latest_result
    with result_lock:
        latest_result = result

# Options mapping matching task structures
options = HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL_PATH),
    running_mode=VisionRunningMode.LIVE_STREAM,
    num_hands=MAX_HANDS,
    min_hand_detection_confidence=0.7,
    min_hand_presence_confidence=0.7,
    min_tracking_confidence=0.5,
    result_callback=hand_result_callback,
)

print("[CELL 4] Live-Stream pipeline configuration built. Worker ready to load task file.")

# # ==============================================================================
# # CELL 5: ORCHESTRATION LOOP & SYSTEM EXECUTION
# # ==============================================================================
# import numpy as np
# # ── Secondary UI Drawing Helpers ──
# def merge_canvas(frame, canvas):
#     mask  = np.any(canvas > 10, axis=2)
#     mask3 = np.stack([mask, mask, mask], axis=2)
#     return np.where(mask3, canvas, frame)

# def draw_shape(dst, p0, p1, color, thick, kind):
#     if kind == "line":
#         cv2.line(dst, p0, p1, color, thick, cv2.LINE_AA)
#     elif kind == "rect":
#         cv2.rectangle(dst, p0, p1, color, thick)
#     elif kind == "circle":
#         r = int(dist(p0, p1))
#         cv2.circle(dst, p0, r, color, thick, cv2.LINE_AA)
#     elif kind == "triangle":
#         mid_x = (p0[0] + p1[0]) // 2
#         pts = np.array([[mid_x, p0[1]], [p1[0], p1[1]], [p0[0], p1[1]]], np.int32)
#         cv2.polylines(dst, [pts], True, color, thick, cv2.LINE_AA)

# def draw_grid(frame):
#     overlay = frame.copy()
#     step, col = 40, (210, 210, 210)
#     for x in range(0, FRAME_W, step):
#         cv2.line(overlay, (x, 0), (x, FRAME_H), col, 1)
#     for y in range(0, FRAME_H, step):
#         cv2.line(overlay, (0, y), (FRAME_W, y), col, 1)
#     cv2.addWeighted(overlay, 0.12, frame, 0.88, 0, frame)

# def draw_badge(frame, mode, color, hand_count=0, zoom=1.0):
#     labels = {
#         "DRAW": "Draw", "ERASE": "Erase", "PAN": "Move canvas",
#         "ZOOM": "Zoom", "SHAPE": "Shape", "IDLE": "Idle"
#     }
#     title = labels.get(mode, mode)
#     text = f"{title}  |  {hand_count} hands  |  {zoom:.2f}x"
#     (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.47, 1)
#     x, y = 16, FRAME_H - 16
#     _rounded_fill(frame, x - 10, y - th - 12, x + tw + 12, y + 9, (26, 26, 32), 13)
#     cv2.circle(frame, (x + 1, y - th // 2 - 2), 5, color, -1, cv2.LINE_AA)
#     cv2.putText(frame, text, (x + 12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.47, (235, 235, 238), 1, cv2.LINE_AA)

# def draw_hud(frame):
#     lines = [
#         ("One finger", "draw / erase"),
#         ("Two fingers", "zoom"),
#         ("Open hand", "move canvas"),
#         ("Closed hand", "idle"),
#     ]
#     x1, y1, x2, y2 = FRAME_W - 208, FRAME_H - 148, FRAME_W - 16, FRAME_H - 16
#     _rounded_fill(frame, x1, y1, x2, y2, (28, 28, 34), 16)
#     cv2.putText(frame, "GESTURES", (x1 + 16, y1 + 22), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (170, 180, 205), 1, cv2.LINE_AA)
#     for i, (a, b) in enumerate(lines):
#         yy = y1 + 45 + i * 23
#         cv2.putText(frame, a, (x1 + 16, yy), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (232, 232, 238), 1, cv2.LINE_AA)
#         cv2.putText(frame, b, (x1 + 102, yy), cv2.FONT_HERSHEY_SIMPLEX, 0.34, (155, 155, 166), 1, cv2.LINE_AA)

# def draw_cursor(frame, pos, tool, brush, color):
#     if tool == "DRAW":
#         cv2.circle(frame, pos, brush, color, 2, cv2.LINE_AA)
#         cv2.circle(frame, pos, 3, color, -1, cv2.LINE_AA)
#     elif tool == "ERASE":
#         cv2.circle(frame, pos, 24, M["error"], 2, cv2.LINE_AA)
#         cv2.line(frame, (pos[0] - 24, pos[1]), (pos[0] + 24, pos[1]), M["error"], 1, cv2.LINE_AA)
#         cv2.line(frame, (pos[0], pos[1] - 24), (pos[0], pos[1] + 24), M["error"], 1, cv2.LINE_AA)
#     elif tool == "PAN":
#         for dx, dy in ((18, 0), (-18, 0), (0, 18), (0, -18)):
#             cv2.arrowedLine(frame, pos, (pos[0] + dx, pos[1] + dy), M["secondary"], 2, tipLength=0.45, line_type=cv2.LINE_AA)
#     elif tool == "SHAPE":
#         cv2.circle(frame, pos, 8, color, 2, cv2.LINE_AA)

# HAND_CONN = [
#     (0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8),
#     (0, 9), (9, 10), (10, 11), (11, 12), (0, 13), (13, 14), (14, 15), (15, 16),
#     (0, 17), (17, 18), (18, 19), (19, 20), (5, 9), (9, 13), (13, 17)
# ]

# def draw_skeleton(frame, lm, w, h):
#     for s, e in HAND_CONN:
#         cv2.line(frame, px(lm, s, w, h), px(lm, e, w, h), (180, 180, 180), 1, cv2.LINE_AA)
#     for i in range(21):
#         rad = 5 if i in (4, 8, 12, 16, 20) else 3
#         cv2.circle(frame, px(lm, i, w, h), rad, (220, 220, 220), -1, cv2.LINE_AA)

# # ── Shared Session State ──
# canvas     = np.zeros((FRAME_H, FRAME_W, 3), dtype=np.uint8)
# undo_stack = deque(maxlen=25)
# redo_stack = deque(maxlen=25)

# tool         = "DRAW"
# color_idx    = 0
# rainbow_i    = 0
# size_idx     = 1
# grid_on      = False
# shape_kind   = "line"

# fps_buf   = deque(maxlen=30)
# prev_time = time.time()
# cooldowns = {}
# CD        = 0.45

# def current_color():
#     if color_idx == 5: return RAINBOW_CYCLE[rainbow_i]
#     return PALETTE[color_idx][1]

# def current_brush(): return SIZE_PRESETS[size_idx]

# def cd_ok(key, gap=None):
#     g = gap or CD
#     now = time.time()
#     if now - cooldowns.get(key, 0) >= g:
#         cooldowns[key] = now
#         return True
#     return False

# def push_undo():
#     undo_stack.append(canvas.copy())
#     redo_stack.clear()

# def do_undo():
#     global canvas
#     if undo_stack:
#         redo_stack.append(canvas.copy())
#         canvas = undo_stack.pop()

# def do_redo():
#     global canvas
#     if redo_stack:
#         undo_stack.append(canvas.copy())
#         canvas = redo_stack.pop()

# def do_clear():
#     global canvas
#     push_undo()
#     canvas[:] = 0

# def insert_image():
#     for name in ("insert.png", "image.png", "photo.png"):
#         if os.path.exists(name):
#             pic = cv2.imread(name)
#             if pic is None: continue
#             push_undo()
#             ph, pw = pic.shape[:2]
#             max_w, max_h = 360, 280
#             scale = min(max_w / pw, max_h / ph, 1.0)
#             pic = cv2.resize(pic, (int(pw * scale), int(ph * scale)))
#             ph, pw = pic.shape[:2]
#             x0, y0 = (FRAME_W - pw) // 2, (FRAME_H - ph) // 2
#             canvas[y0:y0 + ph, x0:x0 + pw] = pic
#             print(f"[IMAGE] Imported '{name}' successfully.")
#             return
#     print("[IMAGE] Image asset not found. Place 'insert.png' in this directory.")

# def apply_toolbar_item(it):
#     global tool, color_idx, rainbow_i, size_idx, grid_on, shape_kind
#     iid = it["id"]
#     if it["type"] == "tool":
#         if iid == "SHAPE" and tool == "SHAPE":
#             shape_kind = SHAPE_KINDS[(SHAPE_KINDS.index(shape_kind) + 1) % len(SHAPE_KINDS)]
#         tool = iid
#     elif it["type"] == "color":
#         if iid == "COL_RAINBOW":
#             if color_idx == 5: rainbow_i = (rainbow_i + 1) % len(RAINBOW_CYCLE)
#             color_idx = 5
#         else: color_idx = it["color_idx"]
#     elif it["type"] == "size":
#         if iid == "SIZE_MINUS":   size_idx = max(0, size_idx - 1)
#         elif iid == "SIZE_PLUS":  size_idx = min(len(SIZE_PRESETS) - 1, size_idx + 1)
#         else:                     size_idx = it["size_idx"]
#     elif it["type"] == "toggle" and iid == "GRID":
#         grid_on = not grid_on
#     elif it["type"] == "action":
#         if iid == "UNDO":    do_undo()
#         elif iid == "REDO":  do_redo()
#         elif iid == "CLEAR": do_clear()
#         elif iid == "IMAGE": insert_image()

# # Mouse fallback handler
# def on_mouse(event, x, y, flags, param):
#     if event == cv2.EVENT_LBUTTONDOWN:
#         it = hit_toolbar((x, y))
#         if it is not None: apply_toolbar_item(it)

# # Initialize Video Captures
# cap = cv2.VideoCapture(0)
# cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_W)
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)

# cv2.namedWindow("Air Whiteboard")
# cv2.setMouseCallback("Air Whiteboard", on_mouse)

# # ── MAIN EXECUTION LOOP ──
# with HandLandmarker.create_from_options(options) as landmarker:
#     print("[SYSTEM] Camera capture session active. Loop running...")
#     while True:
#         ok, frame = cap.read()
#         if not ok: break
        
#         frame = cv2.flip(frame, 1)
#         h, w, _ = frame.shape
        
#         now = time.time()
#         fps_buf.append(1.0 / max(now - prev_time, 1e-5))
#         prev_time = now
        
#         rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
#         landmarker.detect_async(mp_img, int(time.time() * 1000))
        
#         with result_lock:
#             cur = latest_result
            
#         color = current_color()
#         brush_size = current_brush()
#         mode = "IDLE"
#         sidebar_hover = None
#         active_features = []
        
#         if cur and cur.hand_landmarks:
#             features = [gesture_features(lm, w, h) for lm in cur.hand_landmarks]
#             active_features = features[:MAX_HANDS]
#             assignment = match_hand_tracks(active_features, hand_tracks)
            
#             for fi, ti in assignment.items():
#                 hand_tracks[ti]["last_wrist"] = active_features[fi]["wrist"]
#                 draw_skeleton(frame, active_features[fi]["lm"], w, h)
                
#             for f in active_features:
#                 if is_draw_finger(f) and point_in_toolbar(f["idx"]):
#                     sidebar_hover = f["idx"]
#                     it = hit_toolbar(f["idx"])
#                     if it is not None and cd_ok(it["id"]):
#                         apply_toolbar_item(it)
#                     break
                    
#             hands_in_canvas = [f for f in active_features if not point_in_toolbar(f["idx"])]
#             zoom_hands = [f for f in hands_in_canvas if is_two_finger(f)]
#             open_hands = [f for f in hands_in_canvas if is_open_palm(f)]
            
#             if zoom_hands:
#                 mode = "ZOOM"
#                 anchors = [((f["idx"][0] + f["mid"][0]) // 2, (f["idx"][1] + f["mid"][1]) // 2) for f in zoom_hands]
#                 dists = [dist(f["idx"], f["mid"]) for f in zoom_hands]
#                 anchor = (int(np.mean([p[0] for p in anchors])), int(np.mean([p[1] for p in anchors])))
#                 distance_now = float(np.mean(dists))
#                 if zoom_state["distance"] is not None and zoom_state["distance"] > 10:
#                     rel = distance_now / zoom_state["distance"]
#                     scale_step = 1.0 + (rel - 1.0) * 0.72
#                     if abs(rel - 1.0) > 0.012:
#                         canvas = zoom_canvas(canvas, anchor, scale_step)
#                         zoom_state["scale"] = float(np.clip(zoom_state["scale"] * scale_step, ZOOM_MIN, ZOOM_MAX))
#                 zoom_state["distance"] = distance_now
#                 zoom_state["anchor"] = anchor
#                 for f in zoom_hands:
#                     cv2.line(frame, f["idx"], f["mid"], (170, 110, 40), 2, cv2.LINE_AA)
#                 for track in hand_tracks:
#                     track["stroke_open"] = False; track["prev_draw"] = None; track["shape_start"] = None
                    
#             elif open_hands:
#                 mode = "PAN"
#                 centers = [f["palm"] for f in open_hands]
#                 anchor = (int(np.mean([p[0] for p in centers])), int(np.mean([p[1] for p in centers])))
#                 zoom_state["distance"] = None
#                 if prev_pan_pt is None: prev_pan_pt = anchor
#                 else:
#                     dx, dy = anchor[0] - prev_pan_pt[0], anchor[1] - prev_pan_pt[1]
#                     if abs(dx) > 1 or abs(dy) > 1: canvas = pan_canvas(canvas, dx, dy)
#                     prev_pan_pt = anchor
#                 draw_cursor(frame, anchor, "PAN", 0, M["secondary"])
#                 for track in hand_tracks:
#                     track["stroke_open"] = False; track["prev_draw"] = None; track["shape_start"] = None
                    
#             else:
#                 prev_pan_pt = None
#                 zoom_state["distance"] = None
#                 for fi, ti in assignment.items():
#                     f = active_features[fi]
#                     track = hand_tracks[ti]
#                     if point_in_toolbar(f["idx"]): continue
#                     if is_closed_hand(f):
#                         track["stroke_open"] = False; track["prev_draw"] = None; track["shape_start"] = None
#                         continue
#                     if is_draw_finger(f):
#                         pt = f["idx"]
#                         if tool == "DRAW":
#                             mode = "DRAW"
#                             if not track["stroke_open"]:
#                                 push_undo(); track["stroke_open"] = True; track["prev_draw"] = pt
#                             elif track["prev_draw"] is not None:
#                                 cv2.line(canvas, track["prev_draw"], pt, color, brush_size, cv2.LINE_8)
#                                 track["prev_draw"] = pt
#                             draw_cursor(frame, f["idx"], "DRAW", brush_size, color)
#                         elif tool == "ERASE":
#                             mode = "ERASE"
#                             if not track["stroke_open"]:
#                                 push_undo(); track["stroke_open"] = True; track["prev_draw"] = pt
#                             elif track["prev_draw"] is not None:
#                                 cv2.line(canvas, track["prev_draw"], pt, (0, 0, 0), 45, cv2.LINE_8)
#                                 track["prev_draw"] = pt
#                             draw_cursor(frame, f["idx"], "ERASE", 24, M["error"])
#                         elif tool == "SHAPE":
#                             mode = "SHAPE"
#                             if not track["stroke_open"]:
#                                 push_undo(); track["stroke_open"] = True; track["shape_start"] = pt
#                             track["prev_draw"] = pt
#                             if track["shape_start"] is not None:
#                                 draw_shape(frame, track["shape_start"], pt, color, brush_size, shape_kind)
#                             draw_cursor(frame, f["idx"], "SHAPE", brush_size, color)
#                     else:
#                         if track["stroke_open"] and tool == "SHAPE" and track["shape_start"] is not None and track["prev_draw"] is not None:
#                             draw_shape(canvas, track["shape_start"], track["prev_draw"], color, brush_size, shape_kind)
#                         track["stroke_open"] = False; track["prev_draw"] = None; track["shape_start"] = None
                        
#                 active_track_ids = set(assignment.values())
#                 for ti, track in enumerate(hand_tracks):
#                     if ti not in active_track_ids:
#                         if track["stroke_open"] and tool == "SHAPE" and track["shape_start"] is not None and track["prev_draw"] is not None:
#                             draw_shape(canvas, track["shape_start"], track["prev_draw"], color, brush_size, shape_kind)
#                         reset_track(track)
#         else:
#             prev_pan_pt = None
#             zoom_state["distance"] = None
#             for track in hand_tracks:
#                 if track["stroke_open"] and tool == "SHAPE" and track["shape_start"] is not None and track["prev_draw"] is not None:
#                     draw_shape(canvas, track["shape_start"], track["prev_draw"], color, brush_size, shape_kind)
#                 reset_track(track)
                
#         frame = merge_canvas(frame, canvas)
#         if grid_on: draw_grid(frame)
#         draw_toolbar(frame, tool, color_idx, size_idx, grid_on, sidebar_hover)
#         draw_badge(frame, mode, color, len(active_features), zoom_state["scale"])
#         draw_hud(frame)
        
#         cv2.imshow("Air Whiteboard", frame)
#         key = cv2.waitKey(1) & 0xFF
#         if key == ord("q"):
#             break
#         elif key == ord("z"): do_undo()
#         elif key == ord("y"): do_redo()
#         elif key == ord("c"): do_clear()
#         elif key == ord("s"):
#             fname = f"drawing_{int(time.time())}.png"
#             cv2.imwrite(fname, canvas)
#             print(f"[SAVED] '{fname}'")
#         elif key == ord("1"): tool = "DRAW"
#         elif key == ord("2"): tool = "ERASE"
#         elif key == ord("3"): tool = "PAN"
#         elif key == ord("4"): tool = "SHAPE"
#         elif key in (ord("+"), ord("=")):
#             scale_step = 1.10
#             canvas = zoom_canvas(canvas, (FRAME_W // 2, FRAME_H // 2), scale_step)
#             zoom_state["scale"] = min(ZOOM_MAX, zoom_state["scale"] * scale_step)
#         elif key in (ord("-"), ord("_")):
#             scale_step = 0.90
#             canvas = zoom_canvas(canvas, (FRAME_W // 2, FRAME_H // 2), scale_step)
#             zoom_state["scale"] = max(ZOOM_MIN, zoom_state["scale"] * scale_step)
#         elif key == ord("0"):
#             zoom_state["scale"] = 1.0
#             print("[VIEW] Zoom scale reset.")

# cap.release()
# cv2.destroyAllWindows()
# print("[SYSTEM] Active captures closed cleanly.")

# ─────────────────────────────────────────────────────────────────────────────
#  VIRTUAL CANVAS SYSTEM (pan without content loss)
# ─────────────────────────────────────────────────────────────────────────────
#
#  The visible canvas is a viewport into a much larger virtual buffer.
#  Panning moves the viewport offset instead of shifting pixels — so
#  nothing is ever discarded. Drawing coordinates are translated from
#  screen space to virtual space by adding the viewport offset.
#
#  Virtual buffer size: 3× the viewport in each direction, centered.

VCANVAS_SCALE: int = 3  # virtual canvas is 3× viewport size
VCANVAS_W: int = FRAME_W * VCANVAS_SCALE
VCANVAS_H: int = FRAME_H * VCANVAS_SCALE

# Viewport offset: top-left corner of the visible region within vcanvas
viewport_x: int = (VCANVAS_W - FRAME_W) // 2
viewport_y: int = (VCANVAS_H - FRAME_H) // 2


def screen_to_virtual(pt: Tuple[int, int]) -> Tuple[int, int]:
    """Convert screen-space pointer to virtual-canvas coordinates."""
    return (pt[0] + viewport_x, pt[1] + viewport_y)


def get_viewport(vcanvas: np.ndarray) -> np.ndarray:
    """Extract the currently visible region from the virtual canvas."""
    return vcanvas[viewport_y:viewport_y + FRAME_H,
                   viewport_x:viewport_x + FRAME_W]


def pan_viewport(dx: int, dy: int) -> None:
    """Move the viewport by (dx, dy), clamped to virtual-canvas bounds."""
    global viewport_x, viewport_y
    # Note: dragging hand right should reveal content on the left,
    # which means the viewport moves LEFT. Invert dx/dy.
    viewport_x = max(0, min(VCANVAS_W - FRAME_W, viewport_x - dx))
    viewport_y = max(0, min(VCANVAS_H - FRAME_H, viewport_y - dy))


def reset_viewport() -> None:
    global viewport_x, viewport_y
    viewport_x = (VCANVAS_W - FRAME_W) // 2
    viewport_y = (VCANVAS_H - FRAME_H) // 2

# # ==============================================================================
# # CELL 5 — ORCHESTRATION LOOP & SYSTEM EXECUTION
# # ==============================================================================
# """
# Air Whiteboard – Main Application Loop

# Responsibilities:
#     • Capture webcam frames and dispatch them to the async hand-landmarker
#     • Interpret gestures into high-level modes (DRAW / ERASE / PAN / ZOOM / IDLE)
#     • Route pointer input to the vertical toolbar (with slider interaction)
#     • Maintain the drawing canvas, undo/redo stacks, and zoom/pan state
#     • Composite the final frame: canvas → grid → toolbar → cursor → HUD
#     • Handle keyboard shortcuts and mouse fallback for accessibility

# Dependencies (from earlier cells):
#     Cell 1: cv2, np, time, os, deque, mp, HandLandmarker, options, result_lock,
#             latest_result, MAX_HANDS, hand_tracks, zoom_state, prev_pan_pt,
#             ZOOM_MIN, ZOOM_MAX
#     Cell 2: FRAME_W, FRAME_H, PALETTE, RAINBOW_CYCLE, RAINBOW_INDEX, TB, M,
#             brush_slider, point_in_toolbar, hit_toolbar, draw_toolbar,
#             draw_cursor_overlay, draw_status_hud, _rounded_fill, _alpha_rect
#     Cell 3: gesture_features, is_draw_finger, is_two_finger, is_open_palm,
#             is_closed_hand, dist, px, match_hand_tracks, reset_track
#     Cell 4: pan_canvas, zoom_canvas
# """

# # ─────────────────────────────────────────────────────────────────────────────
# #  SESSION STATE
# # ─────────────────────────────────────────────────────────────────────────────
# import numpy as np
# # canvas: np.ndarray = np.zeros((FRAME_H, FRAME_W, 3), dtype=np.uint8)
# canvas: np.ndarray = np.zeros((VCANVAS_H, VCANVAS_W, 3), dtype=np.uint8)
# undo_stack: deque = deque(maxlen=25)
# redo_stack: deque = deque(maxlen=25)

# tool: str        = "DRAW"       # DRAW | ERASE | PAN
# color_idx: int   = 0            # index into PALETTE (RAINBOW_INDEX = rainbow)
# rainbow_i: int   = 0            # position in RAINBOW_CYCLE
# grid_on: bool    = False

# # Timing
# fps_buf: deque   = deque(maxlen=30)
# prev_time: float = time.time()

# # Debounce / cooldown for toolbar taps
# cooldowns: Dict[str, float] = {}
# COOLDOWN_S: float = 0.40


# # ─────────────────────────────────────────────────────────────────────────────
# #  STATE ACCESSORS
# # ─────────────────────────────────────────────────────────────────────────────

# def current_color() -> Tuple[int, int, int]:
#     """Return the active BGR color, advancing the rainbow cycle if selected."""
#     if color_idx == RAINBOW_INDEX:
#         return RAINBOW_CYCLE[rainbow_i]
#     return PALETTE[color_idx][1]


# def current_color_name() -> str:
#     if color_idx == RAINBOW_INDEX:
#         return "Rainbow"
#     return PALETTE[color_idx][0]


# def current_brush() -> int:
#     """Continuous brush size from the slider (2–40 px)."""
#     return brush_slider.value


# def eraser_size() -> int:
#     """Eraser is proportionally larger than the brush, but bounded."""
#     return int(max(20, min(80, brush_slider.value * 3)))


# def cd_ok(key: str, gap: Optional[float] = None) -> bool:
#     """Cooldown gate for repeated actions (prevents finger-hover spam)."""
#     g = gap if gap is not None else COOLDOWN_S
#     now = time.time()
#     if now - cooldowns.get(key, 0.0) >= g:
#         cooldowns[key] = now
#         return True
#     return False


# def current_fps() -> float:
#     return float(np.mean(fps_buf)) if fps_buf else 0.0


# # ─────────────────────────────────────────────────────────────────────────────
# #  UNDO / REDO / CLEAR / IMAGE
# # ─────────────────────────────────────────────────────────────────────────────

# def push_undo() -> None:
#     undo_stack.append(canvas.copy())
#     redo_stack.clear()


# def do_undo() -> None:
#     global canvas
#     if undo_stack:
#         redo_stack.append(canvas.copy())
#         canvas = undo_stack.pop()


# def do_redo() -> None:
#     global canvas
#     if redo_stack:
#         undo_stack.append(canvas.copy())
#         canvas = redo_stack.pop()


# # def do_clear() -> None:
# #     global canvas
# #     push_undo()
# #     canvas[:] = 0


# # def insert_image() -> None:
# #     """Import an image from disk into the canvas center."""
# #     for name in ("insert.png", "image.png", "photo.png"):
# #         if not os.path.exists(name):
# #             continue
# #         pic = cv2.imread(name)
# #         if pic is None:
# #             continue
# #         push_undo()
# #         ph, pw = pic.shape[:2]
# #         scale = min(360 / pw, 280 / ph, 1.0)
# #         pic = cv2.resize(pic, (int(pw * scale), int(ph * scale)))
# #         ph, pw = pic.shape[:2]
# #         x0, y0 = (FRAME_W - pw) // 2, (FRAME_H - ph) // 2
# #         canvas[y0:y0 + ph, x0:x0 + pw] = pic
# #         print(f"[IMAGE] Imported '{name}'.")
# #         return
# #     print("[IMAGE] No image found. Place 'insert.png' in the working directory.")

# def do_clear() -> None:
#     global canvas
#     push_undo()
#     canvas[:] = 0
#     reset_viewport()


# def insert_image() -> None:
#     for name in ("insert.png", "image.png", "photo.png"):
#         if not os.path.exists(name):
#             continue
#         pic = cv2.imread(name)
#         if pic is None:
#             continue
#         push_undo()
#         ph, pw = pic.shape[:2]
#         scale = min(360 / pw, 280 / ph, 1.0)
#         pic = cv2.resize(pic, (int(pw * scale), int(ph * scale)))
#         ph, pw = pic.shape[:2]
#         # Place image at the CENTER of the current viewport
#         cx = viewport_x + FRAME_W // 2
#         cy = viewport_y + FRAME_H // 2
#         x0, y0 = cx - pw // 2, cy - ph // 2
#         canvas[y0:y0 + ph, x0:x0 + pw] = pic
#         print(f"[IMAGE] Imported '{name}'.")
#         return
#     print("[IMAGE] No image found. Place 'insert.png' in the working directory.")


# def save_canvas() -> None:
#     """Save only the visible viewport."""
#     fname = f"drawing_{int(time.time())}.png"
#     cv2.imwrite(fname, get_viewport(canvas))
#     print(f"[SAVED] {fname}")


# # def save_canvas() -> None:
# #     fname = f"drawing_{int(time.time())}.png"
# #     cv2.imwrite(fname, canvas)
# #     print(f"[SAVED] {fname}")


# # ─────────────────────────────────────────────────────────────────────────────
# #  TOOLBAR DISPATCH
# # ─────────────────────────────────────────────────────────────────────────────

# def apply_toolbar_item(it: Dict[str, Any]) -> None:
#     """Route a toolbar hit to the corresponding state change."""
#     global tool, color_idx, rainbow_i, grid_on

#     iid = it["id"]
#     itype = it["type"]

#     if itype == "tool":
#         tool = iid

#     elif itype == "color":
#         if iid == "COL_RAINBOW":
#             if color_idx == RAINBOW_INDEX:
#                 rainbow_i = (rainbow_i + 1) % len(RAINBOW_CYCLE)
#             color_idx = RAINBOW_INDEX
#         else:
#             color_idx = it["color_idx"]

#     elif itype == "toggle" and iid == "GRID":
#         grid_on = not grid_on

#     elif itype == "action":
#         if   iid == "UNDO":  do_undo()
#         elif iid == "REDO":  do_redo()
#         elif iid == "CLEAR": do_clear()
#         elif iid == "IMAGE": insert_image()


# # ─────────────────────────────────────────────────────────────────────────────
# #  MOUSE FALLBACK (for accessibility / demo without hand)
# # ─────────────────────────────────────────────────────────────────────────────

# _mouse_pt: Optional[Tuple[int, int]] = None
# _mouse_down: bool = False


# def on_mouse(event: int, x: int, y: int, flags: int, param: Any) -> None:
#     global _mouse_pt, _mouse_down
#     _mouse_pt = (x, y)

#     if event == cv2.EVENT_LBUTTONDOWN:
#         _mouse_down = True
#         # Slider drag begins here; handled in main loop
#         if not brush_slider.in_hitbox((x, y)):
#             it = hit_toolbar((x, y))
#             if it is not None:
#                 apply_toolbar_item(it)

#     elif event == cv2.EVENT_LBUTTONUP:
#         _mouse_down = False


# # ─────────────────────────────────────────────────────────────────────────────
# #  CANVAS COMPOSITING
# # ─────────────────────────────────────────────────────────────────────────────

# def merge_canvas(frame: np.ndarray, canv: np.ndarray) -> np.ndarray:
#     """Overlay the canvas on the webcam frame where pixels are non-black."""
#     mask = np.any(canv > 10, axis=2)
#     mask3 = np.stack([mask, mask, mask], axis=2)
#     return np.where(mask3, canv, frame)


# def draw_grid(frame: np.ndarray) -> None:
#     """Subtle 40-px grid overlay for alignment cues."""
#     overlay = frame.copy()
#     step, col = 40, (210, 210, 210)
#     for x in range(0, FRAME_W, step):
#         cv2.line(overlay, (x, 0), (x, FRAME_H), col, 1)
#     for y in range(0, FRAME_H, step):
#         cv2.line(overlay, (0, y), (FRAME_W, y), col, 1)
#     cv2.addWeighted(overlay, 0.14, frame, 0.86, 0, frame)


# # ─────────────────────────────────────────────────────────────────────────────
# #  HAND SKELETON (debug / demo overlay)
# # ─────────────────────────────────────────────────────────────────────────────

# HAND_CONN: List[Tuple[int, int]] = [
#     (0, 1), (1, 2), (2, 3), (3, 4),
#     (0, 5), (5, 6), (6, 7), (7, 8),
#     (0, 9), (9, 10), (10, 11), (11, 12),
#     (0, 13), (13, 14), (14, 15), (15, 16),
#     (0, 17), (17, 18), (18, 19), (19, 20),
#     (5, 9), (9, 13), (13, 17),
# ]


# def draw_skeleton(frame: np.ndarray, lm: Any, w: int, h: int) -> None:
#     for s, e in HAND_CONN:
#         cv2.line(frame, px(lm, s, w, h), px(lm, e, w, h),
#                  (180, 180, 180), 1, cv2.LINE_AA)
#     for i in range(21):
#         r = 5 if i in (4, 8, 12, 16, 20) else 3
#         cv2.circle(frame, px(lm, i, w, h), r, (225, 225, 225),
#                    -1, cv2.LINE_AA)


# # ─────────────────────────────────────────────────────────────────────────────
# #  GESTURE LEGEND (bottom-right)
# # ─────────────────────────────────────────────────────────────────────────────

# # def draw_gesture_legend(frame: np.ndarray) -> None:
# #     lines = [
# #         ("1 finger",   "draw / erase"),
# #         ("2 fingers",  "zoom"),
# #         ("Open palm",  "pan canvas"),
# #         ("Closed fist","idle"),
# #     ]
# #     pad, line_h = 12, 20
# #     bw, bh = 210, line_h * len(lines) + 40
# #     bx = FRAME_W - bw - 16
# #     by = FRAME_H - bh - 16

# #     _alpha_rect(frame, bx, by, bx + bw, by + bh, M["surface"], 0.78, 12)

# #     cv2.putText(frame, "GESTURES", (bx + pad, by + 22),
# #                 cv2.FONT_HERSHEY_SIMPLEX, 0.42,
# #                 M["accent"], 1, cv2.LINE_AA)

# #     for i, (g, act) in enumerate(lines):
# #         y = by + 42 + i * line_h
# #         cv2.putText(frame, g, (bx + pad, y),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.36,
# #                     M["on_surface"], 1, cv2.LINE_AA)
# #         cv2.putText(frame, act, (bx + pad + 88, y),
# #                     cv2.FONT_HERSHEY_SIMPLEX, 0.34,
# #                     (155, 155, 160), 1, cv2.LINE_AA)

# def draw_gesture_legend(frame: np.ndarray) -> None:
#     lines = [
#         ("1 finger",    "draw / erase"),
#         ("2 fingers",   "zoom"),
#         ("Open palm",   "pan canvas"),
#         ("Closed fist", "idle"),
#     ]
#     font, scale, thick = cv2.FONT_HERSHEY_SIMPLEX, 0.34, 1
#     pad_x, pad_y, line_h = 12, 8, 18
#     title_h = 22

#     # Compute max width from actual text
#     max_gesture_w = max(cv2.getTextSize(g, font, scale, thick)[0][0] for g, _ in lines)
#     max_action_w  = max(cv2.getTextSize(a, font, scale, thick)[0][0] for _, a in lines)
#     bw = pad_x * 2 + max_gesture_w + 14 + max_action_w
#     bh = pad_y * 2 + title_h + line_h * len(lines)

#     # Anchor bottom-right, clamped inside frame
#     bx = FRAME_W - bw - 14
#     by = FRAME_H - bh - 14
#     bx = max(4, min(bx, FRAME_W - bw - 4))
#     by = max(4, min(by, FRAME_H - bh - 4))

#     _alpha_rect(frame, bx, by, bx + bw, by + bh, M["surface"], 0.78, 12)

#     cv2.putText(frame, "GESTURES", (bx + pad_x, by + pad_y + 14),
#                 cv2.FONT_HERSHEY_SIMPLEX, 0.40, M["accent"], 1, cv2.LINE_AA)

#     for i, (g, act) in enumerate(lines):
#         y = by + pad_y + title_h + (i + 1) * line_h - 4
#         cv2.putText(frame, g, (bx + pad_x, y),
#                     font, scale, M["on_surface"], thick, cv2.LINE_AA)
#         cv2.putText(frame, act, (bx + pad_x + max_gesture_w + 14, y),
#                     font, scale, (155, 155, 160), thick, cv2.LINE_AA)

# # ─────────────────────────────────────────────────────────────────────────────
# #  DRAWING HANDLERS (per-tool logic)
# # ─────────────────────────────────────────────────────────────────────────────

# # def handle_draw(track: Dict[str, Any], pt: Tuple[int, int],
# #                 color: Tuple[int, int, int], size: int) -> None:
# #     if not track["stroke_open"]:
# #         push_undo()
# #         track["stroke_open"] = True
# #         track["prev_draw"] = pt
# #     elif track["prev_draw"] is not None:
# #         cv2.line(canvas, track["prev_draw"], pt, color, size, cv2.LINE_AA)
# #         track["prev_draw"] = pt


# # def handle_erase(track: Dict[str, Any], pt: Tuple[int, int],
# #                  size: int) -> None:
# #     if not track["stroke_open"]:
# #         push_undo()
# #         track["stroke_open"] = True
# #         track["prev_draw"] = pt
# #     elif track["prev_draw"] is not None:
# #         cv2.line(canvas, track["prev_draw"], pt, (0, 0, 0),
# #                  size, cv2.LINE_8)
# #         track["prev_draw"] = pt

# def handle_draw(track: Dict[str, Any], pt: Tuple[int, int],
#                 color: Tuple[int, int, int], size: int) -> None:
#     vpt = screen_to_virtual(pt)
#     if not track["stroke_open"]:
#         push_undo()
#         track["stroke_open"] = True
#         track["prev_draw"] = vpt
#     elif track["prev_draw"] is not None:
#         cv2.line(canvas, track["prev_draw"], vpt, color, size, cv2.LINE_AA)
#         track["prev_draw"] = vpt


# def handle_erase(track: Dict[str, Any], pt: Tuple[int, int],
#                  size: int) -> None:
#     vpt = screen_to_virtual(pt)
#     if not track["stroke_open"]:
#         push_undo()
#         track["stroke_open"] = True
#         track["prev_draw"] = vpt
#     elif track["prev_draw"] is not None:
#         cv2.line(canvas, track["prev_draw"], vpt, (0, 0, 0),
#                  size, cv2.LINE_8)
#         track["prev_draw"] = vpt
        
# def close_stroke(track: Dict[str, Any]) -> None:
#     track["stroke_open"] = False
#     track["prev_draw"] = None


# # ─────────────────────────────────────────────────────────────────────────────
# #  CAMERA & WINDOW INITIALIZATION
# # ─────────────────────────────────────────────────────────────────────────────

# cap = cv2.VideoCapture(0)
# cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_W)
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
# cap.set(cv2.CAP_PROP_FPS, 30)

# WINDOW_NAME = "Air Whiteboard"
# cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_AUTOSIZE)
# cv2.setMouseCallback(WINDOW_NAME, on_mouse)


# # ─────────────────────────────────────────────────────────────────────────────
# #  MAIN EXECUTION LOOP
# # ─────────────────────────────────────────────────────────────────────────────

# with HandLandmarker.create_from_options(options) as landmarker:
#     print("[SYSTEM] Camera session active. Press 'q' to quit.")

#     while True:
#         ok, frame = cap.read()
#         if not ok:
#             break

#         frame = cv2.flip(frame, 1)
#         h, w, _ = frame.shape

#         # ── FPS accounting ───────────────────────────────────────────────
#         now = time.time()
#         fps_buf.append(1.0 / max(now - prev_time, 1e-5))
#         prev_time = now

#         # ── Hand detection (async) ───────────────────────────────────────
#         rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#         mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
#         landmarker.detect_async(mp_img, int(now * 1000))

#         with result_lock:
#             cur = latest_result

#         # ── Frame-scoped state ───────────────────────────────────────────
#         color = current_color()
#         brush = current_brush()
#         mode = "IDLE"
#         pointer_pt: Optional[Tuple[int, int]] = None
#         active_features = []

#         # ═════════════════════════════════════════════════════════════════
#         #  GESTURE PROCESSING
#         # ═════════════════════════════════════════════════════════════════
#         if cur and cur.hand_landmarks:
#             features = [gesture_features(lm, w, h) for lm in cur.hand_landmarks]
#             active_features = features[:MAX_HANDS]
#             assignment = match_hand_tracks(active_features, hand_tracks)

#             # Skeleton overlay
#             for fi, ti in assignment.items():
#                 hand_tracks[ti]["last_wrist"] = active_features[fi]["wrist"]
#                 draw_skeleton(frame, active_features[fi]["lm"], w, h)

#             # ── Pointer & Toolbar handling (highest priority) ────────────
#             slider_consumed = False
#             toolbar_handled = False

#             for f in active_features:
#                 if not is_draw_finger(f):
#                     continue
#                 pt = f["idx"]
#                 pointer_pt = pt

#                 # 1) Slider drag has priority when finger is on/near it
#                 if brush_slider.handle(pt, active=True):
#                     slider_consumed = True
#                     # While dragging slider, cancel any open strokes
#                     for tr in hand_tracks:
#                         close_stroke(tr)
#                     break

#                 # 2) Toolbar tap (with per-item cooldown)
#                 if point_in_toolbar(pt):
#                     it = hit_toolbar(pt)
#                     if it is not None and cd_ok(it["id"]):
#                         apply_toolbar_item(it)
#                     toolbar_handled = True
#                     for tr in hand_tracks:
#                         close_stroke(tr)
#                     break

#             # Release slider if no active finger
#             if not slider_consumed:
#                 brush_slider.handle(None, active=False)

#             # ── Canvas-area gestures (only if UI didn't consume) ─────────
#             if not slider_consumed and not toolbar_handled:
#                 hands_in_canvas = [f for f in active_features
#                                    if not point_in_toolbar(f["idx"])]
#                 zoom_hands = [f for f in hands_in_canvas if is_two_finger(f)]
#                 open_hands = [f for f in hands_in_canvas if is_open_palm(f)]

#                 # ─── ZOOM (two-finger pinch) ─────────────────────────────
#                 # if zoom_hands:
#                 #     mode = "ZOOM"
#                 #     anchors = [((f["idx"][0] + f["mid"][0]) // 2,
#                 #                 (f["idx"][1] + f["mid"][1]) // 2)
#                 #                for f in zoom_hands]
#                 #     dists = [dist(f["idx"], f["mid"]) for f in zoom_hands]
#                 #     anchor = (int(np.mean([p[0] for p in anchors])),
#                 #               int(np.mean([p[1] for p in anchors])))
#                 #     distance_now = float(np.mean(dists))

#                 #     if (zoom_state["distance"] is not None
#                 #             and zoom_state["distance"] > 10):
#                 #         rel = distance_now / zoom_state["distance"]
#                 #         scale_step = 1.0 + (rel - 1.0) * 0.72
#                 #         if abs(rel - 1.0) > 0.012:
#                 #             canvas = zoom_canvas(canvas, anchor, scale_step)
#                 #             zoom_state["scale"] = float(np.clip(
#                 #                 zoom_state["scale"] * scale_step,
#                 #                 ZOOM_MIN, ZOOM_MAX))
#                 #     zoom_state["distance"] = distance_now
#                 #     zoom_state["anchor"] = anchor

#                 #     # Visual: line between the two fingertips
#                 #     for f in zoom_hands:
#                 #         cv2.line(frame, f["idx"], f["mid"],
#                 #                  M["accent"], 2, cv2.LINE_AA)
#                 #     for tr in hand_tracks:
#                 #         close_stroke(tr)
#                 if zoom_hands:
#                     mode = "ZOOM"
#                     anchors = [((f["idx"][0] + f["mid"][0]) // 2,
#                                 (f["idx"][1] + f["mid"][1]) // 2)
#                                 for f in zoom_hands]
#                     dists = [dist(f["idx"], f["mid"]) for f in zoom_hands]
#                     screen_anchor = (int(np.mean([p[0] for p in anchors])),
#                      int(np.mean([p[1] for p in anchors])))
#                     virtual_anchor = screen_to_virtual(screen_anchor)
#                     distance_now = float(np.mean(dists))
#                     if (zoom_state["distance"] is not None
#                         and zoom_state["distance"] > 10):
#                         rel = distance_now / zoom_state["distance"]
#                         scale_step = 1.0 + (rel - 1.0) * 0.72
#                         if abs(rel - 1.0) > 0.012:
#                          canvas = zoom_canvas(canvas, virtual_anchor, scale_step)
#                          zoom_state["scale"] = float(np.clip(
#                              zoom_state["scale"] * scale_step,
#                 ZOOM_MIN, ZOOM_MAX))
#                     zoom_state["distance"] = distance_now
#                     zoom_state["anchor"] = virtual_anchor

#                     for f in zoom_hands:
#                         cv2.line(frame, f["idx"], f["mid"],
#                             M["accent"], 2, cv2.LINE_AA)
#                     for tr in hand_tracks:
#                         close_stroke(tr)
#                 # ─── PAN (open palm) ─────────────────────────────────────
#                 # elif open_hands:
#                 #     mode = "PAN"
#                 #     centers = [f["palm"] for f in open_hands]
#                 #     anchor = (int(np.mean([p[0] for p in centers])),
#                 #               int(np.mean([p[1] for p in centers])))
#                 #     zoom_state["distance"] = None
#                 #     if prev_pan_pt is None:
#                 #         prev_pan_pt = anchor
#                 #     else:
#                 #         dx = anchor[0] - prev_pan_pt[0]
#                 #         dy = anchor[1] - prev_pan_pt[1]
#                 #         if abs(dx) > 1 or abs(dy) > 1:
#                 #             canvas = pan_canvas(canvas, dx, dy)
#                 #         prev_pan_pt = anchor
#                 #     pointer_pt = anchor
#                 #     for tr in hand_tracks:
#                 #         close_stroke(tr)
#                 elif open_hands:
#                     mode = "PAN"
#                     centers = [f["palm"] for f in open_hands]
#                     anchor = (int(np.mean([p[0] for p in centers])),
#                               int(np.mean([p[1] for p in centers])))
#                     zoom_state["distance"] = None
#                     if prev_pan_pt is None:
#                         prev_pan_pt = anchor
#                     else:
#                         dx = anchor[0] - prev_pan_pt[0]
#                         dy = anchor[1] - prev_pan_pt[1]
#                         if abs(dx) > 1 or abs(dy) > 1:
#                             pan_viewport(dx, dy)
#                         prev_pan_pt = anchor
#                     pointer_pt = anchor
#                     for tr in hand_tracks:
#                         close_stroke(tr)


#                 # ─── DRAW / ERASE / IDLE (single fingertip) ──────────────
#                 else:
#                     prev_pan_pt = None
#                     zoom_state["distance"] = None

#                     for fi, ti in assignment.items():
#                         f = active_features[fi]
#                         track = hand_tracks[ti]

#                         if point_in_toolbar(f["idx"]):
#                             continue

#                         if is_closed_hand(f):
#                             close_stroke(track)
#                             continue

#                         if is_draw_finger(f):
#                             pt = f["idx"]
#                             pointer_pt = pt

#                             if tool == "DRAW":
#                                 mode = "DRAW"
#                                 handle_draw(track, pt, color, brush)
#                             elif tool == "ERASE":
#                                 mode = "ERASE"
#                                 handle_erase(track, pt, eraser_size())
#                             # PAN via single finger is not used;
#                             # open-palm gesture triggers pan
#                         else:
#                             close_stroke(track)

#                     # Reset any tracks that lost their hand this frame
#                     active_ids = set(assignment.values())
#                     for ti, track in enumerate(hand_tracks):
#                         if ti not in active_ids:
#                             reset_track(track)

#         else:
#             # No hands visible → reset motion state
#             prev_pan_pt = None
#             zoom_state["distance"] = None
#             brush_slider.handle(None, active=False)
#             for track in hand_tracks:
#                 reset_track(track)

#         # ═════════════════════════════════════════════════════════════════
#         #  MOUSE FALLBACK (drag on slider even without hand)
#         # ═════════════════════════════════════════════════════════════════
#         if _mouse_pt is not None and _mouse_down:
#             if brush_slider.handle(_mouse_pt, active=True):
#                 pass
#         else:
#             if not (cur and cur.hand_landmarks):
#                 brush_slider.handle(None, active=False)

#         # Use mouse position as pointer for hover-tooltips if no hand
#         hover_pt = pointer_pt if pointer_pt is not None else _mouse_pt

#         # ═════════════════════════════════════════════════════════════════
#         #  COMPOSITE FINAL FRAME
#         # ═════════════════════════════════════════════════════════════════
#         # frame = merge_canvas(frame, canvas)
#         frame = merge_canvas(frame, get_viewport(canvas))

#         if grid_on:
#             draw_grid(frame)

#         # Live cursor preview in the canvas area
#         cursor_size = eraser_size() if tool == "ERASE" else brush
#         draw_cursor_overlay(frame, pointer_pt, tool, color, cursor_size)

#         # UI layers
#         draw_toolbar(frame, tool, color_idx, grid_on, hover_pt)
#         draw_status_hud(frame, tool, current_color_name(), brush,
#                         grid_on, fps=current_fps(),
#                         hands=len(active_features))
#         draw_gesture_legend(frame)

#         # ═════════════════════════════════════════════════════════════════
#         #  DISPLAY & KEYBOARD SHORTCUTS
#         # ═════════════════════════════════════════════════════════════════
#         cv2.imshow(WINDOW_NAME, frame)
#         key = cv2.waitKey(1) & 0xFF

#         if   key == ord("q"): break
#         elif key == ord("z"): do_undo()
#         elif key == ord("y"): do_redo()
#         elif key == ord("c"): do_clear()
#         elif key == ord("s"): save_canvas()
#         elif key == ord("g"): grid_on = not grid_on
#         elif key == ord("1"): tool = "DRAW"
#         elif key == ord("2"): tool = "ERASE"
#         elif key == ord("3"): tool = "PAN"
#         elif key == ord("["): brush_slider.value = max(BRUSH_MIN,
#                                                         brush_slider.value - 2)
#         elif key == ord("]"): brush_slider.value = min(BRUSH_MAX,
#                                                         brush_slider.value + 2)
#         elif key in (ord("+"), ord("=")):
#             canvas = zoom_canvas(canvas, (FRAME_W // 2, FRAME_H // 2), 1.10)
#             zoom_state["scale"] = min(ZOOM_MAX, zoom_state["scale"] * 1.10)
#         elif key in (ord("-"), ord("_")):
#             canvas = zoom_canvas(canvas, (FRAME_W // 2, FRAME_H // 2), 0.90)
#             zoom_state["scale"] = max(ZOOM_MIN, zoom_state["scale"] * 0.90)
#         elif key == ord("0"):
#             zoom_state["scale"] = 1.0
#             print("[VIEW] Zoom reset.")


# cap.release()
# cv2.destroyAllWindows()
# print("[SYSTEM] Shutdown complete.")

# ==============================================================================
# CELL 5 — AIR WHITEBOARD
# STABLE VIRTUAL CANVAS + SMOOTH DRAWING + SAFE ZOOM/PAN
# ==============================================================================

import os
import time
import cv2
import numpy as np
from collections import deque
from typing import Tuple, Optional, Dict, Any


# ==============================================================================
# 1. SESSION STATE
# ==============================================================================

# --------------------------------------------------------------------------
# Virtual canvas
# --------------------------------------------------------------------------

CANVAS_BG = (255, 255, 255)  # white default - change to any BGR color

VCANVAS_SCALE = 3

VCANVAS_W = int(FRAME_W * VCANVAS_SCALE)
VCANVAS_H = int(FRAME_H * VCANVAS_SCALE)

canvas = np.full(
    (VCANVAS_H, VCANVAS_W, 3),
    CANVAS_BG,
    dtype=np.uint8
)

# Visible viewport position inside virtual canvas
viewport_x = int((VCANVAS_W - FRAME_W) // 2)
viewport_y = int((VCANVAS_H - FRAME_H) // 2)


# --------------------------------------------------------------------------
# View zoom
#
# IMPORTANT:
# Zoom changes the VIEW, not the actual canvas pixels.
# This prevents repeated cv2.warpAffine() operations from destroying/
# shifting drawing content.
# --------------------------------------------------------------------------

VIEW_ZOOM_MIN = 0.55
VIEW_ZOOM_MAX = 3.0

view_zoom = 1.0

zoom_state = {
    "distance": None,
    "anchor": None,
}


# --------------------------------------------------------------------------
# Undo / Redo
# --------------------------------------------------------------------------

undo_stack = deque(maxlen=25)
redo_stack = deque(maxlen=25)


# --------------------------------------------------------------------------
# Tool state
# --------------------------------------------------------------------------

tool = "DRAW"

color_idx = 0
rainbow_i = 0

grid_on = False

# --------------------------------------------------------------------------
# Dark / Light color toggle
# --------------------------------------------------------------------------

DARK_PALETTE = [
    ("Black",  (20,  20,  20)),
    ("Red",    (55,  55,  225)),
    ("Blue",   (225, 115, 35)),
    ("Green",  (65,  185, 65)),
    ("Yellow", (35,  205, 235)),
    ("White",  (240, 240, 240)),
]

LIGHT_PALETTE = [
    ("Gray",   (180, 180, 180)),
    ("Pink",   (140, 140, 230)),
    ("Cyan",   (230, 220, 120)),
    ("Lime",   (120, 220, 120)),
    ("Cream",  (180, 240, 240)),
    ("White",  (240, 240, 240)),
]

is_light_mode = False


# --------------------------------------------------------------------------
# Timing
# --------------------------------------------------------------------------

fps_buf = deque(maxlen=30)
prev_time = time.perf_counter()


# --------------------------------------------------------------------------
# Toolbar cooldown
# --------------------------------------------------------------------------

cooldowns: Dict[str, float] = {}
COOLDOWN_S = 0.40


# --------------------------------------------------------------------------
# Mouse fallback
# --------------------------------------------------------------------------

_mouse_pt: Optional[Tuple[int, int]] = None
_mouse_down = False


# --------------------------------------------------------------------------
# Performance
#
# Keep skeleton OFF for the smoothest drawing.
# Change to True if you want the hand landmarks visible during demo.
# --------------------------------------------------------------------------

SHOW_HAND_SKELETON = False

PIP_W = 300
PIP_H = 300


# ==============================================================================
# 2. VIEWPORT / COORDINATE SYSTEM
# ==============================================================================

def clamp_viewport() -> None:
    """
    Guarantees that viewport coordinates always produce a valid
    FRAME_H x FRAME_W viewport.
    """
    global viewport_x, viewport_y

    max_x = max(0, VCANVAS_W - FRAME_W)
    max_y = max(0, VCANVAS_H - FRAME_H)

    viewport_x = int(np.clip(viewport_x, 0, max_x))
    viewport_y = int(np.clip(viewport_y, 0, max_y))


def reset_view() -> None:
    """
    Reset viewport and zoom.
    """
    global viewport_x, viewport_y, view_zoom

    viewport_x = int((VCANVAS_W - FRAME_W) // 2)
    viewport_y = int((VCANVAS_H - FRAME_H) // 2)

    view_zoom = 1.0

    zoom_state["distance"] = None
    zoom_state["anchor"] = None


def screen_to_virtual(
    pt: Tuple[int, int]
) -> Tuple[int, int]:
    """
    Convert a screen coordinate into the current virtual-canvas
    coordinate system while respecting view zoom.
    """

    sx = float(pt[0])
    sy = float(pt[1])

    # Screen center is used as zoom reference when no special anchor exists.
    screen_cx = FRAME_W * 0.5
    screen_cy = FRAME_H * 0.5

    vx = viewport_x + (sx - screen_cx) / view_zoom + screen_cx
    vy = viewport_y + (sy - screen_cy) / view_zoom + screen_cy

    vx = int(np.clip(vx, 0, VCANVAS_W - 1))
    vy = int(np.clip(vy, 0, VCANVAS_H - 1))

    return vx, vy


def get_viewport(
    vcanvas: np.ndarray
) -> np.ndarray:
    """
    Safely extract exactly FRAME_H x FRAME_W from the virtual canvas.

    This function is intentionally defensive so an invalid viewport
    can NEVER produce a zero-sized array.
    """

    global viewport_x, viewport_y

    # Ensure the canvas has the expected dimensions.
    if vcanvas is None or vcanvas.ndim != 3:
        return np.zeros(
            (FRAME_H, FRAME_W, 3),
            dtype=np.uint8
        )

    # Make sure viewport is legal.
    clamp_viewport()

    x1 = int(viewport_x)
    y1 = int(viewport_y)

    x2 = x1 + FRAME_W
    y2 = y1 + FRAME_H

    # Final safety clamp.
    if x1 < 0:
        x1 = 0
        x2 = FRAME_W

    if y1 < 0:
        y1 = 0
        y2 = FRAME_H

    if x2 > vcanvas.shape[1]:
        x2 = vcanvas.shape[1]
        x1 = max(0, x2 - FRAME_W)

    if y2 > vcanvas.shape[0]:
        y2 = vcanvas.shape[0]
        y1 = max(0, y2 - FRAME_H)

    crop = vcanvas[y1:y2, x1:x2]

    # Absolute final guarantee.
    if crop.shape[0] != FRAME_H or crop.shape[1] != FRAME_W:
        safe = np.zeros(
            (FRAME_H, FRAME_W, 3),
            dtype=np.uint8
        )

        h = min(FRAME_H, crop.shape[0])
        w = min(FRAME_W, crop.shape[1])

        if h > 0 and w > 0:
            safe[:h, :w] = crop[:h, :w]

        return safe

    return crop


# ==============================================================================
# 3. ZOOM VIEW
# ==============================================================================

def zoom_view_around(
    screen_anchor: Tuple[int, int],
    new_zoom: float
) -> None:
    """
    Change zoom without modifying the underlying virtual canvas.

    The point under the user's fingers remains approximately stationary.
    """

    global view_zoom, viewport_x, viewport_y

    old_zoom = float(view_zoom)

    new_zoom = float(
        np.clip(
            new_zoom,
            VIEW_ZOOM_MIN,
            VIEW_ZOOM_MAX
        )
    )

    if abs(new_zoom - old_zoom) < 1e-5:
        return

    sx, sy = float(screen_anchor[0]), float(screen_anchor[1])

    # Virtual point currently underneath the screen anchor.
    old_vx = viewport_x + sx / old_zoom
    old_vy = viewport_y + sy / old_zoom

    # Keep the same virtual point underneath the same screen position.
    new_vx = old_vx
    new_vy = old_vy

    viewport_x = int(round(new_vx - sx / new_zoom))
    viewport_y = int(round(new_vy - sy / new_zoom))

    view_zoom = new_zoom

    # At high zoom the effective visible region is smaller.
    # Keep viewport within the virtual canvas.
    max_x = max(
        0,
        VCANVAS_W - int(round(FRAME_W / view_zoom))
    )

    max_y = max(
        0,
        VCANVAS_H - int(round(FRAME_H / view_zoom))
    )

    viewport_x = int(
        np.clip(viewport_x, 0, max_x)
    )

    viewport_y = int(
        np.clip(viewport_y, 0, max_y)
    )


def render_view(
    vcanvas: np.ndarray
) -> np.ndarray:
    """
    Render the virtual canvas according to the current zoom.

    At 1x this is a direct viewport.
    At other zoom levels, a smaller virtual region is resized
    to the screen dimensions.
    """

    clamp_viewport()

    if abs(view_zoom - 1.0) < 0.001:
        return get_viewport(vcanvas).copy()

    visible_w = max(
        2,
        int(round(FRAME_W / view_zoom))
    )

    visible_h = max(
        2,
        int(round(FRAME_H / view_zoom))
    )

    visible_w = min(
        visible_w,
        VCANVAS_W
    )

    visible_h = min(
        visible_h,
        VCANVAS_H
    )

    max_x = max(
        0,
        VCANVAS_W - visible_w
    )

    max_y = max(
        0,
        VCANVAS_H - visible_h
    )

    x1 = int(np.clip(viewport_x, 0, max_x))
    y1 = int(np.clip(viewport_y, 0, max_y))

    x2 = x1 + visible_w
    y2 = y1 + visible_h

    crop = vcanvas[y1:y2, x1:x2]

    if crop.size == 0:
        return np.zeros(
            (FRAME_H, FRAME_W, 3),
            dtype=np.uint8
        )

    return cv2.resize(
        crop,
        (FRAME_W, FRAME_H),
        interpolation=cv2.INTER_LINEAR
    )


# ==============================================================================
# 4. PAN
# ==============================================================================

prev_pan_pt: Optional[Tuple[int, int]] = None


def pan_viewport(
    dx: int,
    dy: int
) -> None:
    """
    Move through the virtual canvas without moving or destroying
    any drawing pixels.
    """

    global viewport_x, viewport_y

    # At higher zoom, movement should be proportional to view scale.
    move_x = int(round(dx / max(view_zoom, 0.01)))
    move_y = int(round(dy / max(view_zoom, 0.01)))

    viewport_x -= move_x
    viewport_y -= move_y

    # Effective visible region changes with zoom.
    visible_w = max(
        2,
        int(round(FRAME_W / view_zoom))
    )

    visible_h = max(
        2,
        int(round(FRAME_H / view_zoom))
    )

    max_x = max(
        0,
        VCANVAS_W - visible_w
    )

    max_y = max(
        0,
        VCANVAS_H - visible_h
    )

    viewport_x = int(
        np.clip(viewport_x, 0, max_x)
    )

    viewport_y = int(
        np.clip(viewport_y, 0, max_y
        )
    )


# ==============================================================================
# 5. COLOR / BRUSH
# ==============================================================================

def current_color() -> Tuple[int, int, int]:

    if color_idx == RAINBOW_INDEX:
        return RAINBOW_CYCLE[rainbow_i]

    palette = LIGHT_PALETTE if is_light_mode else DARK_PALETTE
    return palette[color_idx][1]


def current_color_name() -> str:

    if color_idx == RAINBOW_INDEX:
        return "Rainbow"

    palette = LIGHT_PALETTE if is_light_mode else DARK_PALETTE
    return palette[color_idx][0]


def current_brush() -> int:
    return int(brush_slider.value)


def eraser_size() -> int:
    return int(
        max(
            20,
            min(
                80,
                current_brush() * 3
            )
        )
    )


# ==============================================================================
# 6. UNDO / REDO
# ==============================================================================

def push_undo() -> None:
    undo_stack.append(canvas.copy())
    redo_stack.clear()


def do_undo() -> None:

    global canvas

    if undo_stack:
        redo_stack.append(canvas.copy())
        canvas = undo_stack.pop()


def do_redo() -> None:

    global canvas

    if redo_stack:
        undo_stack.append(canvas.copy())
        canvas = redo_stack.pop()


def do_clear() -> None:

    global canvas

    push_undo()

    canvas[:] = CANVAS_BG

    reset_view()

    for tr in hand_tracks:
        tr["stroke_open"] = False
        tr["prev_draw"] = None

        # Reset smoothing state.
        tr["smooth_draw"] = None
        tr["smooth_pointer"] = None


# ==============================================================================
# 7. SAVE / IMAGE
# ==============================================================================

def save_canvas() -> None:

    visible = render_view(canvas)

    fname = f"drawing_{int(time.time())}.png"

    cv2.imwrite(fname, visible)

    print(f"[SAVED] {fname}")


def insert_image() -> None:

    for name in (
        "insert.png",
        "image.png",
        "photo.png"
    ):

        if not os.path.exists(name):
            continue

        pic = cv2.imread(name)

        if pic is None:
            continue

        push_undo()

        ph, pw = pic.shape[:2]

        scale = min(
            360 / max(pw, 1),
            280 / max(ph, 1),
            1.0
        )

        new_w = max(
            1,
            int(pw * scale)
        )

        new_h = max(
            1,
            int(ph * scale)
        )

        pic = cv2.resize(
            pic,
            (new_w, new_h),
            interpolation=cv2.INTER_AREA
        )

        ph, pw = pic.shape[:2]

        # Center image in current visible virtual region.
        visible_w = max(
            2,
            int(round(FRAME_W / view_zoom))
        )

        visible_h = max(
            2,
            int(round(FRAME_H / view_zoom))
        )

        cx = viewport_x + visible_w // 2
        cy = viewport_y + visible_h // 2

        x0 = int(
            np.clip(
                cx - pw // 2,
                0,
                VCANVAS_W - pw
            )
        )

        y0 = int(
            np.clip(
                cy - ph // 2,
                0,
                VCANVAS_H - ph
            )
        )

        canvas[
            y0:y0 + ph,
            x0:x0 + pw
        ] = pic

        print(
            f"[IMAGE] Imported '{name}'."
        )

        return

    print(
        "[IMAGE] No image found. "
        "Place 'insert.png' in the working directory."
    )


# ==============================================================================
# 8. TOOLBAR
# ==============================================================================

def cd_ok(
    key: str,
    gap: Optional[float] = None
) -> bool:

    g = (
        gap
        if gap is not None
        else COOLDOWN_S
    )

    now = time.perf_counter()

    if (
        now - cooldowns.get(key, 0.0)
        >= g
    ):

        cooldowns[key] = now

        return True

    return False


def apply_toolbar_item(
    it: Dict[str, Any]
) -> None:

    global tool
    global color_idx
    global rainbow_i
    global grid_on

    iid = it["id"]
    itype = it["type"]

    if itype == "tool":

        tool = iid

        # Any tool change ends current strokes.
        for tr in hand_tracks:
            tr["stroke_open"] = False
            tr["prev_draw"] = None

    elif itype == "color":

        if iid == "COL_RAINBOW":

            if color_idx == RAINBOW_INDEX:
                rainbow_i = (
                    rainbow_i + 1
                ) % len(RAINBOW_CYCLE)

            color_idx = RAINBOW_INDEX

        else:
            color_idx = it["color_idx"]

    elif itype == "toggle":

        if iid == "GRID":
            grid_on = not grid_on

    elif itype == "action":

        if iid == "UNDO":
            do_undo()

        elif iid == "REDO":
            do_redo()

        elif iid == "CLEAR":
            do_clear()

        elif iid == "IMAGE":
            insert_image()




# ==============================================================================
# PENCIL CURSOR ICON
# ==============================================================================

def draw_pencil_cursor(frame, pt, color, size):
    """Draw a pencil icon at the given point, rotated diagonally."""
    if pt is None:
        return
    x, y = int(pt[0]), int(pt[1])
    s = max(6, min(20, size))
    # Pencil body
    body_pts = np.array([
        [x + s, y - s],
        [x + s + s//2, y - s - s//2],
        [x - s//2, y + s//2]
    ], np.int32)
    cv2.fillConvexPoly(frame, body_pts, color)
    cv2.polylines(frame, [body_pts], True, (40, 40, 40), 1, cv2.LINE_AA)
    # Pencil tip
    tip_pts = np.array([
        [x - s//2, y + s//2],
        [x - s//2 - s//3, y + s//2 - s//3],
        [x - s//2 + s//3, y + s//2 + s//3]
    ], np.int32)
    cv2.fillConvexPoly(frame, tip_pts, (250, 200, 100))
    cv2.polylines(frame, [tip_pts], True, (40, 40, 40), 1, cv2.LINE_AA)
    # Eraser end
    cv2.circle(frame, (x + s, y - s), s//3, (220, 120, 120), -1, cv2.LINE_AA)
    cv2.circle(frame, (x + s, y - s), s//3, (40, 40, 40), 1, cv2.LINE_AA)


# ==============================================================================
# 9. MOUSE FALLBACK
# ==============================================================================

def on_mouse(
    event: int,
    x: int,
    y: int,
    flags: int,
    param: Any
) -> None:

    global _mouse_pt
    global _mouse_down

    _mouse_pt = (
        int(x),
        int(y)
    )

    if event == cv2.EVENT_LBUTTONDOWN:

        _mouse_down = True

        if not brush_slider.in_hitbox(
            (x, y)
        ):

            item = hit_toolbar(
                (x, y)
            )

            if item is not None:
                apply_toolbar_item(item)

    elif event == cv2.EVENT_LBUTTONUP:

        _mouse_down = False


# ==============================================================================
# 10. SAFE CANVAS COMPOSITING
# ==============================================================================

def merge_canvas(
    frame: np.ndarray,
    canv: np.ndarray
) -> np.ndarray:
    """
    Safely overlay drawing on webcam frame.

    Handles shape mismatch defensively.
    """

    if frame is None:
        return np.zeros(
            (FRAME_H, FRAME_W, 3),
            dtype=np.uint8
        )

    if canv is None:
        return frame

    # Guarantee correct canvas size.
    if (
        canv.shape[0] != frame.shape[0]
        or canv.shape[1] != frame.shape[1]
    ):

        canv = cv2.resize(
            canv,
            (
                frame.shape[1],
                frame.shape[0]
            ),
            interpolation=cv2.INTER_LINEAR
        )

    mask = np.any(
        canv > 10,
        axis=2
    )

    if not np.any(mask):
        return frame

    # Only copy actual drawing pixels.
    output = frame.copy()

    output[mask] = canv[mask]

    return output


def draw_grid(frame: np.ndarray) -> None:
    """Subtle 40-px grid overlay for alignment cues."""
    h, w = frame.shape[:2]
    overlay = frame.copy()
    step, col = 40, (190, 190, 190)
    for x in range(0, w, step):
        cv2.line(overlay, (x, 0), (x, h), col, 1)
    for y in range(0, h, step):
        cv2.line(overlay, (0, y), (w, y), col, 1)
    cv2.addWeighted(overlay, 0.25, frame, 0.75, 0.0, dst=frame)


# ==============================================================================
# 11. SMOOTH POINTER
# ==============================================================================

DRAW_SMOOTHING = 0.72
POINTER_SMOOTHING = 0.65

MAX_DRAW_STEP = 45


def smooth_point(
    previous: Optional[Tuple[int, int]],
    current: Tuple[int, int],
    alpha: float
) -> Tuple[int, int]:

    if previous is None:
        return (
            int(current[0]),
            int(current[1])
        )

    x = (
        previous[0] * alpha
        + current[0] * (1.0 - alpha)
    )

    y = (
        previous[1] * alpha
        + current[1] * (1.0 - alpha)
    )

    return (
        int(round(x)),
        int(round(y))
    )


def get_smoothed_draw_point(
    track: Dict[str, Any],
    pt: Tuple[int, int]
) -> Tuple[int, int]:

    previous = track.get(
        "smooth_draw"
    )

    smoothed = smooth_point(
        previous,
        pt,
        DRAW_SMOOTHING
    )

    track["smooth_draw"] = smoothed

    return smoothed


def reset_smoothing(
    track: Dict[str, Any]
) -> None:

    track["smooth_draw"] = None
    track["smooth_pointer"] = None


# ==============================================================================
# 12. STROKE MANAGEMENT
# ==============================================================================

def close_stroke(
    track: Dict[str, Any]
) -> None:

    track["stroke_open"] = False
    track["prev_draw"] = None

    reset_smoothing(track)


def handle_draw(
    track: Dict[str, Any],
    pt: Tuple[int, int],
    color: Tuple[int, int, int],
    size: int
) -> None:

    # Smooth the fingertip BEFORE converting to virtual coordinates.
    smooth_screen_pt = get_smoothed_draw_point(
        track,
        pt
    )

    vpt = screen_to_virtual(
        smooth_screen_pt
    )

    # Adjust brush thickness according to zoom.
    virtual_size = max(
        1,
        int(round(size / max(view_zoom, 0.01)))
    )

    if not track["stroke_open"]:

        push_undo()

        track["stroke_open"] = True

        track["prev_draw"] = vpt

        # Small initial dot makes short strokes visible.
        cv2.circle(
            canvas,
            vpt,
            max(1, virtual_size // 2),
            color,
            -1,
            cv2.LINE_AA
        )

        return

    previous = track.get(
        "prev_draw"
    )

    if previous is None:

        track["prev_draw"] = vpt

        return

    # Prevent giant lines when tracking temporarily jumps.
    dx = vpt[0] - previous[0]
    dy = vpt[1] - previous[1]

    jump = float(
        np.hypot(dx, dy)
    )

    if jump > MAX_DRAW_STEP / max(
        view_zoom,
        0.01
    ):

        # Don't connect a tracking jump.
        track["prev_draw"] = vpt

        return

    cv2.line(
        canvas,
        previous,
        vpt,
        color,
        virtual_size,
        cv2.LINE_AA
    )

    track["prev_draw"] = vpt


def handle_erase(
    track: Dict[str, Any],
    pt: Tuple[int, int],
    size: int
) -> None:

    smooth_screen_pt = get_smoothed_draw_point(
        track,
        pt
    )

    vpt = screen_to_virtual(
        smooth_screen_pt
    )

    virtual_size = max(
        2,
        int(round(size / max(view_zoom, 0.01)))
    )

    if not track["stroke_open"]:

        push_undo()

        track["stroke_open"] = True

        track["prev_draw"] = vpt

        cv2.circle(
            canvas,
            vpt,
            virtual_size // 2,
            CANVAS_BG,
            -1,
            cv2.LINE_AA
        )

        return

    previous = track.get(
        "prev_draw"
    )

    if previous is None:

        track["prev_draw"] = vpt

        return

    dx = vpt[0] - previous[0]
    dy = vpt[1] - previous[1]

    jump = float(
        np.hypot(dx, dy)
    )

    if jump > MAX_DRAW_STEP / max(
        view_zoom,
        0.01
    ):

        track["prev_draw"] = vpt

        return

    cv2.line(
        canvas,
        previous,
        vpt,
        CANVAS_BG,
        virtual_size,
        cv2.LINE_8
    )

    track["prev_draw"] = vpt


# ==============================================================================
# 13. CAMERA
# ==============================================================================

cap = cv2.VideoCapture(0)

cap.set(
    cv2.CAP_PROP_FRAME_WIDTH,
    FRAME_W
)

cap.set(
    cv2.CAP_PROP_FRAME_HEIGHT,
    FRAME_H
)

cap.set(
    cv2.CAP_PROP_FPS,
    30
)

# Reduce internal camera buffering where supported.
cap.set(
    cv2.CAP_PROP_BUFFERSIZE,
    1
)

WINDOW_NAME = "Air Whiteboard"

cv2.namedWindow(
    WINDOW_NAME,
    cv2.WINDOW_AUTOSIZE
)

cv2.setMouseCallback(
    WINDOW_NAME,
    on_mouse
)


# ==============================================================================
# 14. MAIN REAL-TIME LOOP
# ==============================================================================

try:

    with HandLandmarker.create_from_options(
        options
    ) as landmarker:

        print(
            "[SYSTEM] Air Whiteboard active."
        )

        print(
            "[SYSTEM] Smooth drawing enabled."
        )

        print(
            "[SYSTEM] Press 'q' to quit."
        )

        while True:

            # ==============================================================
            # CAMERA
            # ==============================================================

            ok, frame = cap.read()

            if not ok:
                print(
                    "[CAMERA] Frame capture failed."
                )
                break

            frame = cv2.flip(
                frame,
                1
            )

            camera_feed = frame.copy()

            h, w = frame.shape[:2]


            # ==============================================================
            # FPS
            # ==============================================================

            now = time.perf_counter()

            dt = max(
                now - prev_time,
                1e-5
            )

            fps_buf.append(
                1.0 / dt
            )

            prev_time = now


            # ==============================================================
            # ASYNC HAND DETECTION
            # ==============================================================

            rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            mp_img = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb
            )

            # Millisecond timestamp.
            timestamp_ms = int(
                now * 1000
            )

            landmarker.detect_async(
                mp_img,
                timestamp_ms
            )


            # ==============================================================
            # READ LATEST RESULT
            # ==============================================================

            with result_lock:
                cur = latest_result


            # ==============================================================
            # FRAME STATE
            # ==============================================================

            color = current_color()

            brush = current_brush()

            mode = "IDLE"

            pointer_pt = None

            active_features = []

            sidebar_hover = None

            slider_consumed = False

            toolbar_handled = False


            # ==============================================================
            # HAND PROCESSING
            # ==============================================================

            if cur is not None and cur.hand_landmarks:

                features = [
                    gesture_features(
                        lm,
                        w,
                        h
                    )
                    for lm in cur.hand_landmarks
                ]

                active_features = features[
                    :MAX_HANDS
                ]

                assignment = match_hand_tracks(
                    active_features,
                    hand_tracks
                )

                # Show pointer at first detected hand regardless of gesture
                if active_features:
                    pointer_pt = active_features[0]["idx"]


                # ----------------------------------------------------------
                # Update tracking
                # ----------------------------------------------------------

                for fi, ti in assignment.items():

                    f = active_features[fi]

                    hand_tracks[ti][
                        "last_wrist"
                    ] = f["wrist"]

                    # Skeleton drawn on PiP instead
                    if False:

                        draw_skeleton(
                            frame,
                            f["lm"],
                            w,
                            h
                        )


                # ==========================================================
                # TOOLBAR / SLIDER
                # ==========================================================

                for f in active_features:

                    if not is_draw_finger(f):
                        continue

                    raw_pt = f["idx"]

                    # Smooth visual pointer independently.
                    # Find the associated track.
                    track_id = None

                    for fi, ti in assignment.items():

                        if active_features[fi] is f:
                            track_id = ti
                            break

                    if track_id is None:
                        continue

                    track = hand_tracks[
                        track_id
                    ]

                    pointer_pt = smooth_point(
                        track.get(
                            "smooth_pointer"
                        ),
                        raw_pt,
                        POINTER_SMOOTHING
                    )

                    track[
                        "smooth_pointer"
                    ] = pointer_pt


                    # ------------------------------------------------------
                    # Brush slider
                    # ------------------------------------------------------

                    if brush_slider.handle(
                        raw_pt,
                        active=True
                    ):

                        slider_consumed = True

                        for tr in hand_tracks:
                            close_stroke(tr)

                        break


                    # ------------------------------------------------------
                    # Toolbar
                    # ------------------------------------------------------

                    if point_in_toolbar(
                        raw_pt
                    ):

                        sidebar_hover = raw_pt

                        item = hit_toolbar(
                            raw_pt
                        )

                        if (
                            item is not None
                            and cd_ok(
                                item["id"]
                            )
                        ):

                            apply_toolbar_item(
                                item
                            )

                        toolbar_handled = True

                        for tr in hand_tracks:
                            close_stroke(tr)

                        break


                # Release slider when finger leaves it.
                if not slider_consumed:

                    brush_slider.handle(
                        None,
                        active=False
                    )


                # ==========================================================
                # CANVAS GESTURES
                # ==========================================================

                if (
                    not slider_consumed
                    and not toolbar_handled
                ):

                    hands_in_canvas = [
                        f
                        for f in active_features
                        if not point_in_toolbar(
                            f["idx"]
                        )
                    ]

                    zoom_hands = [
                        f
                        for f in hands_in_canvas
                        if is_two_finger(f)
                    ] if GESTURE_ZOOM_ENABLED else []

                    open_hands = [
                        f
                        for f in hands_in_canvas
                        if is_open_palm(f)
                    ]


                    # ======================================================
                    # ZOOM
                    # ======================================================

                    if zoom_hands:

                        mode = "ZOOM"

                        anchors = [
                            (
                                (
                                    f["idx"][0]
                                    + f["mid"][0]
                                ) // 2,

                                (
                                    f["idx"][1]
                                    + f["mid"][1]
                                ) // 2
                            )
                            for f in zoom_hands
                        ]

                        dists = [
                            dist(
                                f["idx"],
                                f["mid"]
                            )
                            for f in zoom_hands
                        ]

                        screen_anchor = (
                            int(
                                np.mean(
                                    [
                                        p[0]
                                        for p in anchors
                                    ]
                                )
                            ),

                            int(
                                np.mean(
                                    [
                                        p[1]
                                        for p in anchors
                                    ]
                                )
                            )
                        )

                        distance_now = float(
                            np.mean(dists)
                        )


                        if (
                            zoom_state[
                                "distance"
                            ] is not None
                            and
                            zoom_state[
                                "distance"
                            ] > 10
                        ):

                            rel = (
                                distance_now
                                /
                                zoom_state[
                                    "distance"
                                ]
                            )

                            # Smaller response = smoother zoom.
                            zoom_delta = (
                                rel - 1.0
                            ) * 0.45

                            if abs(
                                zoom_delta
                            ) > 0.003:

                                target_zoom = (
                                    view_zoom
                                    *
                                    (
                                        1.0
                                        + zoom_delta
                                    )
                                )

                                zoom_view_around(
                                    screen_anchor,
                                    target_zoom
                                )


                        zoom_state[
                            "distance"
                        ] = distance_now

                        zoom_state[
                            "anchor"
                        ] = screen_anchor


                        # Visual pinch guide.
                        for f in zoom_hands:

                            cv2.line(
                                frame,
                                f["idx"],
                                f["mid"],
                                M["accent"],
                                2,
                                cv2.LINE_AA
                            )


                        for tr in hand_tracks:
                            close_stroke(tr)


                    # ======================================================
                    # PAN
                    # ======================================================

                    elif open_hands:

                        mode = "PAN"

                        centers = [
                            f["palm"]
                            for f in open_hands
                        ]

                        anchor = (
                            int(
                                np.mean(
                                    [
                                        p[0]
                                        for p in centers
                                    ]
                                )
                            ),

                            int(
                                np.mean(
                                    [
                                        p[1]
                                        for p in centers
                                    ]
                                )
                            )
                        )


                        zoom_state[
                            "distance"
                        ] = None


                        if prev_pan_pt is None:

                            prev_pan_pt = anchor

                        else:

                            dx = (
                                anchor[0]
                                - prev_pan_pt[0]
                            )

                            dy = (
                                anchor[1]
                                - prev_pan_pt[1]
                            )

                            if (
                                abs(dx) > 1
                                or abs(dy) > 1
                            ):

                                pan_viewport(
                                    dx,
                                    dy
                                )

                            prev_pan_pt = anchor


                        pointer_pt = anchor


                        for tr in hand_tracks:
                            close_stroke(tr)


                    # ======================================================
                    # DRAW / ERASE / IDLE
                    # ======================================================

                    else:

                        prev_pan_pt = None

                        zoom_state[
                            "distance"
                        ] = None


                        active_ids = set(
                            assignment.values()
                        )


                        for fi, ti in assignment.items():

                            f = active_features[fi]

                            track = hand_tracks[ti]


                            if point_in_toolbar(
                                f["idx"]
                            ):
                                continue


                            # ------------------------------------------------
                            # Closed fist = stop
                            # ------------------------------------------------

                            if is_closed_hand(f):

                                close_stroke(track)

                                continue


                            # ------------------------------------------------
                            # Drawing finger
                            # ------------------------------------------------

                            if is_draw_finger(f):

                                pt = f["idx"]

                                pointer_pt = smooth_point(
                                    track.get(
                                        "smooth_pointer"
                                    ),
                                    pt,
                                    POINTER_SMOOTHING
                                )

                                track[
                                    "smooth_pointer"
                                ] = pointer_pt


                                if tool == "DRAW":

                                    mode = "DRAW"

                                    handle_draw(
                                        track,
                                        pt,
                                        color,
                                        brush
                                    )


                                elif tool == "ERASE":

                                    mode = "ERASE"

                                    handle_erase(
                                        track,
                                        pt,
                                        eraser_size()
                                    )


                            else:

                                close_stroke(
                                    track
                                )


                        # --------------------------------------------------
                        # Reset tracks whose hand disappeared
                        # --------------------------------------------------

                        for ti, track in enumerate(
                            hand_tracks
                        ):

                            if ti not in active_ids:

                                reset_track(
                                    track
                                )

                                reset_smoothing(
                                    track
                                )


            # ==============================================================
            # NO HAND
            # ==============================================================

            else:

                prev_pan_pt = None

                zoom_state[
                    "distance"
                ] = None

                brush_slider.handle(
                    None,
                    active=False
                )

                for track in hand_tracks:

                    close_stroke(
                        track
                    )


            # ==============================================================
            # MOUSE SLIDER
            # ==============================================================

            if (
                _mouse_pt is not None
                and _mouse_down
            ):

                brush_slider.handle(
                    _mouse_pt,
                    active=True
                )

            elif not (
                cur
                and cur.hand_landmarks
            ):

                brush_slider.handle(
                    None,
                    active=False
                )


            # ==============================================================
            # HOVER
            # ==============================================================

            hover_pt = (
                pointer_pt
                if pointer_pt is not None
                else _mouse_pt
            )


            # ==============================================================
            # RENDER VIRTUAL CANVAS AS MAIN DISPLAY
            # ==============================================================

            visible_canvas = render_view(
                canvas
            )

            frame = visible_canvas.copy()

            # PiP removed - whiteboard is fully clear for writing


            # ==============================================================
            # GRID
            # ==============================================================

            if grid_on:
                draw_grid(frame)


            # ==============================================================
            # CURSOR
            # ==============================================================

            cursor_size = (
                eraser_size()
                if tool == "ERASE"
                else brush
            )

            if tool == "DRAW" and pointer_pt is not None:
                draw_pencil_cursor(frame, pointer_pt, color, cursor_size)
            else:
                draw_cursor_overlay(
                    frame,
                    pointer_pt,
                    tool,
                    color,
                    cursor_size
                )


            # ==============================================================
            # UI
            # ==============================================================

            draw_toolbar(
                frame,
                tool,
                color_idx,
                grid_on,
                hover_pt
            )

            draw_status_hud(
                frame,
                tool,
                current_color_name(),
                brush,
                grid_on,
                fps=(
                    float(np.mean(fps_buf))
                    if fps_buf
                    else 0.0
                ),
                hands=len(
                    active_features
                )
            )

            # draw_gesture_legend(
            #     frame
            # )


            # ==============================================================
            # DISPLAY
            # ==============================================================

            cv2.imshow(
                WINDOW_NAME,
                frame
            )

            key = cv2.waitKey(1) & 0xFF


            # ==============================================================
            # KEYBOARD SHORTCUTS
            # ==============================================================

            if key == ord("q"):
                break

            elif key == ord("z"):
                do_undo()

            elif key == ord("y"):
                do_redo()

            elif key == ord("c"):
                do_clear()

            elif key == ord("s"):
                save_canvas()

            elif key == ord("g"):
                grid_on = not grid_on

            elif key == ord("d"):
                is_light_mode = not is_light_mode
                print(
                    "[COLOR] %s mode" % (
                        "Light" if is_light_mode else "Dark"
                    )
                )

            elif key == ord("1"):
                tool = "DRAW"

            elif key == ord("2"):
                tool = "ERASE"

            elif key == ord("3"):
                tool = "PAN"

            elif key == ord("["):

                brush_slider.value = max(
                    BRUSH_MIN,
                    brush_slider.value - 2
                )

            elif key == ord("]"):

                brush_slider.value = min(
                    BRUSH_MAX,
                    brush_slider.value + 2
                )

            elif key in (
                ord("+"),
                ord("=")
            ):

                zoom_view_around(
                    (
                        FRAME_W // 2,
                        FRAME_H // 2
                    ),
                    view_zoom * 1.10
                )

            elif key in (
                ord("-"),
                ord("_")
            ):

                zoom_view_around(
                    (
                        FRAME_W // 2,
                        FRAME_H // 2
                    ),
                    view_zoom * 0.90
                )

            elif key == ord("0"):

                reset_view()

                print(
                    "[VIEW] Zoom and viewport reset."
                )


finally:

    cap.release()

    cv2.destroyAllWindows()

    print(
        "[SYSTEM] Camera released."
    )

    print(
        "[SYSTEM] Air Whiteboard shutdown complete."
    )