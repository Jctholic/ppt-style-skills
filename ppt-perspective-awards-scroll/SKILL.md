---
name: ppt-perspective-awards-scroll
description: Show many event, award or team photos on one slide as a continuously left-scrolling row of perspective trapezoid photo cards with white borders, soft floor reflections and synchronized editable captions on a fixed red stage backdrop.
---

# 年度荣誉 · 透视图文滚动轮播

参考：[活动图片太多 PPT 一页怎么排](https://xhslink.com/o/6eT2Z9VyenO)（感觉鹿 PPT）。适用于活动回顾、颁奖现场、校园作品展等多图介绍。

教程演示了透视图卡与倒影的滚动方式。模板备注将颁奖画面标为 AI 生成的虚构场景。展示实际活动时请换成获准使用的现场照片。


## 关键版式与动效

- 16:9（1280×720），固定红色舞台背景、左上交错双字标题、年份和三行引言。
- 八张图片横排，首卡 x≈80，顶部 y203、宽426、高319，横向节距565。每张图片区左上角下移约55.7px、右上角不变、底边保持水平，白细边贴合真实透视四边形。倒影是照片下缘翻转、模糊并渐隐的独立透明图层。
- 每张照片、白边、倒影、标题和说明作为独立可编辑元素；整条图文轨道组合为 `AWARDS SCROLL STRIP`。每次放映自动沿原生直线运动路径向左滚动20秒、匀速（加速度/减速度均为0），无中间幻灯片、无 MP4。标题与照片一起移动，不要只移图片。
- 路径相对画布宽度：`M 0 0 L -2.648437500 0 E`（565×6=3390px）。第1帧两张完整卡与第三张露边；结束时最后两张完整卡停留，避免空白。此版单次滚动，非无限循环。
- 自定义卡数 N 时，相同卡距下最终位移为 `565 × (N-2)` px（N≥2），同时更新组宽与路径；照片较多时适度延长时间以保持速度。

## 快速复用

`assets/template.pptx` 为用户确认版轻量模板，照片都是 AI 生成的虚构活动示意，不是实际企业获奖证明。使用：

```bash
pip install pillow numpy lxml
python scripts/customize.py --config awards.json --output awards.pptx
```

JSON 示例：
```json
{
  "heading": "荣誉",
  "year": "2025",
  "intro": "回顾过去的一年。\n感谢每一份努力。\n共同记录精彩瞬间。",
  "duration": 20,
  "background": "stage.jpg",
  "cards": [
    {"title":"年度成长奖","caption":"记录共同成长。","photo":"photo1.jpg"},
    {"title":"后勤保障奖","photo":"photo2.jpg"},
    {"title":"海外销售奖","photo":"photo3.jpg"},
    {"photo":"photo4.jpg"},
    {"photo":"photo5.jpg"},
    {"photo":"photo6.jpg"},
    {"photo":"photo7.jpg"},
    {"photo":"photo8.jpg"}
  ]
}
```

可省略字段保留模板样式；若替换卡片，数组应含8项（空对象表示保留当前卡）。脚本对普通矩形照片执行同向透视变换、生成与之对应的渐隐倒影、同步替换图文，保留原生动画。年份只需修改一次；卡片标题自动拼接年份。图片路径相对 JSON 文件。建议不超过7字的奖项名，说明一到两行。可替换背景及持续时间（5–120秒）。

## 验收

核对开始、中段、终点两张完整卡的边框与照片吻合、说明紧贴相应主题、顶部标题固定。实际进入放映确认运动路径匀速从左边退出、下一组从右边进入且最后两张停留；静态渲染/XML 检查不能替代 WPS 实际放映。
