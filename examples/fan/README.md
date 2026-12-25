# 一套折扇机制，两种讲法

[参数与命令](../../ppt-folding-fan-morph/SKILL.md) · [English instructions](../../ppt-folding-fan-morph/references/parameters.en.md) · [制作与分发流程](../../docs/skill-development.md)

两个示例都从 JSON 生成可编辑扇片，无需底图。GIF 通过渲染中间旋转角度模拟展开，实际放映需在目标软件中验证。

Both examples generate native PowerPoint objects from JSON. The GIFs simulate the rotation using rendered intermediate states. Test the files in your presentation software.

## Color in motion

![A violet fan opens clockwise into thirteen warm and cool shades.](afterglow.gif)

The class starts with a single violet leaf. After the fan opens, ask which neighboring shades appear most different. [Use the 13-leaf preset](../../ppt-folding-fan-morph/presets/afterglow.json) for a 162° sweep over 1.45 seconds.

## 潮汐色谱

![海蓝色扇片从右侧逆时针展开，最终露出六种颜色。](tide.gif)

先让学生描述一片深蓝。展开后，请学生为清晨、正午和傍晚各选一种颜色并说出理由。[六片配置](../../ppt-folding-fan-morph/presets/tide.json)从右侧逆时针展开 112°，持续 2.1 秒。

[扇面展开机制的参考教程](https://xhslink.com/o/4ww7O1HLZDg)由豚胖胖的 PPT 发布。两套示例使用生成器定义的几何和色标。[查看技术包内容及制作记录](../../ppt-folding-fan-morph/technical-package.json)。
