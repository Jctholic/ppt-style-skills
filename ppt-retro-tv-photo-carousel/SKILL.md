---
name: ppt-retro-tv-photo-carousel
description: 制作复古电视照片轮播动画 PPT，用带旋钮的黄色电视、右侧排队缩略图和粉彩背景，当前照片向左旋转退出、下一张放大进入电视，剩余相片同步左移；适用于六一儿童节、课堂相册、班级活动和童趣回忆。
---

# 六一儿童节 · 复古电视照片轮播

参考豚胖胖的PPT P0044，https://xhslink.com/o/3YvoIvvjVzT。优先使用已通过用户放映确认的 [assets/template.pptx](assets/template.pptx)。边缘插画为透明 PNG，标题正文、复古电视及照片均为独立可编辑对象。示例使用嵌入的 Ma Shan Zheng 字体，授权见 [FONT-LICENSE](assets/FONT-LICENSE.txt)。

## 配图来源

模板说明和备注均将五张儿童活动图标为生成的虚构场景。若改用真实儿童照片，请先核对公开展示和分发范围，并更新备注。

## 布局与动画

1. 16:9，基准 1280×720。左侧儿童节书法标题与天线，黄色复古电视外框 x=79,y=287,w=520,h=358。电视内屏照片约 (109,313,381,296)，四角轻微圆角；右侧固定两行英文标题、四行短句，下方排列待入场照片。右侧首张缩略图 (685,424,184,143)，间距11。背景依次用淡黄、桃杏、淡紫、浅蓝、浅绿。草地、儿童、画笔和角落树叶是固定前景，不随照片运动。
2. 五张幻灯片各展示一张大照片。每次单击，当前照片缩小到 184×143、沿左上方向移出画布，同时逆时针旋转90°；右侧第一张缩略图移动并放大至电视屏幕，其余照片齐次左移195px，背景颜色及屏幕底色同时平滑改变。先前退出照片保留在画布外，不要删除；排队未进入的图片可超出画布右边。最后一张照片充满电视后右侧缩略图队列为空。
3. 复制幻灯片，保留每张照片稳定的对象名称 `!! PHOTO 0` 至 `!! PHOTO 4` 及 a16:creationId，所有固定对象也保留唯一匹配名称与 ID；后四页原生 Morph/byObject，点击切换，1450ms。不要用嵌入视频、伪逐帧动画。电视、天线及文字固定；前景插画放在所有照片之上。
4. 照片使用同一 4:3 左右裁切比例，重点人物完整保留头部与动作，采用同一活动的统一画风。缩略图与大图使用同一个媒体关系，不复制造成 PPT 膨胀。

## 批量替换

```bash
python scripts/customize.py config.json output.pptx
```

依赖 Python 3、Pillow、lxml。下面各字段均可省略以保留模板内容。照片恰好五张（相对配置文件路径），脚本按模板媒体比例裁切为 JPEG；五页同步替换。decor 如提供，须为与画布相同 16:9 的透明 PNG，中央保持空白。

```json
{
  "images": ["01.jpg","02.jpg","03.jpg","04.jpg","05.jpg"],
  "title": "童年快乐",
  "subtitle": "Happy Children’s Day",
  "english_title": ["Happy","Children’s Day"],
  "verse": ["Every little smile is a ray of sunshine.","A paper windmill catches the summer breeze;","a playground becomes a world of wonders.","Let every child run, dream, and bloom."],
  "colors": ["FFF1C9","F9D7BB","EDDCEA","DCEEF7","E9F4D2"],
  "decor": "optional-transparent-perimeter.png"
}
```

title 建议 4–7 个汉字，英文标题每行不超过约 16 字符，正文四行每行约 35–50 字符，长短以实际渲染不重叠为准。自有儿童照片只在有权使用的范围内替换。没有合适的装饰图时保留原插画，不使用不透明整页背景覆盖照片。

## 验收

逐页静态核对电视开口、圆角照片及缩略图队列，第一至第五张依序入场；放映时检查出场照片逆时针旋转并离屏、新照片由右侧移动并放大、其余缩略图左移且电视与标题不位移。确认目标 WPS/PowerPoint 版本能播放 Morph；不支持者可能回退淡入，勿将静态 PDF 检查称为动画实测。新内容需重新检查是否有溢出。
