---
name: ppt-fish-scale-mosaic
description: >-
  Use when the user wants a PPT slide with a fish-scale (鱼鳞) tiled photo mosaic
  on rice paper, e.g. heritage/culture topics (熙熙PPT 非遗文化 tutorial).
---
# 非遗文化｜鱼鳞拼图

**内容展示**
Reference build: /workspace/tut19/w/s08.py (helpers H.py).
1. Rice-paper texture as slide background (procedural noise/fibres) + faint calligraphy watermark.
2. Scale shape custGeom in a 2r box: moveTo(0,R), arcTo st180 sw+180 (top semicircle), arcTo st270 sw-90, arcTo st0 sw-90, close (= 3 circles 拆分, keep top piece).
3. Tile: width 2r, rows r apart, odd rows shifted r; ragged row lengths, bleed off one edge.
4. Mix picture fills (unique photos) with tan solid scales; 3.5pt cream outline as gaps.
5. Inner shadow: bake into picture tiles (LibreOffice ignores innerShdw); keep a:innerShdw on solid scales for PowerPoint.
6. Staggered calligraphy title PNGs, vertical eaVert subtitles, red seal, 24pt body.
