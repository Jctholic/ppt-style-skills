# PPT Muse · Five ways to plan a talk

[English home](../../README.en.md) · [中文首页](../../README.md) · [Planner](../../ppt-muse/SKILL.md) · [Input guide](../../ppt-muse/references/brief.md)

These fictional briefs include the speaker's goal, source descriptions, time budget and delivery constraints. Each storyboard shows the audience question, selected treatment, speaker cue, alternatives and clock. The asset descriptions in these exercises are assumptions for planning. No customer data or team photos are supplied.

| Scenario | Brief and storyboard | Time | Slides | What the plan protects |
| --- | --- | --- | --- | --- |
| Startup Pitch Deck | [Input](../../ppt-muse/examples/startup-pitch.json) · [A second life for field sensors](startup-pitch.md) | 7 min | 13 | Three modules and four people get separate sequences. The pilot evidence stays visible. |
| SaaS Product Demo | [Input](../../ppt-muse/examples/saas-demo.json) · [Resolve a delivery exception](saas-demo.md) | 5 min | 9 | Four details each return to slide 3. Add a path from 3 to 8 before assembly. |
| TED-style Talk | [Input](../../ppt-muse/examples/ted-talk.json) · [When color needs a name](ted-talk.md) · [Editable PowerPoint](color-talk.pptx) | 5 min | 6 | A single reveal supports an audience choice. The following slides test a label in gold and white. |
| Academic Presentation | [Input](../../ppt-muse/examples/academic.json) · [How often did the river gauge report?](academic.md) | 12 min | 6 | Keep denominators visible. Reserve a section for what a single gauge cannot establish. |
| Executive Report | [Input](../../ppt-muse/examples/executive.json) · [Approve one more service shift?](executive.md) | 6 min | 5 | Lead with the decision. Retain the source currency and end with the review owner and date. |

## Run the planner

Use Python 3.9 or later from the repository root. Choose an empty output directory.

```sh
python3 ppt-muse/scripts/plan.py search "timeline"
python3 ppt-muse/scripts/plan.py plan ppt-muse/examples/saas-demo.json demo-plan
python3 ppt-muse/scripts/plan.py check ppt-muse/examples/saas-demo.json demo-plan
```

Try changing the demo's mode to `static` in a copy. The same task now occupies five slides, with one numbered overview in place of five interactive slides. The handout preserves the result and the sandbox exercise. For Chinese output use `language` set to `zh` and supply Chinese headlines, cues and source descriptions.

## Generate the color talk

In the complete repository the following commands reproduce the editable talk. They read the two sibling skills and a [visual recipe](color-talk.json). No external artwork or tutorial file is loaded. On slide 1 take a vote, advance once to open the fan and compare the two answers. Slides 4 and 5 demonstrate the same instruction with and without gold lettering. Speaker notes include cues, timing, sources and the reference for the fan mechanism.

```sh
python3 ppt-muse/scripts/plan.py plan ppt-muse/examples/ted-talk.json talk-plan
python3 tools/compose_muse_talk.py ppt-muse/examples/ted-talk.json talk-plan examples/muse/color-talk.json talk.pptx
```

The composer accepts a two-slide color fan followed by short, editable message pages, with one or two directly labeled colors per page. It rejects incomplete or edited plans and unsupported sequences. Inspect line lengths and contrast after changes. The example was rendered and checked structurally. Test the transition on the intended player before delivery.

## 使用说明

这是五套虚构的英文演示规划样例，配有一份可生成的六页英文演讲。把整份仓库交给 AI 时，指定使用 `$ppt-muse`，附上内容、受众、目标、时长和放映条件即可。也可以单独使用 `ppt-muse` 目录做规划。单独目录包含索引和规则，实际调用已有模板需完整仓库或对应技能。

规划器区分段落数量和实际页数。把软件演示样例的 `mode` 改为 `static` 后，方案从九页缩减为五页，四处操作变成同一张编号总览图。时间预算仍为五分钟。发布案例前要另查图片来源、字体、教程参考和具体分享范围。

## Maintenance

Run these commands after changing a catalog, route or example. Rebuild the catalog with `python3 tools/build_muse_catalog.py` after reviewing both language tables. A new automatic selection needs an entry in `routes.json`, verified inputs, a fallback, a test with compatible material and a test of its rejection conditions. Do not infer the purpose of an adapter from its filename.

```sh
python3 tools/build_muse_catalog.py --check
python3 -B -m unittest discover -s ppt-muse/tests
python3 -B -m unittest discover -s tools/tests
python3 tools/check_media.py
```
