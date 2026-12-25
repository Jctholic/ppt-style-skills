---
name: ppt-season-bookmark-pullout
description: 制作横向四行渐变书签抽拉动画 PPT，固定彩色凹口书签、双语标签及竖排标题，四张圆角图片插片逐张向右抽出并保留。适用于季节节气、四类主题、阶段总览与图文分类展示。
---

# 二十四节气 · 四季书签抽拉

参考豚胖胖的PPT P0033（https://xhslink.com/o/9MCjkCtBoM0）。优先使用用户确认的 [assets/template.pptx](assets/template.pptx)。背景为原创淡蓝/暖黄渐变，春花、夏荷、秋叶、冬柿为原创生成图片；文字与书签是可编辑原生对象。

教程演示了四季书签依次展开的顺序。更新书签时，请同步核对节气名称、季节和图片。


## 关键构造和动画

- 16:9，1280×720。四条书签 y=35+172j（j=0..3），前景套筒 x=80、宽515、高140。左端圆角22；右端由圆形剪除形成凹弧（右端上下为 x=515，中部向左约36px），而不是盖上与渐变背景不相容的实色圆。左到右依次蓝/浅青、深绿/嫩绿、金橙/亮黄、朱红/橙红的原生横向渐变，带轻微右下阴影。
- 每张图插片尺寸530×126、顶部 y+7，圆角约13px，必须位于对应凹口套筒后方。初始 x=95 只露出右边一小截；展开 x=445，露出凹口至画面右侧的照片，左段仍藏在套筒后。照片中的主体应位于右侧约75%范围，避免展开后只露出空背景。
- 四组双语标签始终留在套筒上。右侧固定绿线、旋转90°的英文大标题及五行说明文字，与照片完全不重叠。
- 共5页，由四张收起的插片开始。每次点击下一页，仅当前照片水平右移350px，已展开的几条保持位置；所有套筒、标签、背景均不运动。复制前页，保持匹配对象名字 `!! INSERT PHOTO 0` 至 `3` 与 a16:creationId，后四页设置原生 Morph/byObject 850ms。禁止用逐帧切片或内嵌视频；不需要使阴影或整个书签一起移动。

## 批量替换内容

执行：

```bash
python scripts/customize.py config.json output.pptx
```

依赖 Python 3、Pillow、lxml。以下字段均可省略以保留确认版值。图片路径相对于配置文件，必须四张横向图；背景采用16:9。

```json
{
  "images": ["spring.jpg","summer.jpg","autumn.jpg","winter.jpg"],
  "background": "pastel-gradient.jpg",
  "labels": ["SPRING","SUMMER","AUTUMN","WINTER"],
  "chinese": ["春","夏","秋","冬"],
  "title": "THE 24 SOLAR TERMS",
  "paragraph": ["The 24 solar terms reflect the rhythm of nature across a year.","Rooted in ancient Chinese observations of the sun and weather,","they mark the changing length of days, temperature and rainfall.","Each term captures a distinct moment in the annual seasonal cycle,","guiding agricultural practice, festivals and everyday traditions."],
  "gradients": [["80D7EC","C2EDEB","E9F6E9"],["00864C","6DBA63","A4CF71"],["E6A022","FFC315","FFE027"],["F34228","F15732","E86A43"]],
  "label_colors": ["4DAECF","FFFFFF","FFFFFF","FFFFFF"]
}
```

标签建议英文字母≤8、中文≤2字，右侧主标题建议≤20 个英文字符，说明每行约45–65 个字符。保持清晰的前景/背景色差。脚本同步替换五页媒体与文字，保留固定套筒和动画位移；新标题长短需按渲染调整字级。媒体重复引用，不扩大每页文件。

## 验收

页1四张都收起，页2至5各有1、2、3、4张展开；逐页确认仅一张图 x 位置改变350px，y及尺寸不变，前景凹口遮住图片左段且无白色突兀边块、背景连续。目标 WPS 或 PowerPoint 放映需确认实际 Morph 过渡，静态渲染不等于动画实测。
