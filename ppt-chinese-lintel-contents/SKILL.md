---
name: ppt-chinese-lintel-contents
description: >-
  Use when the user wants a Chinese-style contents (目录) slide with a door-lintel
  picture arch and flower-window number badges (熙熙PPT 丝路目录 tutorial).
---
# 丝路目录｜门楣与花窗序号

**目录**
Reference build: /workspace/tut19/w/s11.py.
1. Lintel: shapely union of 3 stacked rounded rects (narrowing downward) + a brace point, exported to custGeom; picture fill with srcRect to aspect; shadow dark-red α60 blur 30pt.
2. Badges: two crossed rounded rects merged. Big = white fill + gradient outline + soft shadow; small (0.76x) gradient brown fill on top.
3. Numbers 壹贰叁肆 as calligraphy PNGs; items as vertical eaVert 28pt Chinese + vert Times italic 24pt English.
4. 目/录 either side of the arch, 'Contents' in the gap, a seal at the brace tip (keep seal text as large as fits).
