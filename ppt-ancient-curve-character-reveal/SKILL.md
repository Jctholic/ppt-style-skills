---
name: ppt-ancient-curve-character-reveal
description: Make an editable cinematic Chinese historical character reveal with complementary split-wave panels, an antique artwork gap, a layered transparent portrait, and title mark plus vertical names moving via native Morph.
---

# 古风曲面 · 华丽人物出场

灵感参考：[四步解锁华丽人物介绍](https://xhslink.com/o/7Taihg030I1)（豚胖胖的PPT）。适用于古风人物、历史文化、影视角色介绍或具有相同色彩分层的人物设计。

教程演示了曲面开场与人物入场顺序。换题材时请同步更换片名、角色名和人物小传，避免沿用示例中的影视信息。


## 视觉规则与动画

两页 16:9，1280×720 坐标基准。底图为暖褐古画或主题相关照片，固定不动。以同一条不规则贝塞尔曲线分割矩形，形成左右互补的两个独立可编辑自由形状。

- 起始：两块深靛蓝面板（#252A40）100% 不透明、互相衔接覆盖背景，居中片名大字；人物和名称介绍全部位于画外。
- 结束：左面板 x 从 -160 降至 -300、右面板 x 从 -3 增至 15；两者统一 90% 不透明，缝隙露出金褐色古画，左面板加柔和阴影。
- 从底到顶：固定古画、右面板、完整透明人物、左面板、片名及姓名和右侧介绍。人物应被左曲面自然遮挡下身而脸、头发、上身清晰可见。不能让背景或右面板挡住人物。
- 人物从左画外进入到 x≈173、y=20；纵排姓名和小红章从顶外滑入；正文从右画外滑入并落在 x≈619、y=327。片名组由中央移至右上并缩小约 59%。片名和中文名字是真正文本。
- 第 2 页采用 1.05 秒原生 Morph/byObject，单击推进。保留同名对象和 creationId（尤其 `!! LEFT WAVE PANEL`、`!! RIGHT WAVE PANEL`、`!! PORTRAIT`、`!! Title mark`、`!! Vertical character name`），不要替换成整页视频。

## 可复用模板

`assets/template.pptx` 为原生动画两页，人物及古画均为原创生成的示意素材，非影视官方照片；文字独立编辑。通过脚本保持动画与布局，换主题：

```bash
pip install pillow lxml
python scripts/customize.py --output reveal.pptx \
  --painting city.jpg --portrait person.png \
  --title-columns '宋城' '旧时光' '人物' --english 'SONG CITY' \
  --title-seal '宋' --series '宋韵' --name-seal '绘' --character '清禾' \
  --synopsis '简短的人物介绍。' --panel-color '#252A40'
```

片名按**从右至左**三列分别容纳 2、3、2 个字符；其他片名可手工调整文本框。纵排系列、角色名各 2 个字符；更长名字需要重新调整两页相同对象。字符列和所有素材可以省略，保留模板。人物需真实透明 PNG，推荐竖幅半身、五官无遮挡，脸部方向朝向右侧文字。替换图片后检查遮罩曲线位置与脸/手关系；较宽的肖像应重新配置位置，避免挤压姓名。正文保持约 3–5 行。

## 制作步骤

1. 放固定背景，用原生曲线工具和矩形合并形状的拆分功能，生成能无缝拼合的两块面板；必要时将其外缘延伸到画外以避免移动时露白，两块面板的交界曲线必须完全相同。
2. 先做最终状态：分离曲面、放入透明抠图，前面左曲面有层次、后面右曲面淡透，布置右上片名和竖排姓名及正文。
3. 复制第一页，保留所有对象标识；面板合拢并去除透明、阴影；把人物及文案移到画外对应进入方向，片名放大置中。确保两页标题字体本身也按比例缩小，不能只缩组边界，否则部分播放器会出现重叠。
4. 添加第二页 1.05 秒平滑切换；使用专用模板或用 OOXML 设置原生 `p159:morph option="byObject"`，保人像、组、背景和自由形状的独立可编辑性。

## 验收

检查起始页无人物、文字、古画漏边，终态曲面开缝可见画卷、人物面部完整、所有文字无重叠。逐帧核对曲面移开、人物入场、片名缩移、姓名和正文的方向与同步性。XML 和静态渲染不等同 WPS 放映，必要时确认实际播放器对 Morph 的支持；不能把淡入 fallback 描述为平滑动画。
