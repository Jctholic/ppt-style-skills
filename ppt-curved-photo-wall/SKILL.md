---
name: ppt-curved-photo-wall
description: >-
  Use when the user wants a concave curved photo wall slide of 7x3 perspective
  tiles (彩云之南 tutorial).
---
# 彩云之南｜弧面照片墙

**内容展示**

1. 7x3 grid, column widths ~1.55/1.62/1.68/1.74/1.68/1.62/1.55in, 0.1in gaps.
2. Column top edge 1.95-0.75*d^2, bottom 5.6+0.6*d^2, d=(x-centre)/6 (outer columns taller = concave).
3. Split each column into 3 rows; warp each photo with cv2.getPerspectiveTransform to its tile quad (transparent PNG, 200dpi).
4. White-to-light-blue gradient bg, 44pt bold title, 24pt italic caption.

Reference: /workspace/tut52/src/build.py.

Defaults: 16:9, English in Times New Roman, varied topic-matched images, show render, email pptx via draft card (<10 MB).
