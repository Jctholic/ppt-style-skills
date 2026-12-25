# Editing the English examples

[English overview with animations](../../README.en.md) · [All 170 designs](../../docs/skills.en.md) · [中文首页](../../README.md)

The pictures on this page are stills. Each PPTX contains editable text and native effects. Save a copy before editing. Start the slide show from the first slide to test the sequence. The samples use AI-generated illustrations, and the deck notes preserve the available tutorial references.

## Launch review

[![Launch review with four topics visible](./previews/launch-review.jpg)](./launch-review.pptx)

[Editable PPTX](./launch-review.pptx) · [Motion preview](./previews/launch-review.gif) · [Original skill](../../ppt-blue-orange-slide-agenda/SKILL.md)

**For a product manager running a cross-market review.** Click four times to reveal the agenda. Each number slides across its blue track as the topic appears. All four items remain visible at the end.

Edit the slide title and market names, then replace the four topics. Keep each topic short enough to fit on one line. The editor can show the labels before the numbers have moved. Check the right edge of each label in slide show mode.

**Prompt to try**

> Adapt this slide for a launch review with our teams in Brazil and Spain. Use the headings Reach, Retention, Feedback and Owners. Keep one click per topic. In the speaker notes, ask for one example from each team.

**Optional script.** With Python 3 and lxml installed, run the following command from the repository root. It uses the original skill template and the supplied English text. The English PPTX above also adjusts fonts, text sizes and speaker notes.

```sh
python3 ppt-blue-orange-slide-agenda/scripts/adapt.py examples/en/launch-review.json my-review.pptx
```

[Edit the sample JSON](./launch-review.json) to change the title, subtitle or topic labels. Choose a new output filename for each run.

## Forest detectives

[![Pip holds binoculars while the class considers how the guide can see a distant river.](./previews/forest-detectives.jpg)](./forest-detectives.pptx)

[Editable PPTX](./forest-detectives.pptx) · [Motion preview](./previews/forest-detectives.gif) · [Original skill](../../ppt-team-spotlight-morph/SKILL.md)

**For an English teacher leading a picture discussion.** Pause at each of the five characters. Ask students to point to a clue before answering the question. Use the speaker notes for sample answers. Accept regional vocabulary such as *wrench* and *spanner*.

To adapt the slides, edit each question and its matching note together. If you replace the picture, use the same crop on all five slides. In the Selection Pane, move `!! Spotlight mask` horizontally to frame each subject. Leave `!! Forest crew` in place. Keep the object names consistent across slides so Morph can match them. A viewer without Morph may use a fade.

**Prompt to try**

> Turn this activity into a lesson on tools and jobs for beginner English learners. Give each character one short question. Put the answer and one follow-up question in the speaker notes. Keep the group photo fixed.

## Matchday lineup

[![One fictional player is lit while four teammates remain in the background.](./previews/matchday-lineup.jpg)](./matchday-lineup.pptx)

[Editable PPTX](./matchday-lineup.pptx) · [Motion preview](./previews/matchday-lineup.gif) · [Original skill](../../ppt-player-spotlight-fade/SKILL.md)

**For a sports club introducing five players.** The opening slide starts dark. The five profiles follow automatically when slide timings are enabled. Each crossfade lasts about half a second. The last slide holds.

Edit player names and figures on slides 2 through 6. The featured positions, counted from the left, are 3, 2, 4, 1 and 5. If you replace a portrait, keep both its bright and dim versions aligned. Update the picture description, example label and speaker notes to reflect the new source.

**Prompt to try**

> Introduce five volunteers at our international tournament. Replace the three statistics with each volunteer’s role, language and assigned venue. Use the details I supply. Flag missing information and check that every label fits before export.

**Optional script.** Run these commands from the repository root with Python 3. The first checks the existing deck. The second requires Pillow and a transparent portrait named `portrait.png`. It changes the portrait in the center slot, leaving the editable text for you to update.

```sh
python3 ppt-player-spotlight-fade/scripts/spotlight.py check examples/en/matchday-lineup.pptx
python3 ppt-player-spotlight-fade/scripts/spotlight.py replace examples/en/matchday-lineup.pptx my-lineup.pptx --slot 3 --photo portrait.png
```
