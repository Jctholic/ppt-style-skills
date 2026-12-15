---
name: ppt-blurred-cards-sharp-overlay
description: >-
  Use when the user wants a PPT slide of blurred portrait cards with sharp
  soft-edged images on top and reflections, e.g. four seasons/four items (熙熙PPT
  人间四季 tutorial).
---
# 人间四季｜虚实竖卡与倒影

**内容展示**
Reference build: /workspace/tut19/src/a1/s07.py.
1. Watercolour background + painterly band across the top.
2. 3-5 portrait cards (~1.95x3.9in) at alternating heights; blur pre-baked (PIL GaussianBlur) — stands in for art-effect blur; white 0.75pt line + shadow.
3. Sharp crop of the same image inset on each card with softEdge ~2.5pt.
4. Reflection pre-baked as flipped, faded PNG below each card (LibreOffice ignores a:reflection; don't use both).
5. Labels as white glyphs, staggered brush title, 24pt body.
