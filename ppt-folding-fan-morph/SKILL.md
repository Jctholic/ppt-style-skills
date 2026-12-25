---
name: ppt-folding-fan-morph
description: 用参数生成两页可编辑的 PowerPoint 折扇，支持扇片数量、角度、方向、配色、图片与时长。适用于共轴展开、图案显现和色彩教学。需要单页双扇时选原生旋转方案。
---

# 同轴折扇展开

[English instructions](references/parameters.en.md) · [实现与来源记录](technical-package.json)

当讲者需要在单击时从一片颜色展开整个色谱，或逐步展示一张连续画面时，使用这个技能。默认生成两页原生对象。第 1 页合拢，第 2 页按对象平滑展开。插入长演示时请将两页一起移动，静态讲义只保留展开状态。

## 按内容选参数

1. 先确定听众在展开后要观察什么。色彩课可用分段色谱，展览开场可用一张有来源记录的横图。用户没有提供图片时，默认用纯色扇片。
2. 从 [英文色彩课](presets/afterglow.json) 或 [中文海岸观察课](presets/tide.json) 复制一份 JSON，按讲述节奏和内容另定标题、颜色、方向与时长。无需下载参考视频或旧课件。
3. 在此技能目录运行以下命令。纯色模式只使用 Python 3.9 及以上版本的标准库，输出路径必须是新文件。

```sh
python3 scripts/fan.py build presets/afterglow.json color.pptx
python3 scripts/fan.py check presets/afterglow.json color.pptx
python3 scripts/fan.py build presets/tide.json tide.pptx
python3 -B -m unittest discover -s tests -v
```

| 参数 | 含义与边界 |
| --- | --- |
| `leaves` | 3 至 32 的整数。扇片越多，单片越窄。 |
| `spread_deg` | 展开后的总角度，45° 至 180°，可用小数。 |
| `direction` | `clockwise` 从左向右展开，`counterclockwise` 从右向左展开。 |
| `duration_ms` | 300 至 8000 的整数，单位毫秒。用于第 2 页的平滑切换。 |
| `palette` | 1 至 32 个六位十六进制颜色，不带井号。按色标顺序插值，最后一色也用于眉题。 |
| `background`、`foreground` | 页面底色和标题颜色。确保投影时文字和扇骨清晰。 |
| `kicker`、`title`、`subtitle` | 眉题和副标题各一行。标题用一至两个字符串组成的数组。 |
| `image`、`credit` | 可选的本地 PNG 或 JPEG 路径和来源说明。相对路径从 JSON 所在目录算起。用图时需 Pillow，填写来源后再生成。 |

使用图片时，保留其余设置，在 JSON 中加入这两个字段。请把示例值换成实际文件和真实来源，确认允许的用途。

```json
{
  "image": "coast.jpg",
  "credit": "摄影者、原始出处、使用依据和裁切说明"
}
```

图像模式居中裁切并嵌入一份扇面填充，所有扇片共用它。原图会有部分区域被裁掉。署名写入两页的演讲者备注。备注随文件分发，请勿填入私人路径、合同或敏感信息。

## 验收与兼容

每片共用同一正方形边框，展开角度间隔为总角度除以片数。第 i 片合拢时旋转量等于固定片序号减去 i，再乘以间隔。展开状态全部归零。两页间保留对象名称、形状 ID、几何和填充。

- `check` 严格核对生成器的原始输出与配置，适合在编辑前运行。它不判断图像授权或图像内容。经演示软件另存后，内部结构可能改变。
- 检查合拢、中间、展开三帧，特别留意接缝、标题宽度和轴心。用实际目标软件放映，记录软件版本、方向、节奏与停留状态。只出现淡化时，说明当前环境使用了备用效果。
- 完整仓库还保留旧荷塘示例的 `scripts/fan_template.py` 和 `references/geometry-and-qa.md`。它们用于维护旧文件，独立技术包不包含旧模板、预览或插画。

## 参考与制作记录

展开机制参考[豚胖胖的 PPT，P0146](https://xhslink.com/o/4ww7O1HLZDg)。新示例围绕色彩观察另定构图、文字、顺序和时长。旧荷塘与白鹤插画由仓库作者使用 AI 生成。引用教程用于说明灵感来源，技术包的文件清单、AI 参与和未核实事项见制作记录。
