---
name: ppt-grid-transparency-table
description: >-
  Use when the user wants a PPT slide where a 7x7 table of white cells with
  varied transparency dissolves a photo into a white text area, including the 盛夏始 and 秋林揽闲意 layouts.
---
# 盛夏始与秋林揽闲意｜七乘七渐变方格

**内容展示**
Reference build: /workspace/tut19/w/s13.py.
1. Photo covers the right ~2/3, full height.
2. 7x7 table over it, style removed, equal cells, 1.5pt white borders.
3. Cell fills white with alpha = 100 - transparency: 0% cells merge into the white left area to form a ragged edge, 20-45% cells veil, rest fully transparent.
4. Left side: sun shape (MSO_SHAPE enum), italic English line, calligraphy title PNGs, dry-brush banner with 24pt white text, 24pt body.

## 秋林揽闲意案例

1. 在 16:9 白底上把原比例照片贴顶、贴底放在右侧，裁切超出画布的部分。让花瓶和茶壶仍位于清晰可见的区域。表格只盖住画布内的照片区域。以 1280×720 为例，原比例照片从 x=444 开始，可见区域为 836×720。
2. 叠一张等高、等宽的原生 7×7 表格。关掉标题行、交替底色等预设样式，单元格保持空白。套薄白线，示例约 1.15 px。所有格都填白色，只改变透明度。先设为 100% 透明以露出整张照片，再逐格降低透明度形成错落边缘。
3. 左侧放两行书法题字，题字作为可替换的图片。橙色笔刷上叠一条可编辑的白字引句，下面放可编辑的深色正文。用少量枫叶连接图文交界，避免盖住茶壶和花瓶。

下表是从左到右、从上到下的白色填充**不透明度百分比**。100 表示纯白，0 表示完全露图。PowerPoint「透明度」填入 100 减去表内值。程序化生成时，以单元格填色的 alpha 表达同一矩阵，并保留原生表格。

```text
  0  15   0  58   0  18  62
 62   0  25  60   0   0  52
100  68   0   0  54   0   0
100 100 100   0   0   0   8
100 100 100  62   0   0  48
100 100 100  70   0  12   0
  0  24   0   0  42   0  20
```

替换照片后，先保证主体清晰，再调半透明格。文字背后的格保持纯白，明暗变化集中在图文交界和照片次要区域。渲染最终 PPTX，检查表格边缘没有漏图、网格线不压正文、照片主体比例正常。检查文件有 49 个原生单元格，照片、题字、引句和正文可分别选取。此案例按单页交付。
