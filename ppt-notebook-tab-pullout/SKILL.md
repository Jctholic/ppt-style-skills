---
name: ppt-notebook-tab-pullout
description: Create a classroom or micro-lesson PowerPoint styled as an open ruled spiral notebook, with six colorful index tabs that pull out one at a time and letter-by-letter notes, plus optional illustrated detail pages with opposing page-content entrances. Use for vocabulary, character profiles, lesson steps, or colorful notebook summaries.
---

# 记事本抽拉标签（P0065）

Start from the exact approved [7-slide editable template](assets/template.pptx). [Reference: 豚胖胖的PPT P0065](https://xhslink.com/o/6zOkls2JoEm).

The lavender cloth cover, ivory ruled pages, dark center binding rings and six distinct colored tab freeforms are native editable shapes. The sample uses an English classroom theme with fictional characters and short discussion questions. The essential effect is that each tab begins behind the paper, slides outward, then its corresponding note types on. Detail pages pull out the selected tab followed by an opposing entrance of the left picture/name and right explanatory text.

## Customize

- In PowerPoint/WPS, edit the tab labels, note text and detail content; replace the circular photos without rebuilding the notebook. Keep each tab shape and label grouped under the paper, and keep the binding rings above the detail content.
- For a batch replacement, run `python scripts/replace_notebook.py config.json output.pptx` (requires Pillow and lxml). Config contains `items`, exactly six objects, with fields:
  - `tab`: compact tab label (about 8 Latin letters);
  - `overview`: three short English lines;
  - `name`, `role`: detail title and subtitle;
  - `details`: exactly nine short lines, with optional empty strings for unused lines;
  - `image`: path to a portrait/photo, relative to the config (optional; omit to keep the original).
- The script updates labels on all seven slides, all note text, profile text and supplied photos, and schedules overview animations according to new character counts. The selected image is cropped square for the editable circular frame. Keep each line short enough to fit its notebook page; the font in this sample is Caveat for a handwritten effect. If unavailable in the target viewer, install Caveat or use a locally available handwritten font, then inspect layout again.

## Recreate the animation

- 16:9; six tabs at x≈169 or 855 and three row centers per side. Tab groups start tucked under the paper (visible ends only). A native relative motion path moves the left three tabs −142 px and the right three +142 px over 0.7 s. The text label travels with its associated tab shape. Keep the final label outside the paper without moving any notebook geometry.
- After each movement, the corresponding editable note appears letter-by-letter (0.02 s per character). Use a single slideshow main sequence with automatic offsets, not six simultaneous entrances or video. Start the next tab only after the preceding letter sequence has had time to finish.
- Detail pages keep the other five tabs tucked. The selected tab moves first; then its left portrait/name group and right text group enter in opposite horizontal directions simultaneously, with native entrance animation. No page bitmap flattening or static snapshots as the only effect.
- Preserve existing shape IDs and timing targets during replacement. To test static endpoint layout, move a copy of the tab groups to their final positions; do not replace the real animated file with the static copy.
- In WPS/PowerPoint Slide Show, verify starting state, each of the six sequential reveals, final completeness, then a detail page. Structural XML and LibreOffice import recognized six motion paths and six by-letter iterations in the sample; actual WPS playback was not independently tested. The user accepted the delivered PPT.
