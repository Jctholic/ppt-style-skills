---
name: ppt-diagonal-triple-panel-morph
description: Create a cinematic Chinese-style diagonal triple-panel presentation with an opening title sheet collapsing to reveal a central explanation and slanted illustration, then title and picture switching sides through native Morph.
---

# 国风斜切 · 极限平滑换位

参考：[PPT 极限切换动画](https://xhslink.com/o/84Kc2VTarya)（感觉鹿PPT）。适用国风文化、章节过渡、图文展示以及有两个主题配色的内容页。

教程演示了斜切画面的跨页换位。示例服饰为生成插画。讲解具体文物时，请用有馆藏出处的图片。


## 结构和动效

16:9，1280×720 基准。三块原生平行四边形使用同一斜率：上端相对下端右移 170px，形状之间斜边精准衔接。背景白色，题板深色，说明板米白，插画为真实斜切裁剪，不用矩形遮盖整页。

| 状态 | 标题板 x/宽 | 说明板 x/宽 | 插画板 x/宽 |
| --- | --- | --- | --- |
| 封面红色 | -200/1660 | 1480/730 | 2200/650 |
| 红色图文 | -365/805 | 270/730 | 830/650 |
| 绿色图文 | 800/750 | 245/725 | -330/745 |

所有面板 y=0、高度 720。x 是形状包围框左边而非斜边上端。图层从底至顶为插画板、中央说明板及其文字、题板及标题。右图/左图中的人物需落在真正可见区域，不被斜边遮住脸。中央两组标题使用细双线边框，正文 3–4 行错落布置。标题由四个可编辑的错落大字、小印章、英文三行构成。

- 初始全幅题板居中，图文两板在右侧画外。
- 首次转场深红题板收窄向左，米白说明与红色插画从右进入。
- 第二次转场题板向右、插画板向左交换位置，题板换为深绿，文字同步切换。中段出现三板交叉与两侧白色空间是设计本身，不要强行填满中间状态。
- 用第 2、3 页 1.0 秒原生 Morph/byObject，保留 `!! Title parallelogram`、`!! Central explanation panel` 和 `!! ILLUSTRATION PANEL` 的相同名称及 creationId。题板与文字、中央板与文案分别成组，不能让文案脱离板块运动。三块斜切形状仍可在 PPT 内独立编辑。

## 模板与替换脚本

`assets/template.pptx` 为用户确认的 3 页原生模板（原创汉服风格插图）。使用 Python 3 + Pillow、lxml 可更换两章文字、插图和色彩：

```bash
pip install pillow lxml
python scripts/customize.py --config chapters.json --output diagonal.pptx
```

JSON 顶层 `chapters` 为恰好两组；任意字段可省略保留原模板。示例：

```json
{
  "chapters": [
    {"title":"何为汉服","seal":"传承","english":"Traditional\nHan Chinese\nClothing","panel_color":"#8B2818","paper_color":"#F3E0C5","accent":"#9B3D2C","image":"red.jpg","sections":[{"heading":"正本溯源","body":"第一行。\n第二行。\n第三行。"},{"heading":"形制为骨","body":"简短说明。"}]},
    {"title":"核心形制","panel_color":"#495749","accent":"#435549","image":"jade.jpg","sections":[{"heading":"文脉为魂","body":"第一行。\n第二行。"},{"heading":"古今承续","body":"简短说明。"}]}
  ]
}
```

题名最多四个字符（保留错落位置），印章最多两个字。英文与正文各预留三行；行数和长度过多应重新排版。图片使用竖版 3:4 左/右侧留出足够空间的插画，路径相对配置文件。脚本复制首章图片及文字到开篇封面和红色图文页，共享素材，保留斜切几何与原生动效。

## 手工制作

绘制三块同倾斜角的平行四边形，图片填充到原生斜切形状，保持独立画面。先完成三个终态，复制并改变面板位置/宽度，不重新创建匹配对象。实机检查封面展开、第二页到第三页的反向交叉、彩色面板及资料变化。若 PPT 播放器不兼容 Morph，可能只有淡入 fallback；静态渲染和 XML 只能确认结构，不能代替实际 WPS 放映。
