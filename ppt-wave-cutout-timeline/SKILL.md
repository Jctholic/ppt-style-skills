---
name: ppt-wave-cutout-timeline
description: >-
  Use when the user wants a PPT timeline slide with a wavy cut-out band showing
  a painting through a textured paper frame (唐朝发展史 tutorial style), on any
  topic.
---
# Wave cutout timeline (矩形剪除波浪 + 发光 + 纸纹填充 + 时间轴)

Delegate to a knowledgeWork subagent. python-pptx, 13.333x7.5 in, blank layout.

1. Bottom layer: a themed wide painting (user's or GenerateImage), full slide.
2. Wave edges: top edge ~18 points with sharp mountain peaks (y 2.85-3.75 in), bottom edge ~10 gentle waves (y 4.55-5.0 in); smooth with Catmull-Rom.
3. Frame = custGeom on a full-slide shape with two closed subpaths (area above band, area below band), i.e. what Merge Shapes > Subtract yields. Remove p:style, no outline. For a hole not touching edges: outer rect + reversed hole path.
4. Glow layer: copy of frame, solid paper-tone fill (e.g. E9DBBD), `<a:glow rad="254000">` black alpha 30000 (20pt, 70% transparency). LibreOffice won't draw glow on picture-filled shapes, hence the separate layer.
5. Texture layer: identical copy on top, no effect, tiled blipFill with a rice-paper texture (tile sx/sy 70000).
6. Timeline: sample edge y at evenly spaced x; alternate events above/below; dark-red dot (8B1A1A, cream outline) on the edge, 1pt leader line, textbox 0.12 in right of line; year bold dark red, description dark ink (3A261C). Set latin/ea/cs fonts on CJK runs. Shorten text rather than shrink below 24pt.
7. Title top-left in calligraphy font (Ma Shan Zheng) or Times New Roman for English, with an ink-swirl accent.
8. Render via LibreOffice, check overlaps; verify glow by swapping painting for white. Keep under 10 MB.

Apply user prefs: English in Times New Roman, >=24pt, 16:9; offer an English classroom variant; show renders in chat, email the pptx via draft card.
