---
name: ppt-stage-spotlight-character-carousel
description: Make a six-character stage spotlight carousel with a fixed red velvet theater stage and soft light ellipse, characters sliding right from a dark queue, enlarging and becoming brightly lit, and editable profile text changing through native Morph.
---

# 舞台聚光灯 · 人物轮播

参考：[PPT 高级的聚光灯效果](https://xhslink.com/o/AFcIsYeNNxb)（感觉鹿 PPT）。适合团队成员、影视角色、历史人物逐一登场介绍。

## 关键版式与动效

- 16:9（1280×720）。红色幕布固定，左侧暗、右侧红色梯形聚光束；舞台光圈是原生椭圆（约 x725、y635、w510、h44，柔边）。
- 六位透明全身人物等底线排列。当前主角在右侧光圈内（中心 x≈980，底 y655、高548），等待出场的角色在左侧（底 y662、高278），每位间隔约175。左侧人物使用原生图片亮度降低，不能用可见幕布穿过身体的透明度替代。左侧最外人物可有意部分出画，已介绍角色从右侧退场。
- 所有人物始终保留统一 `!! Character 0–5` 名称及 creationId，第 2–6 页原生 Morph/byObject 1 秒。每次单击后所有候场人物向右移，下一位同时放大、变亮并进入固定聚光圈，前一个从右边退场。不要把舞台、光圈或文字同整页一起推入。
- 当前姓名和简介独立文本框，不匹配上一页的文字对象，使旧文字淡出、新文字进入。左上大标题、下方两行简介；右上金色名称固定。
- 亮度效果用 `a:lum bright="-35000" contrast="0"`，当前人物不设该效果；避免生成大量中间页导致放映卡顿。

## 快速复用

`assets/template.pptx` 是用户确认的六页原生动画轻量模板，示例角色为 AI 生成的神话/动画造型示意，不是电影剧照。运行：

```bash
pip install pillow lxml
python scripts/customize.py --config characters.json --output stage.pptx
```

JSON 示例：
```json
{
  "mark": "人物",
  "subtitle": "角色图鉴",
  "background": "curtain.jpg",
  "members": [
    {"name":"第一位","description":"第一行介绍。\n第二行介绍。","portrait":"a.png"},
    {"name":"第二位","portrait":"b.png"},
    {"name":"第三位","portrait":"c.png"},
    {"name":"第四位","portrait":"d.png"},
    {"name":"第五位","portrait":"e.png"},
    {"name":"第六位","portrait":"f.png"}
  ]
}
```

六位成员固定顺序；省略字段保留模板内容。透明 PNG 需完整头脚，宽高比建议≤0.75；图片相对配置文件。替换脚本保留人物锚点、比例和动画身份。可换暗色舞台背景，保留独立光束及光圈；长文字请人工检查。

## 验收

核对 6 页各有且仅有 1 位全亮角色，其他角色缩小变暗并沿队列移动；光圈不动、名字与人物同步。逐页检查图片比例与文字溢出，实际放映确认过渡。WPS 不支持 Morph 的版本可能降级为淡入，不要声明未实际测试的播放结果。
