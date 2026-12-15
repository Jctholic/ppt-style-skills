---
name: ppt-torn-paper-reveal
description: >-
  Use when the user wants a PPT slide where torn paper top and bottom reveals
  the middle of a painting/photo (熙熙PPT A Peaceful Rowing Journey tutorial).
---
# Rowing Journey｜撕纸揭幕

**封面**
Reference build: /workspace/tut19/w/s10.py.
1. Painting fills the slide; shift/scale so the subject sits in the opening.
2. PIL full-slide PNG of two off-white torn sheets (edge = trend + 3 noise scales, fibre hairs, blurred shadow toward opening).
3. One custGeom polygon per sheet following the tear minus a 3-22px rim (white torn core stays visible), filled with a dark mottled texture, no outline.
4. Title Times caps ~30pt spaced, 24pt body on a sheet.
Clamp polygons to the slide; one bbox per shape.
