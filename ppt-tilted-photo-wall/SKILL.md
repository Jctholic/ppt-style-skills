---
name: ppt-tilted-photo-wall
description: >-
  Use when the user wants a PPT slide in the tilted photo-wall (3-5-5-5-3 rows)
  + gradient mask style (熙熙PPT 我的阿勒泰 tutorial).
---
# 我的阿勒泰｜斜排照片墙与渐变蒙版

**内容展示**
Reference build: /workspace/tut19/src/a1/s01.py (helpers lib.py).
1. Solid dark background. Tiles = rects with picture fill, ~2.75x1.55in, 0.1in gap, rows of 3/5/5/5/3.
2. Each row its own grpSp; all rows in a parent grpSp with rot ≈ -20° (chOff/chExt = off/ext). Stagger rows along their axis (±0.25-0.75in). Make the wall bigger than the slide (~14x8in) so it overflows.
3. Full-slide mask, linear 90° gradient in the bg colour, alpha 100/85/0/85/100 at 0/22/48/79/100% so the middle band is clear.
4. Use unique photos in the visible middle rows; any repeats go in top/bottom rows under the mask.
5. Title as white calligraphy (glyph outlines or PNG) with dark glow; stats with laurel decoration, 24pt labels, 36pt numbers.
User defaults: 16:9, Times New Roman for English, >=24pt, render with LibreOffice and check.
