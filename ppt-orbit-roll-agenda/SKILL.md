---
name: ppt-orbit-roll-agenda
description: Create or adapt a four-part PowerPoint agenda with an off-edge quarter-turn wheel, a fixed dotted arc, and vertically scrolling chapter pills on a white background using Morph.
---

# 轨道滚动目录｜P0128

用于在四个章节之间翻页，让左侧转盘每次逆时针转 90°，右侧章节条同步往上滚一格。当前章在画面中线加深蓝色，上一章、下一章在上下两侧用浅蓝色。需要大幅照片背景与亮窗时，改用 `ppt-rotating-ring-agenda`。

## 使用模板

1. 复制 [可编辑模板](assets/orbit-roll-agenda.pptx)。四页各停在一个章节，从第 1 页放映，单击一次推进一章，不设自动播放。
2. 同一章节的文字在四页中保持一致；有些条目在画布外候场，可以从选择窗格找到。保留对应对象的 `!!` 名称，不要删除后重新插入同名内容。转盘中的 PART 标签与右侧编号应一一对应。
3. 调整颜色时，保留中线深色、上下浅色的对比；固定圆轨、轴心竖排「目录」和白底不随转盘转动。

## 重建动效

- 16:9 画布。以模板 1280×720 为例，圆心约在 (-28, 360)，外圈半径约 279，内圈约 141。环形分四个有窄缝的扇区，各有外伸尖角和一个切向 PART 标签。四个扇区和标签统一编组，以真正的圆心为旋转中心，不要把轴心文字编入。
- 转盘外另放一条固定细圆弧。各目录条带一个在圆弧附近的对应圆点。下一页时同一条目的圆点和文字条一起上移约 204 px；到中线时两者变深蓝，条略向右。上一行继续带着原文退场，不能在原位直接换字。
- 复制页面再改位置，或在程序化生成时保持唯一且跨页一致的对象名称及创建 ID。第 2–4 页使用「平滑 → 对象」。模板每步约 1.05 秒；没有平滑的播放软件只会使用淡化后备，不应称为滚动动效。

## 检查

`python3 scripts/check_template.py assets/orbit-roll-agenda.pptx` 检查模板的四个停点、三次平滑、每次逆时针 90° 与目录条上移。适配后另外放映检查：轮心不偏、编号与中线标题一致、相邻标题一起移动、无平滑时明确告知播放限制。

动效参考：[豚胖胖的PPT · P0128](https://xhslink.com/o/7ItP4TMyI8E)。
