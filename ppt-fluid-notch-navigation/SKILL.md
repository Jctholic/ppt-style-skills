---
name: ppt-fluid-notch-navigation
description: Create a clickable five-section PowerPoint navigation with a blue fluid-shaped left sidebar whose concave rounded slot slides to the chosen tab while editable right-hand content changes. Use for interactive agendas, lessons or business reports with persistent navigation; not for circular carousels or rotating agendas.
---

# 流体凹槽式交互导航（P0072）

For five sections, start from a copy of the 16:9 editable [template](assets/template.pptx). Reference: [豚胖胖的PPT · P0072](https://xhslink.com/o/AuHRdiHUMaj). In slideshow, each of the five PART tabs is clickable from every slide. Selecting a tab slides the concave slot to its row over 0.5 s and reveals that page's content.

## Image sources

The repository author used AI to generate both embedded illustrations. The label script only updates text.

## Adapt the template

1. Open a copy of the template. Preserve the five slide order and the left-side moving field, icons, label objects and transparent hyperlink rectangles. Replace the right-side title, text, images and diagrams with the actual content; the examples are fictional demonstration data, not source facts.
2. To change navigation labels and headings consistently, prepare a UTF-8 JSON file with two arrays, each exactly five strings:
   ```json
   {"labels":["PART 01","PART 02","PART 03","PART 04","PART 05"],"titles":["课程导入","核心词汇","课文阅读","课堂练习","总结复习"]}
   ```
   Run `python scripts/replace_labels.py config.json output.pptx`. The script updates all 25 label objects and five headings, preserving the exact transition and slide links. Keep short labels (roughly 8 Latin characters or 4–5 Chinese characters) and short headings.
3. For different colors, update the single gradient sidebar and icon palettes consistently across all five states. The nav is an editable freeform, not an image or a stack of white masks. Keep the same geometric path, dimensions and object identity on every slide.

## Motion and interaction invariants

- Canvas 1280×720 design coordinates. Sidebar width 331, height 1440; its notch center is at local y=720. Translate the whole field vertically so the notch matches row centers 114, 237, 360, 483 and 606. The outer edges stay outside the slide.
- The notch has convex outer shoulders and a left rounded concave end; the underlying pale background shows through. Do not overlay a separate moving white pill.
- Keep `!! Moving blue notch field`, `!! Icon disk N`, `!! Icon line N`, and `!! Nav label N` stable across slides, including persistent creation IDs. The active disk darkens; label becomes dark/strong. Other labels remain light.
- All 25 top-layer transparent hit areas link to internal slide targets using native slide hyperlinks. Do not replace with external URLs. Native Morph by object, 500 ms, no automatic advance and no advance on ordinary background click. Fast fade fallback for viewers without Morph support.
- Keep content on the right; only the sidebar moves. Use distinct content shape names for different pages and avoid long off-slide arrays or repeated image stacks. The approved file uses two embedded pictures and native editable shapes; this minimizes unnecessary rendering work.

## Verify

Inspect every slide and test arbitrary jumps (1→4→2→5→1), including a nonadjacent jump, in the intended slideshow app. Check that the notch moves vertically without a hard stop or discontinuity, selected label matches the page, and each row is clickable. Static renders and hyperlink validation do not establish real slideshow performance. The example was approved by the requester after viewing; do not claim independent WPS runtime testing unless performed.
