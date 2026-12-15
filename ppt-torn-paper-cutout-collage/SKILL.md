---
name: ppt-torn-paper-cutout-collage
description: >-
  Use when the user wants a PPT city/travel collage slide with torn-paper strips
  and white-bordered cut-out landmarks (熙熙PPT 天津 tutorial).
---
# 天津｜撕纸地标拼贴

**内容展示**
Reference build: /workspace/tut19/src/a1/s06.py, s06_assets.py.
1. Solid dark-blue background.
2. Torn strips drawn in PIL: edges = slanted line + multi-octave noise (22/8/3/1.5px), off-white with crease and fibres, blurred offset shadow.
3. Freeform custGeom following the inner edges, tile-filled with a paper texture (tile sx=sy=60%).
4. Landmarks cut with rembg; white border = dilated alpha mask → contours → custGeom white with shadow under the PNG.
5. Overlap buildings bottom-aligned, add small decorations, red calligraphy city name, 24pt English tagline.
Keep alpha PNGs ≤760px to control file size.
