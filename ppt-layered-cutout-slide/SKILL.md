---
name: ppt-layered-cutout-slide
description: >-
  Use when the user wants a PPT slide in the 'masked background + pill-bar
  cutouts + subject pop-out layer' style (熙熙PPT 向上生长的绿意 tutorial), on any topic
  or photo.
---
# Layered cutout slide (蒙版 + 圆角条带镂空 + 主体抠图叠层)

Delegate the build to a knowledgeWork subagent with these steps. Build with python-pptx; 16:9 (13.333x7.5 in).

## Steps
1. **Background photo**: use the user's image, or generate one with GenerateImage (16:9). The subject (tree, person, building...) should sit on the right half with strong depth (e.g. low-angle shot). Set it as the slide background fill. Compress to JPEG q80-85, ~1920 px.
2. **Soft mask**: full-slide rectangle, solid fill in a pale tint picked from the photo's main colour (green photo -> ~#D6E0A8), 20% transparency (i.e. alpha 80%), no outline.
3. **Pill-bar cutouts**: 3-5 rounded rectangles (corner adjust to max for pill shape) staggered on the right half, the last one may run off the edge. Fill them with slide background fill (`<a:grpFill/>` is wrong; use `<p:bgFill>`-style 'useBgFill="1"' on the sp). They reveal the vivid un-masked photo. Fallback if the target app lacks support (Google Slides/Keynote): crop the photo to each bar's box and use it as picture fill.
4. **Subject pop-out layer**: matte the subject with rembg (pip install rembg; add a colour mask for thin details), save transparent PNG, place it at exactly the background's position and size, above the bars. Fade or trim parts that would cross the text area. Verify alignment on a render (target <=1 px off).
5. **Text on the empty left side**: big title (brush calligraphy font such as Ma Shan Zheng for Chinese; render to PNG if embedding bloats the file, put the text in alt text), a round colour accent behind one character, a small red seal tag, and 2-4 lines of body text beside a thin coloured vertical bar. Text layer sits above the subject layer.
6. **Render and check**: render to JPG with LibreOffice, look at it, fix overlaps and alignment. Keep the pptx under 10 MB.

## User preferences to apply when relevant
- English in Times New Roman, body text >= 24 pt, 16:9 for the classroom screen.
- Offer an English classroom variant if the user is teaching.
- Deliver: show render images in chat, then email the pptx via a draft card if chat downloads don't work for the user.
