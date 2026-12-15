---
name: ppt-sine-band-rice-paper-figure
description: >-
  Use when the user wants a classical Chinese character/literature slide with a
  sine-wave teal band between rice-paper pieces, a cut-out figure and vertical
  calligraphy (林黛玉 tutorial).
---
# 林黛玉｜曲线宣纸人物

**内容展示**

1. Teal background.
2. Build a band as union of sine-wave strips with shapely; full slide rectangle minus band gives left and right pieces; emit as custGeom filled with rice-paper texture (pre-cropped image, since srcRect is ignored on custGeom), with outerShdw.
3. Figure (painting/character) cut out with rembg; clean alpha (threshold + small erode) and place over the band.
4. Vertical calligraphy title text (eaVert) and a short poem/intro.

Reference: /workspace/tut20/w20/s23.py.

Defaults: 16:9, English in Times New Roman, text >=24pt, show render, email pptx via draft card (<10 MB).
