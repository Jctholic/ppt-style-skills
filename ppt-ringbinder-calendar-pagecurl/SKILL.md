---
name: ppt-ringbinder-calendar-pagecurl
description: Create an editable children's ring-bound picture-book calendar or storybook with two paper sheets, fixed metallic binder rings, and the original double-page curl transition between pages.
---

# 活页绘本·双页卷曲翻页

参考：[幼教 PPT 翻页效果](https://xhslink.com/o/9oODPMUBWrA)（豚胖胖的PPT）。适合幼教绘本、故事书、月份日历、课堂章页。

教程演示了双页卷曲方向和书页层次。模板备注说明，恐龙插画为生成素材。换故事时请逐页更新图源。


## 版式

16:9，1280×720 基准。背景以暖橙→靛蓝的水平多段渐变产生纵向光泽；两张白纸叠在红色书封上，轻微灰色裁边和阴影营造厚度。左页约 (99,60,529,600)，右页 (652,60,532,600)，书脊缝隙固定 24px。五个银黑色环扣横跨中央，每个包含左右打孔和金属渐变条。

- 左：大号可编辑主题标题、独立主题插画、小月份徽章和迷你月历。
- 右：英文月份和中文月份、周日到周六的七列日历、日期格及底部 Notes。日期是原生独立文本框，线条可编辑；周六、周日使用该月主题色。
- 不要把两页合成为一张截图。所有纸页、边框、环扣、日期及文案都保留独立可编辑性。

## 动效

复制日历页，只替换图文；第 2–N 页使用和参考视频一样的 PowerPoint「页面卷曲」（双页、右页向左翻），约 0.9 秒，单击推进。原生扩展命名空间 `http://schemas.microsoft.com/office/powerpoint/2012/main`，`p15:prstTrans prst="pageCurlDouble" invX="0"`；具体规范见 [Microsoft CT_PresetTransition](https://learn.microsoft.com/en-us/openspecs/office_standards/ms-pptx/56b22fd1-50b2-4a24-ab96-20a78cac7b06)。使用 AlternateContent Choice 及淡入 fallback；不能将 fade 称为真正卷页。不要用普通平滑缩放替代页面卷曲或制造大量帧页。

## 模板与复用脚本

`assets/template.pptx` 为已认可的 2027 年 1–4 月、四页可编辑恐龙活页日历，插图为原创生成。用 Python 3、Pillow、lxml 重新计算任意连续四个月；包括闰年、跨年和星期位置：

```bash
pip install pillow lxml
python scripts/customize.py --year 2028 --start-month 1 --output calendar.pptx
python scripts/customize.py --year 2027 --start-month 9 --output autumn.pptx \
  --images sept.png oct.png nov.png dec.png \
  --labels "Hello, Autumn!" "Cute Fox!" "Little Bear!" "Snow Day!"
```

可换四张透明主题插画和四页左标题；省略则保留恐龙画。要做全年十二个月时，按四个月一组计算，再导入同一演示文稿，确保后续组首月也启用页面卷曲。非日历绘本可沿用书体，移除月历日期、换成故事正文。

## 验收

检查右页月份、日期和星期与公历相符，迷你日历一致，标题和插画无裁切，五个环扣与纸页在所有页位置一致。放映重点检查右页弯曲翻过书脊、下月出现，而不是普通整页淡入。已在模板中核验 pageCurlDouble 结构与静态渲染；不同版本的 WPS 可能不支持该扩展，实际放映效果需用户确认。
