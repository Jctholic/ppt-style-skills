---
name: ppt-number-cutout-transition
description: 制作可编辑的照片镂空大数字 PPT 章节页。适合目录之后用章节编号过渡：同一张满版照片在数字内外对齐，数字内更亮，数字与双语标题分两拍从左飞入。
---

# 数字镂空章节页

**目录**（分章目录）

交付可编辑的章节页和静态预览。可从 [六页 16:9 模板](assets/number-cutout-template.pptx) 另存，按章节留用数字 1–6；示例标题可直接修改。

- 选一张偏右有主景、左侧能压暗的满版照片。叠一层从左黑到右透明的渐变，再把**同一张照片在完全相同的满版坐标**填入大数字。数字是自由形状，4、6 的内孔应保留；不要用白色数字或单独裁亮图。
- 标题摆在左侧暗部，保留可编辑文本框。放映进入本页即播放：大数字先从左飞入（0.48 秒），0.38 秒时中文标题和英文副题同时从左飞入（各 0.44 秒）。满版底图和黑色渐变不动；这是页内入场，不需要额外的平滑切换。
- 模板可用 `python scripts/number_cutout.py replace template.pptx result.pptx --slide 2 --photo photo.jpg` 换图。它一次换掉数字和底图共用的媒体，保留图形、文字与动效。先裁构图再换图，具体见 [制作与验收](references/build-and-qa.md)。
- 用 `python scripts/number_cutout.py check result.pptx` 检查原生结构，再渲染逐页核对终帧套合和文字，并在目标 PowerPoint 或 WPS 从头放映，核对数字先动、双语标题随后入场。静态预览和导入检查不能代替实播。

## 配图来源

仓库作者使用 AI 生成了数字窗口和背景中的概念图。版式参考[豚胖胖的 PPT，P0144](https://xhslink.com/o/uJb6KcEjIV)。
