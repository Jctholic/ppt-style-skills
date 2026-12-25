---
name: ppt-native-cylinder-comparison
description: 制作 P0081 风格的可编辑蓝绿圆柱数据对比 PPT，左侧年度 KPI、右侧圆角卡片内原生簇状柱图与渐变立体圆柱系列。适合两年度四季度营收或类似两组同量纲数据对比。
---

# P0081 高级圆柱数据对比

[参考教程](https://xhslink.com/o/Uwkqpr6ODt)。`assets/template.pptx` 为确认版，16:9 单页约 32 KB，内嵌工作簿，可右键编辑数据；轻量原生淡入，不嵌视频。示例营收数据并非真实公司业绩。

## 配图来源

仓库作者使用 AI 生成了蓝色和绿色两张圆柱填充图。图表内嵌的图片与 [blue-cylinder.png](assets/blue-cylinder.png) 和 [green-cylinder.png](assets/green-cylinder.png) 一一对应。

## 使用模板

保留样式可直接在 PPT/WPS 中编辑图表数据，再更新左侧 KPI。为了避免数字不同步，可运行脚本（Python 3、lxml、openpyxl）：

```bash
python scripts/replace_data.py assets/template.pptx data.json output.pptx
```

JSON 示例（单位万元）：
```json
{"current_year":2024,"previous_year":2023,"current":[4300,2500,3500,4500],"previous":[2400,4400,1800,2800],"source":"示例"}
```

脚本同步替换内嵌工作簿、图表缓存、年份与左侧总营收/同比；总营收万元除以 10000 显示亿元，同比按 (本年总额-上年总额)/上年总额计算。上年为零时不显示增长率。轴从零起始，按最大值调整上限和网格步长。不要只替换截图或 KPI 数字。

## 设计原理

- 左侧用蓝色年份胶囊、黑色两行指标标题和蓝/绿大数字表现层级，底部铺蓝色横带。
- 右侧白色圆角图表面板、细淡蓝边与微弱蓝影；图表是原生 2D 簇状柱形图，四季度每组两柱，均从零轴起、按真实数据伸缩。
- 给两组数据分别应用 `assets/blue-cylinder.png` 和 `assets/green-cylinder.png` 的图片填充（透明圆柱顶底、高光横向渐变，伸展而非堆叠）。等价于教程中先绘制圆柱、设置水平渐变、再复制粘贴给原生图表系列。不要改为独立静态柱子或 3D 透视图，避免扭曲数据比较。
- 同量纲的两组数据共享一个坐标轴，标签、单位、内部工作簿和总量必须一致。如果对比对象不是营收，改标题、单位与 KPI 算法，而非硬套营收公式。
- 检查 Excel 内嵌数据与图中每根柱高度；确认所有柱均可通过编辑数据修改，渐变不溢出，数值未截断。静态渲染不是 WPS 动效实测。
