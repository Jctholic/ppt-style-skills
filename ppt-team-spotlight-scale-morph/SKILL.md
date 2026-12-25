---
name: ppt-team-spotlight-scale-morph
description: Make a four-member team introduction PPT with fixed soft window-light background, one portrait in full color enlarged at a time, other portraits shrinking to translucent grayscale, and profile text switching with native Morph.
---

# 团队人物 · 放大聚光轮播

参考：[PPT 团队人物介绍超酷排版](https://xhslink.com/o/Ra6GL0Y9nM)（感觉鹿PPT）。适合项目团队、教师团体、人物阵容、公司管理人员介绍。

教程演示了放大、聚光与灰度切换的配合。模板中的四位成员为 AI 生成的虚构人物，示例简历仅供排版使用。


## 关键版式与动效

16:9，布局基准 1280×720。背景使用干净的浅银灰窗影，自始至终固定。四张透明半身肖像横向排列，底部齐平 (y=720)，中心约 x=166、457、795、1107，四位成员均保持在画面内。

- 当前人物：全彩、约 620px 高，独立抠图置顶；其他人：约 348px 高，灰度且透明度约 64%（不透明度 36%）。
- 顶右团队标签固定；每个角色的职位、深蓝姓名、高亮底条、简介布置在空白处。前两人说明在人物右侧；后两人说明位于左上空白。简介建议 3–4 短行。
- 每页始终包含相同的四个原生图片对象，以 `!! MEMBER 0–3` 和相同 creationId 匹配人物；第 2–4 页设 0.85s Morph/byObject。上一位缩小并灰化、下一位同时放大恢复彩色，脚底/底部统一锚定，不可整页淡出代替。
- 只有当前人的说明入场。使用不匹配的独立资料组，Morph 会同步淡出旧组、呈现新组。避免所有人介绍同时出现或人物与文案错位。
- 灰度和透明可以通过原生图片颜色及透明度效果处理（OOXML `a:grayscl`、`a:alphaModFix amt="36000"`），确保共享媒体，不要多份全文截图。

## 快速复用

`assets/template.pptx` 为四页用户确认的原生动效模板，示例肖像和资料属于虚构人物。文字/图片独立可编辑。脚本支持一键换四位人物的图、名、职务、简介，也可换固定背景、标签：

```bash
pip install pillow lxml
python scripts/customize.py --config team.json --output team.pptx
```

示例 JSON（图片相对配置文件）：

```json
{
  "tag": "团队介绍",
  "background": "window-light.jpg",
  "members": [
    {"name":"成员一","role":"项目总监","description":"负责项目规划。\n协调资源和进度。","portrait":"member1.png"},
    {"name":"成员二","role":"销售总监","description":"负责客户与销售。","portrait":"member2.png"},
    {"name":"成员三","role":"人事总监","description":"负责人才发展。","portrait":"member3.png"},
    {"name":"成员四","role":"技术总监","description":"负责技术与研发。","portrait":"member4.png"}
  ]
}
```

各字段可省略，保留相应模板内容；成员数量必须恰好四个。使用真实透明 PNG，建议头部完整、半身至大腿，纵向宽高比 ≤0.7，同一人物跨页使用相同媒体及名字。脚本等比调整图片、对齐底边，极宽人物可能需要更窄裁切或手工调整。长介绍应检查是否溢出。

## 手工制作

1. 抠出人物，放到同一浅灰背景前，统一底部基线；在首状态仅放大并恢复第一位彩色，其余三位灰化、降低不透明度。
2. 添加第一位资料和固定右上标签；复制四页，使每页只突出对应人物并替换资料组，人物尺寸、色彩和透明度变化，不改对象身份。
3. 确认当前人物和简介无互相遮挡；在第 2–4 页添加原生平滑切换 0.85s，单击推进。

## 验收

检查 4 页每一页均仅 1 位彩色人物、剩余 3 位均灰化、当前资料不覆盖肖像；人物脚底基线和背景不动。实际播放确认缩小/放大并与文字同步，不能只检查静态对象或 XML。WPS 版本不支持 Morph 时可能回退淡入，应如实说明。
