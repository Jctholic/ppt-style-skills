---
name: ppt-before-after-curl
description: >-
  Use when the user wants a then-vs-now PPT slide: grayscale old photo and
  colour new photo split by a slanted seam with a page curl (熙熙PPT 浦东35年
  tutorial).
---
# 浦东三十五年｜新旧翻页对比

**内容展示**
Reference build: /workspace/tut19/src/s19.py, curl.py.
1. Slanted seam across the slide; page-curl PNG rotated by atan(dx/H) with its top on the seam.
2. Map the curl cut curve through the rotation; left piece = left of curve, right piece = complement, both custGeom picture fills.
3. Left fill uses `<a:blip><a:grayscl/>` for grayscale.
4. Copy of each piece filled black α55 (45% transparency).
5. 36pt title, white pill labels (then/now), 28pt key figures, 24pt body; right block right-aligned.
