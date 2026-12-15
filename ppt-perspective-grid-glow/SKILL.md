---
name: ppt-perspective-grid-glow
description: >-
  Use when the user wants a dark tech-style PPT slide with a glowing perspective
  grid floor, light streak and a framed photo (透视网格 tutorial).
---
# 未来之境｜发光透视网格

**封面**

1. Black slide background.
2. Perspective grid: compute vanishing-point lines and horizontals in Python, emit as one custGeom path of thin lines; fill random cells as custGeom quads with white/accent at alpha 15/35/60/90%.
3. Black gradient rectangle fading the grid into the top.
4. Light streak: three thin stacked ellipses with path (radial) gradient white->transparent across the horizon.
5. Frame rectangle with gradient line, and a photo with white border above the streak.
6. Title + subtitle (>=24pt).

Reference: /workspace/tut20/w20/s21.py.

Defaults: 16:9, English in Times New Roman, text >=24pt, show render, email pptx via draft card (<10 MB).
