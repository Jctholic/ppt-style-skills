---
name: ppt-bgfill-mosaic-knockout-title
description: >-
  Use when the user wants a PPT slide with a white-masked background, a
  rectangle mosaic using slide-background fill and a knockout title (熙熙PPT
  Spring Blooms tutorial).
---
# Spring Blooms｜拼贴镂空标题

**封面**
Reference build: /workspace/tut19/src/a1/s02.py.
1. Put the photo in as the slide background (p:bg/bgPr/blipFill), not a picture shape.
2. Full-slide white rect, alpha 80% (transparency 20%).
3. 10-15 rectangles of mixed sizes on one side, ~0.07in gaps, each `<p:sp useBgFill="1">`: they show the unmasked photo; gaps read as white lines.
4. Title as one glyph-outline custGeom (fontTools + skia-pathops simplify to remove overlaps) with useBgFill and a soft coloured outer shadow.
5. Subtitle, pill bar, body >=24pt in an accent colour.
Pitfall: useBgFill shows the slide background only, never shapes underneath. Multi-subpath custGeom must be overlap-free.
