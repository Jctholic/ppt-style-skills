---
name: ppt-page-curl-contents
description: >-
  Use when the user wants a contents slide with a page-curl photo and 3D
  gradient number badges (熙熙PPT 香港目录 tutorial).
---
# 香港目录｜翻页卷角与立体序号

**目录**
Reference build: /workspace/tut19/src/s16.py, curl.py.
1. Curl drawn in PIL/numpy: cut line xl = x0 - A·t^1.25, curl edge xr = x0 - B·t^2.4; cylinder shading + blurred shadow.
2. Photo as custGeom whose right side follows the cut curve (= 相交); place curl top on the photo edge.
3. Background gradient white→light blue at 60°.
4. Badge: white ellipse with gradient outline + shadow, smaller blue gradient ellipse on top, 28pt bold italic gradient number.
5. 'CONTENTS' with blue→white gradient text; give spaced text wide boxes.
