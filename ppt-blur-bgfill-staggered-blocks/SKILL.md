---
name: ppt-blur-bgfill-staggered-blocks
description: >-
  Use when the user wants an English cover slide where staggered sharp blocks
  cut through a blurred photo (Heavenly Fortress tutorial).
---
# Heavenly Fortress｜虚化背景与错落清晰块

**封面**

1. Sharp photo as slide background (p:bg blipFill).
2. Blurred copy (PIL GaussianBlur) as a full-slide picture on top.
3. Five staggered rectangles with useBgFill (reveal the sharp background) + outerShdw.
4. Light veil, English title/subtitle in Times New Roman (>=24pt) and a button shape.

Reference: /workspace/tut20/k5/s27.py.

Defaults: 16:9, show render, email pptx via draft card (<10 MB).
