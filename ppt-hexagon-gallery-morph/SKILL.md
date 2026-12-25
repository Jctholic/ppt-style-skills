---
name: ppt-hexagon-gallery-morph
description: Create or adapt a PowerPoint carousel of six editable picture faces rotating around a common vertical axis with front and rear depth, a fixed stage, and an automatic full turn after one click.
---

# 六面透视轮播｜长安夜话

用于六张照片绕纵轴轮流到正面的展示。有前后层的六面环，不是三排照片斜向来回滑动，也不是整页视频。

## 套用模板

- 复制 [可编辑 PPTX](assets/hexagon-gallery.pptx)。从第一页放映，点一次开转，后面的角度自动衔接；最后回到第一张并停住。
- 六张图有 19 个角度状态（每步 20°），每页都有独立的图片对象 `!! 六面照片 1` 至 `6`。同名对象和创建 ID 在相邻页保持一致。底色、标题、透视线不移动。
- **成组换图**：安装 Python 的 Pillow 和 NumPy 后运行：

  ```bash
  python3 scripts/replace_faces.py assets/hexagon-gallery.pptx output.pptx 01.jpg 02.jpg 03.jpg 04.jpg 05.jpg 06.jpg
  ```

  照片依出现顺序传入，优先用居中构图的横图。脚本保留各角度的遮罩、深度与动画并写入新文件。只在编辑界面替换一页，其他角度不会自动同步。

## 原理与复核

在同一水平圆环上每隔 60° 放一张竖直照片；按各时刻的观察点投影出四角和边长，对照片作透视变换后用同样的四边形裁剪。远面适当变暗、先绘，近面最后绘，重叠处不能露出多边形外的画面。末帧必须与起始位吻合。模板用约 0.29 秒的对象平滑衔接每一步，非支持编辑器的后备是切换到逐个角度，不等同于同样平滑的放映。

更换照片后检查：六张图各有一次完整正面，顺序正确；右侧入场、左侧离场；后层没有跳到正面上方；完整一圈后停在首图。截图和文件结构验证不能替代桌面放映。

参考：[豚胖胖的PPT · 3D 图片立体滚动展示](https://xhslink.com/o/8Was7I0rzZX)。示例图像为原创生成的古装场景。

教程演示了六面图组的透视与归位。换成自己的系列图片时，请在六个正面位置分别检查主体是否完整。
