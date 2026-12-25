---
name: ppt-rotating-quadrant-morph
description: >-
  Create an editable PowerPoint character or team introduction modeled on the
  rotating quadrant tutorial (人物轮盘). Four fixed portraits are revealed in
  clockwise order by a 270-degree mask using PowerPoint Morph (平滑).
---
# 人物轮盘｜缺角圆旋转介绍

**内容展示**

适合四位人物或四个对象依次亮相。交付 4 页宽屏 PPTX，每页一位人物，切换时同一个缺角圆顺时针转 90°。用用户提供或授权使用的图片、姓名和介绍替换示例题材。

## 在 PowerPoint 中搭建

1. 新建 16:9 空白页，把四张照片各裁成 16:9，排成铺满全页的 2×2 拼图。四张图的内角在页面中心相接。按亮相顺序把照片放在右上、右下、左下、左上。四张图在四页始终保持位置和方向不变。
2. 插入「不完整圆」，填充纯色并取消轮廓。将圆心和页面中心对齐，把未填充的 90° 缺口对准右上角。圆的直径至少等于页面对角线，以保证转动时画布边缘仍由形状覆盖。以 1280×720 画布为例，可用直径 1568、左上角 (-144, -424) 的形状。
3. 在蒙版上放人物姓名、可选英文名、细分隔线和简短介绍。前两页文字放左侧，后两页放右侧，并给中心徽章留出空间。把圆形徽章置于最上层，圆心与蒙版重合。参考直径为页面高度的 21%。
4. 复制整页三次。四页的蒙版角度依次设为 0°、90°、180°、270°，露图位置依次为右上、右下、左下、左上。逐页替换文字和蒙版填色，可让圆心徽章同步转动。全程保留相同的四张底图和图层顺序。示例依次用灰棕、深蓝灰、深褐、酒红。
5. 在第 2–4 页设置「切换 → 平滑 → 对象」，持续 2.00 秒，单击换片。第 1 页直接显示。若相邻页的元素从其他文件重建，用「选择窗格」给需要匹配的对象设置跨页相同、页内唯一的 `!!` 名称，例如 `!!quadrant-mask`。需要独立淡出和出现的不同人物文字可各用独立名称。

## 程序化生成 PPTX

- 用可编辑的原生 `pie` 形状实现蒙版。DrawingML 中令 `adj1 = 0`、`adj2 = 16200000`，旋转通过同一形状的 `a:xfrm/@rot` 实现。四页旋转值为 0、5400000、10800000、16200000，单位为 1/60000 度。图片和介绍分别保留为独立图片对象和文本框。
- 给四张照片、蒙版和徽章设定一致的跨页对象名。使用 `!!` 名称时写到对象的 `p:cNvPr/@name`，并让照片在各页保持同一位置。照片上层是蒙版，再上层是文字和徽章。
- 导出库若缺少 Morph 接口，可在第 2–4 页的 XML 中将 `mc:AlternateContent` 放在 `p:cSld` 和可选的 `p:clrMapOvr` 之后、计时节点之前。用 `mc:Choice Requires="p159"` 包含 `<p:transition advClick="1" spd="slow" p14:dur="2000"><p159:morph option="byObject"/></p:transition>`，在 `mc:Fallback` 放普通淡入淡出。声明 `p159` 为 `http://schemas.microsoft.com/office/powerpoint/2015/09/main`，`p14` 为 `http://schemas.microsoft.com/office/powerpoint/2010/main`。修改完成后读取最终文件检查三个 Morph，并保留包内其余部件和关系。

## 验收

- 从最终 PPTX 渲染四页，确认每页只露出正确象限，拼图无缝，文字完整，徽章居中，且照片可单独替换。蒙版超出画布是旋转所需的设计。
- 在支持 Morph 的桌面 PowerPoint 中从第 1 页连续放映到第 4 页。检查三次切换都围绕页面中心顺时针转动、照片静止、文字进入正确。只有静态渲染时，交付时注明实际转场尚未放映验证。

例如介绍四人考察队时，可依次展示向导、地图绘制员、植物观察员和摄影师，中心放自制队徽。

## 参考来源

本例的参数见仓库[制作记录 #1](https://github.com/Jctholic/ppt-style-skills/pull/1)。原演示的作者和发布链接待补。
