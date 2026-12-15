---
name: ppt-glass-trapezoid-people
description: >-
  Use when the user wants a PPT people/team introduction slide with glass
  trapezoid panels, cut-out portraits with reflections on a brown gradient band
  (人物介绍 tutorial).
---
# 团队初见｜玻璃梯形人物卡

**内容展示**

Build with python-pptx + raw XML; render with LibreOffice (own -env:UserInstallation profile) to check.

1. Background: lined/notebook texture drawn in PIL as the slide background.
2. Brown rectangle over top 2/3 of slide, 90° linear gradient, alpha 100% -> 20%.
3. Four trapezoid panels (rot 90°) side by side: white gradient fill (semi-transparent, glass look), gradient outline (LibreOffice shows it flat; acceptable).
4. White bottom rectangle with an upward outerShdw.
5. People: cut out with rembg, place one per panel standing on the white band; bake a faded vertical reflection in PIL below each.
6. Name (>=24pt) + short role line per person; title at top.

Reference implementation: /workspace/tut20/w20/s20.py if still present.

Defaults: 16:9, English in Times New Roman, text >=24pt, topic-matched images, show render, email pptx via draft card (<10 MB).
