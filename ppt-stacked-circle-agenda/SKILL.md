---
name: ppt-stacked-circle-agenda
description: Create a lightweight dynamic four-part PowerPoint agenda using five oversized overlapping circles, layered right-hand shadows, a vertical CONTENT title, and numbered chapters that spread from a collapsed off-canvas stack. Use for dynamic agenda or section-overview slides in purple or blue palettes.
---

# 紫蓝双色叠圆动态目录（P0052）

Use the exact accepted [editable four-slide template](assets/template.pptx). [Reference: 豚胖胖的PPT P0052](https://xhslink.com/o/6RM31EsBopE). Slides 1–2 demonstrate purple; slides 3–4 demonstrate blue. Each pair has a brief automatic off-canvas start followed by an editable expanded agenda. Keep a single pair when using the design inside another deck.

The linked tutorial illustrates the circle positions and entrance timing. For a new deck, verify the label positions in both color variants.


## Customize

Use the actual four section names; avoid generic business labels unless appropriate. Edit both start and end states consistently. To batch-change titles and optionally colors, use `python scripts/replace_agenda.py config.json new.pptx` (Python and lxml).

```json
{"heading":"CONTENT","topics":[["课程","导入"],["词汇","学习"],["课文","阅读"],["课堂","练习"]]}
```

Optionally set `purple` and/or `blue` to an object with `background` (six-digit RGB hex string, no # required) and `circles` (five hex colors from lightest front-left to darkest rear-right). Retain white-text contrast. Topic rows are intentionally two short lines, ideally two or three Chinese characters per line.

## Geometry & motion

- Canvas 1280×720. All five native circles have radius 438 px and center y360; use reverse z-order (darkest/rightmost behind, lightest/leftmost on top), no outline. Native outward shadow to the right, blur and distance 10 pt, opacity 55%.
- Expanded right edges are 294, 548, 802, 1056, 1310 px; the first circle is largely beyond the left edge. Place vertical CONTENT center near x116 and the four text groups near right edge minus 140 px. Circle colors progress light to dark; numbers and two-line labels remain white and editable.
- Start each palette with all circles stacked off the left side, right edge −30 px, and all text off-canvas. Keep persistent shape names and creation IDs between start/end states. Use native Morph by object, 1.0 s, with fast fade fallback. Start slide advances automatically after 160 ms; end slide waits for a click.
- No images, screen recordings or extra animation-frame slides; the accepted deck is approximately 33 KB. Do not replace editable circles with a flattened image.

Verify the expanded state and the initial off-canvas state, then play both transitions in the target app to ensure the circles and text travel together. Static rendering and OOXML checks passed; the requester approved the sample. Independent WPS live playback was not tested.
