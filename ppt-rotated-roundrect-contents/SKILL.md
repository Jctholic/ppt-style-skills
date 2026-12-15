---
name: ppt-rotated-roundrect-contents
description: >-
  Use when the user wants a fresh contents slide with two rotated rounded
  rectangles (one green gradient, one slide-background fill) and dot markers
  (夏日目录 tutorial).
---
# 夏日目录｜旋转圆角矩形

**目录**

1. Background image as p:bg blipFill; add a texture picture overlay with alphaModFix 90%.
2. Big rotated roundRect with green gradient fill; small rotated roundRect over it using useBgFill (shows background through, card-cut look) with soft shadow.
3. Dot markers along the card edge: white dot with a green inner dot.
4. Five contents items (number + Chinese title + English subtitle), aligned to the markers.
5. Title '目录 Contents'.

Reference: /workspace/tut20/w20/s22.py. Keep subtitles >=24pt where layout allows; tell the user if smaller.

Defaults: 16:9, English in Times New Roman, show render, email pptx via draft card (<10 MB).
