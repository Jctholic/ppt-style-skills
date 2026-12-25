---
name: ppt-flame-pointer-character-carousel
description: Create a four-character PPT showcase with a rotating cropped circular pointer, selected circular avatar enlarging, background color changes, and portrait plus caption sliding together vertically through native Morph.
---

# 火轮指针·人物轮播

动效参考：[火轮指针动画](https://xhslink.com/o/AjWDr5YwqMJ)（豚胖胖的PPT）。适用于四位人物、四款产品、四个角色依次展示。示例中的小熊猫、翠鸟、考拉和刺猬是森林考察队的虚构角色。全身图与圆形头像使用同一套 AI 生成插画。

## 核心结构

16:9，坐标基准 1280×720。四页原生平滑切换，每次单击推进一位角色。

| 组件 | 位置与行为 |
| --- | --- |
| 背景 | 浅色全幅底图，左侧大半圆色块；用暖橙、浅蓝、灰、浅米黄区分四位人物。 |
| 大字标题 | 背景上方，宽体巨字，淡色渐变；放在头像及人物之后。 |
| 火轮 | 白色固定圆环中心约 (53,357)，局部超出左边缘；内盘及小三角指针与盘上标记构成整体。 |
| 头像 | 四个固定圆心 (337,116)、(423,273)、(420,452)、(310,620)，当前直径 146，其余 116；依次放大、复原。 |
| 人物主体 | 保持透明抠图、居中偏右，独立可替换；右侧显示其名称与短介绍。 |

切换时火轮以固定圆心顺时针旋转，四个角度为 -43°、-13°、14°、42°。底层圆环不转。**当前人物及其全部文字必须一起向上离场，下一位从底部一起进入**，不要只让人物运动而文字瞬间替换。

## 复用模板

`assets/template.pptx` 是四页独立可编辑的 PPTX，使用共享曲面火焰纹理和九张图片媒体；无内嵌视频。直接修改时，保持同名对象和组不变，同步调整四页中所有相同角色对象。更换人物和文案推荐使用脚本：

```bash
pip install pillow lxml
python scripts/customize.py --config characters.json --output carousel.pptx
```

JSON 顶层可置 `title`、`wheel_label`；`characters` 必须恰有四项，顺序即指针转动顺序。每个角色可选 `name`、`description`、`image`（透明 PNG，路径相对配置文件）、`thumbnail`（可单独指定正方形头像）、`background`、`orbit`、`title_color`（六位 RGB 十六进制，带不带 # 均可）。省略字段时保留模板。示例：

```json
{
  "title": "OUR TEAM",
  "wheel_label": "团队",
  "characters": [
    {"name":"成员一","description":"简介一","image":"person1.png","background":"#FCE5D5","orbit":"#F9CBB3","title_color":"#EFA77E"},
    {"name":"成员二","description":"简介二","image":"person2.png","background":"#C3E2EF","orbit":"#A7D0E3","title_color":"#8AC6E5"},
    {"name":"成员三","description":"简介三","image":"person3.png","background":"#D4D5D6","orbit":"#BEC2C4","title_color":"#A4AAAE"},
    {"name":"成员四","description":"简介四","image":"person4.png","background":"#F2E3CE","orbit":"#E2CCAE","title_color":"#DDBF98"}
  ]
}
```

文字保持短而清晰；建议每段不超过 40 个汉字。替换全身图时优先使用透明抠图，人物手脚完整；检查图像与介绍没有遮挡。脚本会将抠图等比缩放至原图边界、同步更新头像与四页的相同媒体，不修改动画 XML。更换主题需要同步调整备注的来源说明。

## 原生动效制作

1. 制作固定圆环、火焰轮盘及三角指针，把轮盘和指针（含字标）分为一个组，确保组的真正旋转中心在圆心。不要把白色固定圆环加入旋转组。
2. 在圆环外侧排列四个头像，按顺序放大当前头像，其他恢复原尺寸。
3. 将四组全身人物、名称和介绍在一个纵向长组内按 720px 间距依序排列；只有当前角色落在画布范围内，其他保持画外。四页复制相同对象，长组整体 y 坐标为 0、-720、-1440、-2160，图文相对位置不变。
4. 在第 2–4 页设置 0.85 秒平滑切换（Morph, byObject）。跨页固定 `!! Flame pointer wheel`、`!! Character vertical strip` 的名称与 creationId，圆心、组尺寸不变，避免重新绘制造成识别失败。色块和头像可参与平滑切换。
5. 尽量保持共享图片、少量原生组，避免大量帧页或大尺寸透明图导致 WPS 卡顿。

## 验收

查看四个状态：指针对应放大头像；每位人员图文完整、文字不与全身图重叠。校验原生轮盘旋转和纵向组位移，前一位离场/下一位进场方向正确、圆环固定、头像恢复。逐帧核对指针和图文组的起止位置。静态渲染与几何检查不能代替真实 WPS 放映。旧版无 Morph 时会回退淡入，不应称为平滑轮播。
