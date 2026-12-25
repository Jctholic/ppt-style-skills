---
name: ppt-isometric-photo-conveyor
description: Create or adapt an editable PowerPoint photo wall with three parallel isometric lanes, opposite diagonal motion in the middle lane, and a smooth reverse at the end.
---

# 三维斜向照片墙

用于在一页展示一批照片。照片做成等距浮板，沿三条平行斜道运行；上、下两排向右下，中排向左上。画面左下标题固定。与整墙一次性飞入的 `ppt-curved-photo-wall-fly-in` 不同，本效果的重点是三排反向移动和原路返回。

## 配图来源

据模板备注，三排照片浮板使用生成的示意图。替换 30 个图片位时，使用自己拍摄或获准分发的照片。

## 改用自己的照片

- 复制 [可编辑模板](assets/scenic-photo-conveyor.pptx)。展开选择窗格中的三个轨道组，用「更改图片」逐个替换其中的照片，保留组对象和原始图片边界，不要打散后重新组合。旅行照片为示意素材。
- 有普通照片时，先运行 `python3 scripts/make_plate.py input.jpg output.png`（需要 Pillow），再替换。脚本生成同尺寸、同方向的透明浮板 PNG；直接换成未变形的横图会丢掉透视、厚度和阴影。标题是独立文字。
- 进入放映即开始，单程 10 秒，自动原路返回一次。照片版不是循环视频，也不会自动换页。

## 重建路径

1. 保持三排透视方向一致，排内按同一斜率等距摆放，给照片间留白。每排的对象包括画布外待入场的照片；预先检查运动起点和折返点，避免滑动时露出队尾空白。
2. 每排编为一组，只给三个组添加路径，不给单张图和标题加动画。使用同一开始时间和时长，平滑开始、结束均为零，打开「自动翻转」。以 1280×720 模板为例，上下两排位移约 (+620, +353)，中排取反；如改卡片斜率，路径随排内斜率调整。
3. 若直接修改 Open XML，三个路径放在普通 `p:timing` 下，使用 `p:animMotion` 和相对画布位移；`p:cBhvr` 的 `p:cTn` 设 `dur="10000"`、`accel="0"`、`decel="0"`、`autoRev="1"`。须分别指向实际的轨道组 ID。

运行 `python3 scripts/check_template.py assets/scenic-photo-conveyor.pptx` 检查图片能否独立替换、三条轨道的方向与返程设置。文件检查不能替代 WPS 或 PowerPoint 放映。

参考：[豚胖胖的PPT · 三维图片滚动](https://xhslink.com/o/2Vbz4Ocyz1U)。
