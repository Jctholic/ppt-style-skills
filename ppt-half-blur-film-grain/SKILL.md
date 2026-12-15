---
name: ppt-half-blur-film-grain
description: >-
  Use when the user wants a PPT slide with one side of the photo blurred with
  film grain and the other side sharp (熙熙PPT Golden Hour Glow tutorial).
---
# Golden Hour｜半屏虚化与胶片颗粒

**封面**
Reference build: /workspace/tut19/w/s12.py.
1. Photo fills the slide.
2. Copy baked with GaussianBlur 40px (1920 wide) + monochrome grain (±13 levels, ~0.33 strength).
3. Keep the copy at full-slide position, crop away its right part (crop_right) and shrink width to match, so blur aligns exactly; add right-facing outer shadow.
4. Centred spaced Times title ~46pt with text shadow, 24pt body, accent button, vertical stacked place name.
