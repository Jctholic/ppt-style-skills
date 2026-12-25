---
name: ppt-web-card-carousel
description: Build an editable web-style PowerPoint carousel with six looped destinations, full-slide dark photo backgrounds, sliding rounded portrait cards that enlarge into focus, a vertical progress rail, and clickable arrows, dots, and preview cards. Use for travel galleries, character introductions, product showcases, or image-rich interactive lessons.
---

# 网页式多图交互轮播

For six destinations, start from a copy of the [template](assets/template.pptx). [Reference from 豚胖胖的PPT](https://xhslink.com/o/77rlZKoBZkE). Each slide presents one topic, a prominent portrait card and two preview cards. The arrows cycle forward/backward, the six dots jump directly, and clicking a preview selects it.

## Image sources

The template notes identify the six landscapes as AI illustrations. Each scene appears as a background and a portrait card. Replace both versions together and update the photo credits.

## Adapt the template

Prepare six items in JSON:
```json
{"items":[
  {"title":"Destination 1","label":"Highlights","body":"A short description.","image":"photo1.jpg"},
  {"title":"Destination 2","label":"Highlights","body":"A short description.","image":"photo2.jpg"},
  {"title":"Destination 3","label":"Highlights","body":"A short description.","image":"photo3.jpg"},
  {"title":"Destination 4","label":"Highlights","body":"A short description.","image":"photo4.jpg"},
  {"title":"Destination 5","label":"Highlights","body":"A short description.","image":"photo5.jpg"},
  {"title":"Destination 6","label":"Highlights","body":"A short description.","image":"photo6.jpg"}
]}
```
Run `python scripts/replace_carousel.py config.json new.pptx` (Pillow and lxml required). The tool updates titles, description labels and body text, generates a 16:9 dark background and 3:4 upright crop per item, and changes the shared image parts once. Optionally provide separate `background` and `card` image paths for an item instead of `image`. Paths are relative to config. Do not use user-private photos in publicly shared templates without permission.

## Geometry and motion

- Use a 16:9, 1280×720 design canvas. Dark full-slide image is a native slide background, not an animated oversized picture overlay.
- Fixed left rail: x77; six node centers at y63,182,301,420,539,658. The active white dot moves vertically. Leave titles and body on the left, image deck on the right.
- Active card x638 y133, 266×354. The two previews are x930 and x1148 at y178 with size 198×264. Keep a fourth image just to the right outside the viewport to enter into the next state. Keep corners slightly rounded. These four images per slide represent topics i, i+1, i+2, i+3 modulo six.
- Stable picture identity `!! Card N` matches the same image across overlapping states; the outgoing card is omitted rather than sent flying across the row. This makes adjacent transitions including 6→1 and 1→6 cyclic while keeping the deck small. Maintain consistent media relationship targets and stable creation IDs. Distinct text labels prevent one title's letters from morphing into another title.
- Native Morph by object, 500 ms, with fast fade fallback; no advance on an ordinary background click. 11 native slide links per screen: two arrow controls, six numbered navigation dots, three visible clickable cards. Directly link each to its intended slide; previous and next use cyclic arithmetic. Avoid embedded video, rasterized full-slide states and excessive preloaded offscreen cards.

## Verify

Inspect all six slides, then use the actual intended slideshow app to click next, previous, 6→1, 1→6, a nonadjacent dot and the third preview. Confirm active dot, title, background and card all correspond, photos remain sharp and do not sweep erratically over the content. The template was accepted by the requester; static layout and 66 link targets were validated, but independent WPS runtime was not tested. File size alone does not establish performance.
