---
name: ppt-certificate-arc-wall
description: >-
  Use when the user wants an honours/awards PPT slide with certificates curving
  in a 3D arc, reflections, trophy and stat badges (证书墙 tutorial).
---
# 荣誉长廊｜弧形证书墙

**内容展示**

1. Draw certificates (or use real scans) in PIL, in pairs.
2. Bake perspective with OpenCV warpPerspective so they bend along an arc (bigger at sides, smaller centre or vice versa); add lighting ramp and faded reflection.
3. Bottom gradient rectangle as floor; trophy cut-out in centre.
4. Stat badges (numbers >=24pt) and title.

Reference: /workspace/tut20/k5/s25.py.

Defaults: 16:9, English in Times New Roman, show render, email pptx via draft card (<10 MB).
