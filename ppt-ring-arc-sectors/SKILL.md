---
name: ppt-ring-arc-sectors
description: >-
  Use when the user wants a PPT slide with a large ring arc split into
  picture-filled sectors from a corner (熙熙PPT A Letter From the Starry Sky
  tutorial).
---
# 星空来信｜圆弧扇区组图

**封面**
Reference build: /workspace/tut19/src/a1/s05.py.
1. With shapely: ring (r1≈9.75in, r2≈15in) centred off-slide bottom-right, intersected with the slide rect.
2. Cut with 4 thin radial bars at equal angles (difference) → 5 sectors; export each to custGeom.
3. Picture-fill each sector (srcRect cropped to bbox aspect) + soft shadow.
4. Base arc: a slightly wider pale ring (α88) under the sectors, visible in gaps and along the inner edge.
5. Background painting with ~25% dark overlay; text right-aligned inside the inner circle (46pt title, 24pt body).
