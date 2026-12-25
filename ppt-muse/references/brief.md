# Planning a presentation · 整套规划输入说明

用户可以直接给文字或文件。AI 根据材料整理下方字段，再运行脚本。脚本负责预算和条件判断，语义理解、资料核对和实际放映检查由使用它的 AI 或制作者完成。

The assistant translates the user's request into a UTF-8 JSON object. The planner runs offline with the Python standard library. Select the matching sample as a starting point, replace all sample facts, and remove the `example` flag when using real material.

| Speaking task | Sample input | First planning decision |
| --- | --- | --- |
| Startup Pitch Deck | [startup-pitch](../examples/startup-pitch.json) | Separate observations from the proposed business model. |
| SaaS Product Demo | [saas-demo](../examples/saas-demo.json) | Map each action to something the viewer can verify. |
| TED-style Talk | [ted-talk](../examples/ted-talk.json) | Pick one question the closing can answer. |
| Academic Presentation | [academic](../examples/academic.json) | Reserve time to state the limits of inference. |
| Executive Report | [executive](../examples/executive.json) | Identify the decision maker and follow-up date. |

## Minimum input · 最小输入

```json
{
  "scenario": "academic",
  "language": "zh",
  "topic": "水位计记录完整性",
  "audience": "评估观测方案的研究人员",
  "goal": "区分上报率与降雨变化",
  "seconds": 480,
  "mode": "static"
}
```

这份输入会得到六个带待补问题的段落，未提供的研究结果保持空白。补齐材料后重新计算。示例均为虚构，素材特征用于演练选型，未提供真实客户、照片或研究数据。

## Deck settings

| Field | Meaning |
| --- | --- |
| `scenario` | One of the five sample file stems. The [profiles](scenarios.json) define section IDs, weights and bilingual questions. |
| `topic`, `audience`, `goal`, `seconds` | Required. Preserve the user's words and total time for the planned material. Allocate Q&A separately if requested. |
| `language`, `audience_type` | Use `en` or `zh` for planner labels. Write the brief in that language first. Select `decision`, `practitioner`, `expert`, `general` or `learner` to override the scenario default. |
| `mode`, `allow_morph` | `linear` allows next-slide clicks, `interactive` also allows internal links, `static` removes effects. Morph needs an explicit true value. Defaults are linear and false. |
| `max_slides`, `motion_budget` | Hard ceilings. Default physical maximum is section count plus eight. Default effect limit is one for decision makers and experts, two for others. A multi-slide effect counts as one block. |
| `order` | Optional list of unique section IDs in speaking order. Include all supplied sections. Give custom sections a `question`. If a page limit is too tight, combine related points explicitly and carry their references forward. |
| `design`, `sources`, `sections` | A shared design direction, an object mapping source IDs to descriptions and an object keyed by section ID. Keep entries short. Quote sensitive material only as needed. |

## Sections · 段落

Supply `headline`, `takeaway`, `refs` (an array of source IDs) and a speaker `cue`. Missing claims or references suppress effects and produce a gap list. Unresolved IDs are rejected. Optional `question`, integer `weight` (1–1000), `priority` (0–3, default 1) and `prefer` (a reviewed skill matching the intent) let the assistant adapt the generic structure. All source descriptions and supplied measurements are declarations. The script does not read or authenticate assets.

| Intent | Required facts for a specialized candidate |
| --- | --- |
| `message`, `evidence`, `compare` | Use a basic layout. Keep numeric evidence visible. |
| `fan` | A color reveal serves the point. Requires Morph. |
| `agenda` | Four items or five clickable sections. Five tabs need manual body edits. |
| `inspect` | Four items, one image, `image_type` of `jpeg-16:9` and `aligned` true only after verifying all four fixed anchors. Requires links and Morph. |
| `products` | Three or four items with the same number of transparent PNG `cutouts`. Three columns need manual edits. |
| `team` | Four cutout `portraits`, six `full_body` images, or five people in one `horizontal` photo. The camera path needs five measured `focus_points`. Supply `items` in all cases. |
| `timeline` | Five items with five images or eight short dated items. The dial additionally requires eight strictly increasing four-digit integer `years` and `panorama` true. During adaptation provide three concise lines per year. |
| `quarters` | `metric` revenue, `unit` CNY_10k and `series` with consecutive previous_year and current_year plus previous and current arrays of four nonnegative quarterly amounts. Check all translated labels and KPI conversions. |
| `progress` | Five integer `values` from 0 to 99 and five explicit `denominators` as descriptions. A value of 100 disqualifies the rolling counter. Keep the original value visible in the fallback. |

Count fields accept an integer or a list of nonempty text labels. Use labels for traceability. The groups of five percentages and eight years use actual numbers. Preserve detailed data in the referenced material. Never round values, crop a participant, invent a date or change currency to qualify.

## Selection and handoff · 选择与交付

The planner distributes integer seconds by section weight with largest remainders. Minimum effect times and scoring weights are adjustable planning heuristics. It first excludes mismatched inputs and delivery constraints. Each remaining candidate scores 20 plus 10 for audience affinity, 20 for an explicit preference, 15 per priority level and up to 5 for time available. Dynamic programming maximizes total score under the page and effect limits. A basic page costs one slide and no effect. Equal scores favor fewer physical slides.

`plan.json` preserves the supplied evidence IDs, timing, reasons, fallback, rejected candidates and global page numbers. Each `flow` lists the entry, next block, required internal links and exits still to create. `storyboard.md` is the reading copy. `generator` builds from parameters, `adapter` changes a template, `partial` needs additional manual edits and `manual` uses layout guidance. A plan executes none of these methods.

页码按真实幻灯片计数。将第 3 至 7 页设为四热点总览时，必须核对四次进入和四次返回，并在第 3 页补到第 8 页的出口。脚本检查计划文件与当前输入是否一致，无法验证事实、素材授权、实际文字容量或播放器表现。
