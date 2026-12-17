# 制作与验收

## 手工制作与换主题

- 建议从 16:9 展开页做起。出场时应先让观看者感到纸面被拉开，再看到标题和主图。不必沿用同一曲线：窄而长的产品适合竖向开口，横向更宽的人物组图适合宽开口。标题和正文留在开口外，缩略图里视觉重心仍应清楚。
- 曲面遮片用自定义闭合路径。两块均设 100% 不透明，无描边、无阴影、无透明度，并与外纸一致。在合拢页让遮片相接处略有重叠，消除抗锯齿细缝；不要靠把主图设为透明来掩盖露色。
- 示例为六个对象：内衬、主图、左遮片、右遮片、标题、正文。可在选择窗格用 `!!liner`、`!!hero`、`!!mask-left`、`!!mask-right`、`!!title`、`!!body` 命名。名字符串、对象类型均在两页保持一致；初态文字盒右边界在左侧页边以外，主图左边界在右侧页边以外。若删减正文或将多段文字分组，相应修改两页。
- PowerPoint 在第二页的「切换 → 平滑」选「对象」，WPS 在第二页的「切换」选「平滑」。只为相邻这两页做连续转换，不点「全部应用」。编辑视图里仍能看见页外对象；用放映或导出检查实际画面。

## 程序生成和交付

- 在 OOXML 中匹配名存于各对象的 `p:cNvPr/@name`。对象 ID 可随页变化；同页名称不能重复。编写切换时保留母版、备注、超链接等关系及已有页面结构。
- 常见 PowerPoint 输出：只在展开页的 `p:sld` 下、按架构顺序写入 `mc:AlternateContent`。其中 `mc:Choice Requires="p159"` 包装 `p:transition`，子元素为 `p159:morph option="byObject"`，时长可用 `p14:dur="2000"`。不支持 Morph 的播放器可通过 `mc:Fallback` 使用 `p:fade`；这只是降级，不是抽拉。使用标准命名空间并让所需前缀在相应元素上可见。可从样例观察完整标记，而不是在整份文件上做字符串替换。
- 检查样例：`python scripts/check_pptx.py assets/spring-drawer-template.pptx`。插入长课件时，指定合拢页的实际页码（从 1 开始），例如 `python scripts/check_pptx.py lesson.pptx --from-slide 7`。脚本检查此工作流的 PowerPoint 文件结构，不是通用 WPS/PowerPoint 兼容性检测。
- 交付前检查：正文、遮片可编辑；替换图没越过可见开口；页面无漏边、文字换行或截断；每个移动元素在两页各出现一次。静态可给展开图；如只播放成淡入，可在 WPS 删掉第二页原切换后重新选「平滑」，重新测试，不能把静态渲染当播放器验证。

参考：[Microsoft 对象命名与匹配](https://support.microsoft.com/en-us/powerpoint/morph-transition-tips-and-tricks) · [WPS 平滑切换](https://plus.wps.cn/blog/p123150.html) · [原始灵感：豚胖胖的PPT《PPT抽拉介绍页》](https://xhslink.com/o/2F006LPAY4k)
