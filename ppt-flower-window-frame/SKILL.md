---
name: ppt-flower-window-frame
description: >-
  Use when the user wants a PPT slide with a Chinese flower-window (花窗) shaped
  picture straddling a dark textured band (熙熙PPT 东方之美 tutorial).
---
# 东方之美｜花窗与纹理带

**封面**
Reference build: /workspace/tut19/w/s09.py.
1. Light paper texture background; a theme-colour rect under a slightly shorter dark texture band so a light rim shows.
2. Window outline: one custGeom of 12 cubicBezTo (3 per quadrant: concave in, convex lobe, concave out), square path w/h, mirrored (= braces + rounded rects 结合).
3. A 1.09x copy as frame (theme colour α88, soft shadow) under the picture-filled window, straddling the band.
4. Calligraphy title of mixed sizes + English italic, subtitle on a dry-brush stroke, pill tags (double roundRect), rembg decoration.
