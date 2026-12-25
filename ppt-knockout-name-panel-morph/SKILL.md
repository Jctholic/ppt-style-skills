---
name: ppt-knockout-name-panel-morph
description: Create editable character or personal profile slides with a fixed full-bleed portrait, three stacked transparent name cutouts, and a black profile panel that slides in from the right and retracts using native Morph.
---

# 人物介绍 · 姓名镂空抽拉

适合角色、运动员、团队成员和嘉宾的单人亮相。灵感：P0012（豚胖胖的 PPT，https://xhslink.com/o/3dNw9IbVAE8）。公开示例是原创虚构运动员，不包含游戏官方图片。

教程演示了姓名镂空和面板抽拉。真实人物的姓名、肖像和简介请按同一份经确认的资料替换。


## 视觉与动效

- 16:9（坐标以 1280 × 720 为基准），底层固定一张清晰全幅人物照。脸部宜位于左侧 42–514 区间，确保面板打开时通过姓名看到人物，而非空白背景。
- 黑色 1280 × 720 面板仅左上、左下圆角（32 px），姓名用三行超粗窄体大写字母，实质是黑色自由形状的复合路径孔洞，不能用图片填充文字或三张裁切图来模拟。
- 面板右半部分放小系列名、中文名、竖细线、短句和五条可编辑资料。所有运动元素归入一个组；留出足够呼吸空间。
- 三页的组横坐标依次为 850、0、850，组尺寸、子对象相对位置和固定底图不变。第 2、3 页应用 0.9 秒原生平滑（Morph/byObject），单击推进；无逐帧小页或内嵌视频。
- 保留跨页同名对象和 creationId（尤其 `!! SLIDING PROFILE PANEL` 与 `!! FIXED PORTRAIT`）。底图绝不随组移动。

## 快速复用

模板：`assets/template.pptx`（三页；资料文本在 PPT 中直接编辑。需要同步三页的资料）。换姓名时，字母轮廓必须重新裁剪。提供 `scripts/customize.py`，以 Python 3 + Pillow、lxml、numpy、matplotlib运行。仅修改文字时不需要 font；更换镂空字母需要本机合法的粗窄体 TTF/OTF（如 Anton），不提供字体文件。

```bash
python scripts/customize.py --output profile.pptx \
  --photo portrait.jpg --center 0.4 0.3 \
  --words LIN ZHE YU --font /path/to/Anton.ttf \
  --series 'PLAYER PROFILE' --name '林哲宇' \
  --quote '在球场上，每一步都有意义。' \
  --details '年龄：24' '生日：10月16日' '身高：185cm' '身份：足球运动员' '位置：前锋' \
  --mark 'PLAYER PROFILE' --credit '示例：虚构人物'
```

图片默认居中裁成 1280 × 720；根据脸部位置调整裁切或先准备合适的横图。使用自有或获准使用的图片。字母长短应先预览；过长姓名可调整行数或字号，避免过度挤压。资料行保持简短，避免溢出。

## 手工制作（PowerPoint）

1. 全幅插图固定；制作完整黑色面板（圆角仅左侧），在其左侧排三行粗体姓名。
2. 先选面板，再选择所有姓名文字，合并形状 → 剪除，确认真实透底；独立放置右侧资料，整体成组。
3. 复制两页并保持组标识，首页和末页将组右移至 850px（约 66.4% 页宽），中页全展开；设置中页和末页平滑切换 0.9秒。

## 验收

- 放映时检查底图始终静止；黑面板连同全部资料一体横移，不应有单独文字滞留、重复出现或裁切错位。
- 姓名孔洞要透出同一个底图，孔洞内的图像内容随面板位置平滑变化。打开和关闭状态的照片及组元素无跳动。
- 检查三个状态的渲染，以及模板中第 2/3 页的 Morph 转场与同名组；静态渲染不等同于 WPS 放映实测。旧版不支持 Morph 时可能回退为淡入，请明确说明。
