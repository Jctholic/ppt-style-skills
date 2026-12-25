# A folding fan from parameters

Run these commands from the skill folder. The two presets use Python 3.9 or later and its standard library. They need no PowerPoint template, tutorial footage or artwork.

```sh
python3 scripts/fan.py build presets/afterglow.json color.pptx
python3 scripts/fan.py check presets/afterglow.json color.pptx
python3 scripts/fan.py build presets/tide.json tide.pptx
python3 -B -m unittest discover -s tests -v
```

Use a new output name. Start the show on the first slide and click once to unfold the fan. Keep the two slides together. For a printout, use only the second slide. If the player lacks object Morph, the fallback is a fade.

## Change the effect

Duplicate a preset and edit the copy. A design class might compare thirteen warm and cool shades. An observation exercise can use six larger leaves and a slower turn in the opposite direction.

| Field | Accepted input |
| --- | --- |
| `leaves` | Integer from 3 to 32. |
| `spread_deg` | Total angle from 45 to 180 degrees. |
| `direction` | `clockwise` opens from the left. `counterclockwise` opens from the right. |
| `duration_ms` | Integer from 300 to 8000 for the Morph transition. |
| `palette` | One to 32 six-digit hex colors without a hash. The fan interpolates between them. The last color sets the small heading. |
| `foreground`, `background` | Text and canvas colors, in the same hex format. |
| `title` | An array of one or two short lines. |
| `kicker`, `subtitle` | A short string for each. |
| `image`, `credit` | Optional local PNG or JPEG with a required credit. Supply Pillow for this mode. |

To use a photograph, add `"image": "coast.jpg"` and a matching `"credit"` to your preset. The path is relative to that JSON file. Include the photographer, source, permission or license and crop information you have verified. The script embeds a single center crop and writes the credit into both slides. Avoid personal details that should not travel with the deck.

## What to check

The checker compares the original generated structure with the preset. It does not evaluate image rights or identify a substituted picture. Run it before other tools rewrite the file. Check for title overflow, gaps, picture alignment and a steady pivot during playback. Report which app and version you used. If you have only inspected rendered states, state that limit.

The [technical record](../technical-package.json) lists the implementation, the inspiration for the mechanism, AI assistance and the files intended for the technical package. Assess permission for the specific use separately.
