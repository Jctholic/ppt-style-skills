---
name: ppt-gradient-table-overlay
description: >-
  Use when the user wants a PPT slide with a 1x10 table overlay whose columns
  step in transparency over a photo, e.g. company or institution intro (熙熙PPT
  企业介绍 tutorial).
---
# 企业介绍｜十列渐变数据页

**内容展示**
Reference build: /workspace/tut19/src/a1/s03.py.
1. Full-page photo as bottom layer.
2. graphicFrame table, 1 row = slide height, 10 equal columns; no tableStyleId, firstRow/bandRow=0, margins 0.
3. Each tcPr: lnL/R/T/B w=0 noFill (borders before fill), then solidFill brand colour with alpha 95,90,80…10 left→right.
4. Layer text on the opaque side: big name (40pt), outlined pill tags (24pt, keep >=3.9in wide), paragraph, icon row in circle frames, a white stats card.
LibreOffice renders per-cell alpha.
