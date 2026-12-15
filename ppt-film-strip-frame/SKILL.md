---
name: ppt-film-strip-frame
description: >-
  Use when the user wants a PPT slide with a rotated copper film-strip holding 3
  photos (熙熙PPT Cinematic Light tutorial).
---
# Cinematic Light｜胶片三连画

**内容展示**
Reference build: /workspace/tut19/src/s14.py (h.py).
1. Strip = one custGeom: outer rect clockwise + sprocket holes anticlockwise as subpaths (real holes). ~3.5in wide, running off top and bottom; 0.17in holes at 0.34in pitch.
2. Copper linear gradient 90° (6B3E24/9A6142/E0BE98/4E2A16), rot ~7°, outer shadow.
3. Three photos same ratio, centres rotated about the strip centre with the same rot (no group rotation).
4. Full-bleed photo background + black gradient behind text; Times 46pt title, 24pt italic body.
Render to PNG directly (PDF export washes out holed gradients).
