---
name: ppt-editor-plane-person-popout
description: Recreate the editable native Morph effect of a person rising out of a tilted presentation-editor plane, with dark blurred scenery and independent title, explanation and gold tags. Use for 3D-style speaker, farmer, team leader or character introduction slides.
---

# 乡村振兴 · 人物立体站起

参考：[领导从 PPT 里面立起来了](https://xhslink.com/o/2EbEZCvvAZa)（感觉鹿 PPT）。适合人物介绍、主题汇报和课堂角色出场。

## 配图来源

模板备注将人物与田野标为 AI 生成素材。编辑器界面由脚本模拟，工具栏和缩略图只用于演示透视效果。

## 关键状态

16:9（1280×720）。两页、一次点击完成：
- 首状态：近似演示编辑器的正面画面，工具栏、缩略图及画布模拟真实编辑器；画布内背景是一张清晰的原始照片。人物必须是独立透明 PNG，放在画布照片上（中心 x≈812，底 y≈666，高≈462），保证首状态像一整张照片。
- 终状态：编辑器向画面下方退场，另一层梯形透视编辑器底图从下方进入，顶边 y≈471、底边延伸至画外。背景为同一人物与景色合成后高斯虚化、调暗的全幅照片。人物从原画布位置升高并放大（中心 x≈806、底 y≈705、高≈615），位于透视编辑器上层，底边可加少量同景前景遮挡。不要让人物随平面一起压扁，不要留下直切的矩形底边。
- 左侧标题、细横线、三行正文和三个金色胶囊标签在首状态位于画外，终状态移入。文字保持独立可编辑，与人物留出空白。
- 第 2 页原生 Morph/byObject，约 1.05 秒，单击推进。两页的对应图片及文字保留相同的 `!!` 名和 creationId。编辑器正面、透视平面作为两张独立图层分别退入和进入，避免逐页模拟造成卡顿；不是整页截图或内嵌视频。

## 复用模板

`assets/template.pptx` 为用户确认版的轻量化模板。示例人物与机构均为虚构。

```bash
pip install pillow numpy lxml
python scripts/customize.py --config task.json --output result.pptx
```

JSON 示例（图片路径相对配置文件）：

```json
{
  "title": "乡村振兴",
  "description": "发展特色产业，建设宜居乡村。\n凝聚各方智慧，改善民生福祉。\n携手绘就乡村新画卷。",
  "tags": ["特色产业", "宜居乡村", "共同发展"],
  "landscape": "field.jpg",
  "portrait": "person.png"
}
```

文字字段可独立省略。换人物和场景时需同时提供 `landscape` 和 `portrait`：脚本重新合成虚化背景、缩略图和透视编辑器层，匹配人物尺寸。主体需透明 PNG，完整头部、半身至大腿，宽高比建议 ≤0.7。可选 `foreground` 为透明 PNG，横向前景遮挡素材（用于融合人物底部）；默认从场景底部生成柔边遮挡。换图需可用中文字体（可选 `font` 文件路径，`font_index` 为 TTC 字体索引）。场景内容不适合底部前景时，请用贴合场景的透明素材。

## 验收

- 首状态仅有正常编辑器与原图，左侧说明不得在画内露出；人物底端落在原画布内。
- 终状态人物立于倾斜编辑器前，和清晰照片的前景自然衔接；左侧文字完整、不压人物。
- 两页人物图片保持同媒体和对象标识；检查实际放映时人物、平面和文字连续移动。不同 WPS 版本可能回退为淡入，不能只凭静态渲染或 XML 声称播放已测试。
