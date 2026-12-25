---
name: ppt-group-photo-camera-zoom
description: Create a cinematic editable PowerPoint team or character introduction from one group photo, smoothly zooming and panning to each person with a moving white four-corner viewfinder and a translucent chamfered biography card. Use for one group photograph with individual introductions, not a fixed photograph with a moving dark spotlight.
---

# 一张合照的镜头缩放人物介绍（P0070）

Use the editable [six-slide PPTX template](assets/template.pptx). [Reference video: 豚胖胖的PPT P0070](https://xhslink.com/o/53VpysWIMWM).

Start with the complete 16:9 photograph. Each click smoothly enlarges and moves the same photograph to the next person. A white four-corner viewfinder highlights that person's upper body, while a translucent chamfered profile card travels to a clear part of the slide. Text remains editable. The AI-generated group portrait shows five fictional woodland explorers. The camera follows the red panda, kingfisher, koala, hedgehog and otter, in that order.

## Reuse with one new photo

Choose a wide photo with faces separated enough to frame each subject clearly. Crop to 16:9 first. Determine the center of each person's head-and-upper-torso area on that *cropped* picture, normalized from 0 to 1. Prepare JSON containing exactly five profiles, for example:

```json
{"people":[
 {"name":"Alice","role":"Project lead","description":["Plans the project.","Coordinates teams.","Tracks milestones."],"focus":[0.13,0.32],"zoom":2.1,"card":"right"},
 {"name":"Ben","role":"Engineer","description":["Builds prototypes.","Tests solutions.","Supports delivery."],"focus":[0.33,0.29],"zoom":2.1,"card":"left"},
 {"name":"Cathy","role":"Designer","description":["Develops concepts.","Refines visuals.","Makes ideas clear."],"focus":[0.51,0.38],"zoom":2.2,"card":"left"},
 {"name":"Daniel","role":"Planner","description":["Researches ideas.","Finds connections.","Creates narratives."],"focus":[0.66,0.29],"zoom":2.1,"card":"right"},
 {"name":"Eva","role":"Researcher","description":["Listens to users.","Collects feedback.","Identifies needs."],"focus":[0.83,0.38],"zoom":2.1,"card":"left"}
]}
```

Run `python scripts/replace_people.py group.jpg people.json new.pptx` (requires Pillow and lxml). It replaces the single shared photograph, reframes each selected person, and updates all five cards without losing the native transitions. Use concise names, roles and three short description lines. Review each page and adjust the focus, zoom and card side if a card blocks the selected person. For another headcount, duplicate/remove focus slides and preserve stable names and the same image relationship; do not duplicate the underlying image unnecessarily.

## Motion invariants

- All slides use one actual shared photo part (`!! Camera photo`); keep object and creation IDs stable. The first photo is the entire slide; on later slides only its scale/position changes. Clamp position so the photo covers the complete 1280×720 viewport even during interpolation, with no blank borders.
- The same editable four-corner bracket and translucent six-sided card travel between focus states. Preserve identity on each slide. New profile text uses distinct per-person names, allowing it to change while background/marks/card move.
- The card is native white fill at 85% opacity; place it to the side of the selected body. Use restrained type and color that remain legible over the photo.
- Native Morph by object, 850 ms, advance on click; fallback fade in viewers without Morph. No embedded video or frame-by-frame bitmap duplication.
- Test overview → focus, each neighboring camera movement, and the last hold in the target app. Confirm the correct face remains inside the four-corner frame, the photo pans instead of flashing, and the card doesn't cover the face. Static renders and structural checks do not prove WPS playback. Report WPS playback only after testing it.
