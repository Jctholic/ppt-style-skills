# PPT 美化风格库

**[English](./README.en.md)** · [All 170 skills in English](./docs/skills.en.md) · [English PowerPoint examples](./examples/en/README.md)

**PPT Muse — AI Presentation Design & Animation Studio**

*Turn ordinary slides into extraordinary experiences.*

共 170 个风格 Skill，按主要用途归类。封面突出总标题，通常不放章节编号。目录包括总览和用大编号逐页引出章节的分章目录。图文讲解、互动与相册归入内容展示。点击名称可查看制作步骤。

[封面（30）](#封面) · [目录（31）](#目录) · [内容展示（109）](#内容展示)

[打开风格选择索引](./ppt-style-library/SKILL.md) · [查看配图来源与参考教程](./SOURCES.md)

除另有标注的素材外，原有示例配图由仓库作者使用 AI 生成。分享模板时请保留备注里的署名和随附的字体许可。换图后，请按新素材的实际出处更新备注。

## 规划整套演示

[打开 ppt-muse 总控技能](./ppt-muse/) · [查看五类场景的逐页方案](./examples/muse/README.md) · [下载 6 页英文演讲示例](./examples/muse/color-talk.pptx)

> 使用 $ppt-muse，把这份产品资料做成给调度主管看的 5 分钟英文演示，最多 9 页。讲清一个订单怎样从异常到放行，再给一份不能点击时的讲法。

AI 先整理材料、目标和听众，再安排讲述顺序、时间和物理页数。总控可以检索 170 个风格，其中 15 个有明确的选型条件。放映环境或材料不匹配时，方案会解释原因并给出基础版式。当前自动组装示范支持参数化折扇开场和后续文字页。总控单独计数。

## 动画技能如何复用

[折扇参数生成器](./ppt-folding-fan-morph/scripts/fan.py)可以调整扇片数量、展开角度、方向、颜色、图片和时长。两套纯色配置可在没有原课件和配图的情况下独立生成可编辑的演示文稿。[观看两种展开效果](./examples/fan/README.md)。

开发新技能时，分别记录参考作品、技术实现、示例设计和测试结果。[制作与分发流程](./docs/skill-development.md)说明如何清点依赖、保留署名和单独打包工具。仓库全量下载包含示例素材，具体用途与分发范围需逐项核对。

## 英文案例与动画预览

| [产品发布复盘 · Launch review](./examples/en/launch-review.pptx) | [森林侦探 · Forest detectives](./examples/en/forest-detectives.pptx) | [赛前阵容 · Matchday lineup](./examples/en/matchday-lineup.pptx) |
| --- | --- | --- |
| [![单击后编号右滑，四个议题依次出现](./examples/en/previews/launch-review.gif)](./examples/en/launch-review.pptx) | [![亮窗依次移向五位森林队员](./examples/en/previews/forest-detectives.gif)](./examples/en/forest-detectives.pptx) | [![五位球员按顺序点亮，数据淡入](./examples/en/previews/matchday-lineup.gif)](./examples/en/matchday-lineup.pptx) |
| 单击逐项揭示会议议程 | 看图回答英语问题，参考答案在备注中 | 自动播放球员介绍，最后一页停留 |

点击图片打开英文可编辑 PPTX。GIF 根据幻灯片分层渲染和动画参数模拟，放映效果以目标软件为准。[查看静态图、英文操作说明和示例提示词](./examples/en/README.md)。

## 封面

| 风格 | 版式与动效 | Skill 调用名 |
| --- | --- | --- |
| [向上生长的绿意](./ppt-layered-cutout-slide/SKILL.md) | 圆角条带与主体叠层 | `ppt-layered-cutout-slide` |
| [Spring Blooms](./ppt-bgfill-mosaic-knockout-title/SKILL.md) | 拼贴镂空标题 | `ppt-bgfill-mosaic-knockout-title` |
| [夏至](./ppt-white-fade-knockout-text/SKILL.md) | 白色渐变镂空字 | `ppt-white-fade-knockout-text` |
| [星空来信](./ppt-ring-arc-sectors/SKILL.md) | 圆弧扇区组图 | `ppt-ring-arc-sectors` |
| [东方之美](./ppt-flower-window-frame/SKILL.md) | 花窗与纹理带 | `ppt-flower-window-frame` |
| [Rowing Journey](./ppt-torn-paper-reveal/SKILL.md) | 撕纸揭幕 | `ppt-torn-paper-reveal` |
| [Golden Hour](./ppt-half-blur-film-grain/SKILL.md) | 半屏虚化与胶片颗粒 | `ppt-half-blur-film-grain` |
| [非遗之美](./ppt-glass-quatrefoil-window/SKILL.md) | 玻璃四叶花窗 | `ppt-glass-quatrefoil-window` |
| [共赴一场春日浪漫](./ppt-vertical-wave-band/SKILL.md) | 竖向双波带 | `ppt-vertical-wave-band` |
| [未来之境](./ppt-perspective-grid-glow/SKILL.md) | 发光透视网格 | `ppt-perspective-grid-glow` |
| [敦煌环梦](./ppt-donut-four-segments/SKILL.md) | 圆环四分图 | `ppt-donut-four-segments` |
| [Heavenly Fortress](./ppt-blur-bgfill-staggered-blocks/SKILL.md) | 虚化背景与错落清晰块 | `ppt-blur-bgfill-staggered-blocks` |
| [扇里山河](./ppt-fan-cutout/SKILL.md) | 折扇镂空 | `ppt-fan-cutout` |
| [题瑞鹤图](./ppt-torn-paper-curl-cover/SKILL.md) | 撕纸卷边封面 | `ppt-torn-paper-curl-cover` |
| [西藏](./ppt-torn-band-white-outline-collage/SKILL.md) | 撕纸色带白边拼贴 | `ppt-torn-band-white-outline-collage` |
| [荷塘月色](./ppt-lotus-paper-window/SKILL.md) | 卷纸开窗 | `ppt-lotus-paper-window` |
| [丝绸之路](./ppt-torn-paper-panorama/SKILL.md) | 撕纸长卷 | `ppt-torn-paper-panorama` |
| [东方美学与敦煌](./ppt-dual-folding-fan/SKILL.md) | 双折扇开场 | `ppt-dual-folding-fan` |
| [舟行荷塘、云上秘境与青绿水境](./ppt-double-arc-vehicle-morph/SKILL.md) | 双圆弧平滑切换 | `ppt-double-arc-vehicle-morph` |
| [四季字窗](./ppt-seasonal-glyph-window/SKILL.md) | 春夏秋冬汉字透景 | `ppt-seasonal-glyph-window` |
| [携手并进 共创辉煌](./ppt-radial-photo-zoom/SKILL.md) | 照片循环飞出 | `ppt-radial-photo-zoom` |
| [奔赴山海，不负热爱](./ppt-mountain-parallax-morph/SKILL.md) | 山巅视差开场 | `ppt-mountain-parallax-morph` |
| [同轴折扇展开](./ppt-folding-fan-morph/SKILL.md) | 按片数、角度、方向、配色、图片与时长生成双页折扇 | `ppt-folding-fan-morph` |
| [赋美东方](./ppt-gold-notched-windows/SKILL.md) | 缺角金边窗与底图推近 | `ppt-gold-notched-windows` |
| [知寒栖花](./ppt-quatrefoil-pan-cover/SKILL.md) | 四叶镂空花窗与底图匀速右移 | `ppt-quatrefoil-pan-cover` |
| [花影琉璃](./ppt-bloomlight-glass-cover/SKILL.md) | 五条玻璃上下交错飞入，拼成连续花影 | `ppt-bloomlight-glass-cover` |
| [逆光而行，蓄力成长](./ppt-split-knockout-cover/SKILL.md) | 镂空英文左右拼合，再上下打开露出山景 | `ppt-split-knockout-cover` |
| [乡村振兴](./ppt-harvest-diagonal-reveal/SKILL.md) | 黑白全景上斜窗显色，金色书法与说明同步滑入 | `ppt-harvest-diagonal-reveal` |
| [奔赴山海](./ppt-two-panel-curtain-reveal/SKILL.md) | 白色双片幕布随数字退场 | `ppt-two-panel-curtain-reveal` |
| [乡村振兴·未来可期](./ppt-rural-wave-cover/SKILL.md) | 航拍照片曲线裁切、交叉黄绿渐变丝带、淡绿村落剪影 | `ppt-rural-wave-cover` |

## 目录

| 风格 | 版式与动效 | Skill 调用名 |
| --- | --- | --- |
| [丝路目录](./ppt-chinese-lintel-contents/SKILL.md) | 门楣与花窗序号 | `ppt-chinese-lintel-contents` |
| [香港目录](./ppt-page-curl-contents/SKILL.md) | 翻页卷角与立体序号 | `ppt-page-curl-contents` |
| [夏日目录](./ppt-rotated-roundrect-contents/SKILL.md) | 旋转圆角矩形 | `ppt-rotated-roundrect-contents` |
| [京华目录](./ppt-half-ring-enso-contents/SKILL.md) | 半环扇区与圆相 | `ppt-half-ring-enso-contents` |
| [题瑞鹤图](./ppt-torn-band-contents/SKILL.md) | 撕纸条目录 | `ppt-torn-band-contents` |
| [一线风景](./ppt-blur-sharp-strip-contents/SKILL.md) | 虚化背景与清晰条带目录 | `ppt-blur-sharp-strip-contents` |
| [时光轨迹](./ppt-ellipse-arc-timeline-contents/SKILL.md) | 椭圆弧时间轴目录 | `ppt-ellipse-arc-timeline-contents` |
| [弧光掠影](./ppt-ellipse-cut-photo-contents/SKILL.md) | 椭圆切图目录 | `ppt-ellipse-cut-photo-contents` |
| [四幕序章](./ppt-quartered-big-number-contents/SKILL.md) | 四分大数字目录 | `ppt-quartered-big-number-contents` |
| [墨迹留影](./ppt-brush-stroke-photo-contents/SKILL.md) | 笔刷照片目录 | `ppt-brush-stroke-photo-contents` |
| [雾面视窗](./ppt-frosted-panel-contents/SKILL.md) | 磨砂面板目录 | `ppt-frosted-panel-contents` |
| [环游四章](./ppt-rotating-ring-agenda/SKILL.md) | 旋转圆环目录 | `ppt-rotating-ring-agenda` |
| [春野油画](./ppt-spring-landscape-agendas/SKILL.md) | 四款动态目录 | `ppt-spring-landscape-agendas` |
| [暗夜丛林](./ppt-jungle-frosted-glass-cards/SKILL.md) | 毛玻璃目录与正文卡片 | `ppt-jungle-frosted-glass-cards` |
| [题瑞鹤图](./ppt-torn-hole-section/SKILL.md) | 撕洞章节页 | `ppt-torn-hole-section` |
| [菱镜启章](./ppt-nested-diamonds-section/SKILL.md) | 嵌套菱形章节页 | `ppt-nested-diamonds-section` |
| [胡杨](./ppt-stepped-parallelograms-knockout-number/SKILL.md) | 渐变斜切章节页 | `ppt-stepped-parallelograms-knockout-number` |
| [四季工作计划](./ppt-seasonal-number-cube/SKILL.md) | 镂空编号与立方体翻页 | `ppt-seasonal-number-cube` |
| [数字镂空](./ppt-number-cutout-transition/SKILL.md) | 同图配准镂空大数字章节页 | `ppt-number-cutout-transition` |
| [四幕章节·数字抽拉](./ppt-number-drawer-morph/SKILL.md) | 数字轨道抽拉、正文垂直换位与背景平滑淡换 | `ppt-number-drawer-morph` |
| [匠心传承·非遗之美](./ppt-ink-scroll-agenda/SKILL.md) | 山景双轴展卷，书法封面平滑切换至五列竖排目录 | `ppt-ink-scroll-agenda` |
| [轨道滚动目录](./ppt-orbit-roll-agenda/SKILL.md) | 四分转盘与轨道章节条平滑上滚 | `ppt-orbit-roll-agenda` |
| [渐变抽拉目录](./ppt-blue-tab-drawer-morph/SKILL.md) | 五层蓝色章节卡、整卡右抽与侧签留位 | `ppt-blue-tab-drawer-morph` |
| [月漫云桥](./ppt-moonbridge-agenda/SKILL.md) | 四个编号依次右滑，文字同步擦入，云桥全景匀速横移 | `ppt-moonbridge-agenda` |
| [马年灯笼弹出目录](./ppt-lantern-pop-agenda/SKILL.md) | 四条缺角纸签逐次单击右滑，末端轻微回弹 | `ppt-lantern-pop-agenda` |
| [蓝橙滑动目录](./ppt-blue-orange-slide-agenda/SKILL.md) | 两行两列蓝色胶囊条，橙色编号逐次单击右滑，文字跟随擦入 | `ppt-blue-orange-slide-agenda` |
| [年度工作总结·动态导航栏](./ppt-folder-nav-morph/SKILL.md) | 文件夹式固定框架、梯度高亮与内容整组平滑右移 | `ppt-folder-nav-morph` |
| [科技蓝·四款高级目录](./ppt-tech-blue-four-agendas/SKILL.md) | 圆弧图标、镂空数字倒影、斜向笔刷、半透磨砂 | `ppt-tech-blue-four-agendas` |
| [最美中国行·交互导航](./ppt-glow-tab-travel-navigation/SKILL.md) | 六站发光圆形按钮、移动箭头与图文同步展开 | `ppt-glow-tab-travel-navigation` |
| [流体凹槽·交互式导航](./ppt-fluid-notch-navigation/SKILL.md) | 蓝色凹槽随五个导航按钮上下滑动，原生超链接任意跳转 | `ppt-fluid-notch-navigation` |
| [紫蓝双色·叠圆动态目录](./ppt-stacked-circle-agenda/SKILL.md) | 五层叠圆带阴影从左向右展开，编号与文字同步平移 | `ppt-stacked-circle-agenda` |

## 内容展示

| 风格 | 版式与动效 | Skill 调用名 |
| --- | --- | --- |
| [唐朝发展史](./ppt-wave-cutout-timeline/SKILL.md) | 波浪宣纸时间轴 | `ppt-wave-cutout-timeline` |
| [我的阿勒泰](./ppt-tilted-photo-wall/SKILL.md) | 斜排照片墙与渐变蒙版 | `ppt-tilted-photo-wall` |
| [企业介绍](./ppt-gradient-table-overlay/SKILL.md) | 十列渐变数据页 | `ppt-gradient-table-overlay` |
| [天津](./ppt-torn-paper-cutout-collage/SKILL.md) | 撕纸地标拼贴 | `ppt-torn-paper-cutout-collage` |
| [人间四季](./ppt-blurred-cards-sharp-overlay/SKILL.md) | 虚实竖卡与倒影 | `ppt-blurred-cards-sharp-overlay` |
| [非遗文化](./ppt-fish-scale-mosaic/SKILL.md) | 鱼鳞拼图 | `ppt-fish-scale-mosaic` |
| [盛夏始与秋林揽闲意](./ppt-grid-transparency-table/SKILL.md) | 七乘七渐变方格 | `ppt-grid-transparency-table` |
| [Cinematic Light](./ppt-film-strip-frame/SKILL.md) | 胶片三连画 | `ppt-film-strip-frame` |
| [故都之秋](./ppt-parallelogram-panels/SKILL.md) | 平行四边形四图 | `ppt-parallelogram-panels` |
| [浦东三十五年](./ppt-before-after-curl/SKILL.md) | 新旧翻页对比 | `ppt-before-after-curl` |
| [团队初见](./ppt-glass-trapezoid-people/SKILL.md) | 玻璃梯形人物卡 | `ppt-glass-trapezoid-people` |
| [林黛玉](./ppt-sine-band-rice-paper-figure/SKILL.md) | 曲线宣纸人物 | `ppt-sine-band-rice-paper-figure` |
| [荣誉长廊](./ppt-certificate-arc-wall/SKILL.md) | 弧形证书墙 | `ppt-certificate-arc-wall` |
| [故宫](./ppt-torn-edge-rice-paper-photo/SKILL.md) | 撕边宣纸与右侧大图 | `ppt-torn-edge-rice-paper-photo` |
| [画廊漫步](./ppt-oil-painting-arc-wall/SKILL.md) | 弧形油画墙 | `ppt-oil-painting-arc-wall` |
| [青碧三景](./ppt-glass-teal-triple-frame/SKILL.md) | 毛玻璃三联画 | `ppt-glass-teal-triple-frame` |
| [一景四说](./ppt-cross-frame/SKILL.md) | 十字相框 | `ppt-cross-frame` |
| [海棠映月](./ppt-quatrefoil-white-halo/SKILL.md) | 柔光花窗 | `ppt-quatrefoil-white-halo` |
| [题瑞鹤图](./ppt-vertical-torn-content/SKILL.md) | 竖向撕边图文 | `ppt-vertical-torn-content` |
| [绿野新貌](./ppt-3d-floor-green-parallelograms/SKILL.md) | 透视地面与斜切数据板 | `ppt-3d-floor-green-parallelograms` |
| [三色印象](./ppt-three-gradient-columns-intro/SKILL.md) | 渐变三栏图文 | `ppt-three-gradient-columns-intro` |
| [画映水光](./ppt-staggered-paintings-reflection/SKILL.md) | 错落画作与倒影 | `ppt-staggered-paintings-reflection` |
| [四景成环](./ppt-block-arc-four-tiles/SKILL.md) | 弧形四图 | `ppt-block-arc-four-tiles` |
| [五景连波](./ppt-concave-band-five-tiles/SKILL.md) | 内凹弧带五图 | `ppt-concave-band-five-tiles` |
| [光影八景](./ppt-trapezoid-2x4-wall/SKILL.md) | 双排梯形照片墙 | `ppt-trapezoid-2x4-wall` |
| [海报展厅](./ppt-isometric-poster-wall/SKILL.md) | 等轴透视海报墙 | `ppt-isometric-poster-wall` |
| [彩云之南](./ppt-curved-photo-wall/SKILL.md) | 弧面照片墙 | `ppt-curved-photo-wall` |
| [画中仙](./ppt-black-gold-person/SKILL.md) | 黑金斜切人物 | `ppt-black-gold-person` |
| [热血逐梦](./ppt-chevron-portrait-popout/SKILL.md) | V 型人物破框与分层入场 | `ppt-chevron-portrait-popout` |
| [腾讯](./ppt-clouds-through-building/SKILL.md) | 云朵穿楼简介 | `ppt-clouds-through-building` |
| [绿动未来](./ppt-side-white-fade-intro/SKILL.md) | 侧向白渐变介绍 | `ppt-side-white-fade-intro` |
| [天坛·曲纸叠影](./ppt-curved-rice-paper-layers/SKILL.md) | 书法题签与装饰图标 | `ppt-curved-rice-paper-layers` |
| [乡村人才](./ppt-gradient-cards-big-numbers/SKILL.md) | 渐变大数字卡片 | `ppt-gradient-cards-big-numbers` |
| [山河已秋](./ppt-donut-hook-photo-frames/SKILL.md) | 圆环横条相框 | `ppt-donut-hook-photo-frames` |
| [COOPERATIVE](./ppt-curved-logo-wall/SKILL.md) | 弧面标志墙 | `ppt-curved-logo-wall` |
| [沉默的荣耀·群像](./ppt-five-columns-people-gradient/SKILL.md) | 五栏人物竖条 | `ppt-five-columns-people-gradient` |
| [沉默的荣耀·列阵](./ppt-staggered-3d-cards-reflection/SKILL.md) | 透视人物卡与倒影 | `ppt-staggered-3d-cards-reflection` |
| [沉默的荣耀·剪影](./ppt-capsule-portraits-rice-paper/SKILL.md) | 错落胶囊人像 | `ppt-capsule-portraits-rice-paper` |
| [近代先驱](./ppt-ellipse-pinched-portrait-wall/SKILL.md) | 椭圆夹切人像墙 | `ppt-ellipse-pinched-portrait-wall` |
| [颐和园](./ppt-gold-arc-cascade-photos/SKILL.md) | 金色弧带叠放照片 | `ppt-gold-arc-cascade-photos` |
| [人物年谱](./ppt-black-gold-wave-person-timeline/SKILL.md) | 黑金粒子波浪时间轴 | `ppt-black-gold-wave-person-timeline` |
| [人物轮盘](./ppt-rotating-quadrant-morph/SKILL.md) | 缺角圆旋转介绍 | `ppt-rotating-quadrant-morph` |
| [四大名著](./ppt-pendant-spotlight-reveal/SKILL.md) | 吊灯聚光展陈 | `ppt-pendant-spotlight-reveal` |
| [成都五大景点](./ppt-horizontal-photo-strip-morph/SKILL.md) | 弧形标题与横向相册 | `ppt-horizontal-photo-strip-morph` |
| [公司发展历程](./ppt-viaduct-timeline/SKILL.md) | 高架桥金线时间轴 | `ppt-viaduct-timeline` |
| [牛大来与峨眉山](./ppt-curved-mask-reveal/SKILL.md) | 曲线开幕 | `ppt-curved-mask-reveal` |
| [趣味字谜](./ppt-riddle-reveal-cards/SKILL.md) | 单击翻牌揭晓 | `ppt-riddle-reveal-cards` |
| [在姥姥家的夏天](./ppt-summer-filmstrip-morph/SKILL.md) | 胶片相册 | `ppt-summer-filmstrip-morph` |
| [红楼梦](./ppt-portrait-scroll-morph/SKILL.md) | 四人画卷竖幅展开 | `ppt-portrait-scroll-morph` |
| [五朝山河画卷](./ppt-dynasty-card-flip/SKILL.md) | 横向翻牌 | `ppt-dynasty-card-flip` |
| [小熊邀请函](./ppt-envelope-invitation/SKILL.md) | 单击开信 | `ppt-envelope-invitation` |
| [竹影映月](./ppt-bamboo-moon-panels/SKILL.md) | 五幅交错飞入 | `ppt-bamboo-moon-panels` |
| [唐代诗人](./ppt-twin-panel-flip/SKILL.md) | 双扇翻牌 | `ppt-twin-panel-flip` |
| [中华神话故事](./ppt-myth-accordion/SKILL.md) | 国风折页 | `ppt-myth-accordion` |
| [AI 发展历程·全景推进](./ppt-panoramic-push-timeline/SKILL.md) | 跨页全景时间轴 | `ppt-panoramic-push-timeline` |
| [AI 发展历程·星空波浪](./ppt-starry-wave-timeline/SKILL.md) | 星空匀速右移与节点淡入 | `ppt-starry-wave-timeline` |
| [世界杯球星图鉴](./ppt-stadium-player-rise/SKILL.md) | 单页人物起落与简介淡入 | `ppt-stadium-player-rise` |
| [人物登场·聚光阵容](./ppt-player-spotlight-fade/SKILL.md) | 固定站位、逐人点亮与资料淡入 | `ppt-player-spotlight-fade` |
| [世界共书·墨韵飘香](./ppt-golden-scroll-gallery/SKILL.md) | 国风滚动长卷与单图匀速横移 | `ppt-golden-scroll-gallery` |
| [天坛·红墙银杏](./ppt-layered-rice-paper-curve/SKILL.md) | 朱红标题与圆角标签 | `ppt-layered-rice-paper-curve` |
| [像素留白｜棋盘切换](./ppt-pixel-grid-checker/SKILL.md) | 7×5 取色方格与跨页棋盘 | `ppt-pixel-grid-checker` |
| [不负春光](./ppt-drawer-reveal/SKILL.md) | 双页抽拉介绍与曲面遮片 | `ppt-drawer-reveal` |
| [青春不散场](./ppt-curved-photo-wall-fly-in/SKILL.md) | 5×6 弧面照片墙飞入 | `ppt-curved-photo-wall-fly-in` |
| [湖岸流光发展时间轴](./ppt-lakeside-light-trail-timeline/SKILL.md) | 沿湖岸公路移动的白色拖尾与八组里程碑淡入 | `ppt-lakeside-light-trail-timeline` |
| [千里江山图·撕纸山水](./ppt-torn-paper-blue-green-landscape/SKILL.md) | 卷边封面、横向目录、开窗分章目录与竖向撕纸正文 | `ppt-torn-paper-blue-green-landscape` |
| [季度增长·立体柱状图](./ppt-quarter-prism-reveal/SKILL.md) | 单页四组立体柱与数据卡同步擦入 | `ppt-quarter-prism-reveal` |
| [帕特农神庙](./ppt-parthenon-knockout-float/SKILL.md) | 固定建筑全景，渐变镂空标题与说明同步浮入 | `ppt-parthenon-knockout-float` |
| [唐代诗人翻页册](./ppt-poet-book-page-curl/SKILL.md) | 左页画像、右页生平与代表作，单击双页卷曲翻书 | `ppt-poet-book-page-curl` |
| [年度风景点](./ppt-isometric-photo-conveyor/SKILL.md) | 三排等距浮板反向斜滚与返程 | `ppt-isometric-photo-conveyor` |
| [长安夜话](./ppt-hexagon-gallery-morph/SKILL.md) | 六面透视图卡、环绕转场与自动归位 | `ppt-hexagon-gallery-morph` |
| [合照聚光·逐人介绍](./ppt-team-spotlight-morph/SKILL.md) | 固定合照与圆角亮窗平滑横移 | `ppt-team-spotlight-morph` |
| [我们的旅行画布](./ppt-isometric-gallery-zoom/SKILL.md) | 立体图卡点选放大与文字上浮 | `ppt-isometric-gallery-zoom` |
| [企业荣誉](./ppt-certificate-shelf-scroll/SKILL.md) | 双层证书展台反向滚动 | `ppt-certificate-shelf-scroll` |
| [搜索框逐行显现](./ppt-search-bar-line-reveal/SKILL.md) | 标题栏淡入、半透明面板向下展开，正文逐行擦入 | `ppt-search-bar-line-reveal` |
| [世界历史时间轴](./ppt-counter-slide-timeline/SKILL.md) | 五个时间节点，背景与文字沿原生路径反向滑动 | `ppt-counter-slide-timeline` |
| [三矩形产品展示](./ppt-three-panel-accordion-morph/SKILL.md) | 三栏手风琴平滑切换、标题旋转及图片缩放 | `ppt-three-panel-accordion-morph` |
| [文化寻宝·课堂闯关](./ppt-classroom-quest-map/SKILL.md) | 国风五关地图、角色移动、纸笺任务与盖章宝石奖励 | `ppt-classroom-quest-map` |
| [四季山色·流体图文切换](./ppt-fluid-capsule-morph/SKILL.md) | 同图取样浮雕胶囊错落升降、背景淡换及文字上滚 | `ppt-fluid-capsule-morph` |
| [机械艺术·点击放大](./ppt-click-focus-zoom/SKILL.md) | 四热点任意点选、图文同步缩放并返回总览 | `ppt-click-focus-zoom` |
| [十瓣花语](./ppt-spinning-flower-morph/SKILL.md) | 银白花瓣旋转绽放与十组文字渐显 | `ppt-spinning-flower-morph` |
| [曲线团队介绍](./ppt-curved-team-rise/SKILL.md) | 黑白六栏弧面肖像与红色渐变图文卡逐人飞入 | `ppt-curved-team-rise` |
| [念奴娇·动态古卷](./ppt-poetry-scroll-unroll/SKILL.md) | 双轴由中央展开、卷面倾落与竖排诗词悬浮 | `ppt-poetry-scroll-unroll` |
| [2024—2031 转盘时间轴](./ppt-turntable-timeline/SKILL.md) | 旋转刻度盘、固定指针、文字竖滚与背景横移 | `ppt-turntable-timeline` |
| [世界六站·杂志式多图轮播](./ppt-magazine-carousel/SKILL.md) | 圆形缩略图滚动放大、五条光窗错动、背景与文案同步更换 | `ppt-magazine-carousel` |
| [年度营收·高级圆柱数据对比](./ppt-native-cylinder-comparison/SKILL.md) | 原生蓝绿圆柱簇状图、圆角面板与自动同步 KPI | `ppt-native-cylinder-comparison` |
| [农产品产出·圆柱增长与数字滚轮](./ppt-cylinder-reel-progress/SKILL.md) | 渐变圆柱逐根生长、双位数字滚动及五阶段说明同步切换 | `ppt-cylinder-reel-progress` |
| [一张合照·人物镜头缩放](./ppt-group-photo-camera-zoom/SKILL.md) | 同一合照镜头推近和横移、四角取景框与半透明人物信息卡 | `ppt-group-photo-camera-zoom` |
| [英语课堂·六色记事本](./ppt-notebook-tab-pullout/SKILL.md) | 六色标签原生抽拉、正文逐字浮现、左右页图文入场 | `ppt-notebook-tab-pullout` |
| [山河六站·网页式交互轮播](./ppt-web-card-carousel/SKILL.md) | 竖向节点与左右箭头任意选图、圆角图卡滑动放大与首尾循环 | `ppt-web-card-carousel` |
| [中国四城·罗盘变形过渡](./ppt-compass-city-morph/SKILL.md) | 半屏图片条横移、同色半圆遮罩与罗盘逆时针转动、文字淡换 | `ppt-compass-city-morph` |
| [共度时光·双向胶片滚动](./ppt-dual-filmstrip-scroll/SKILL.md) | 上下双排照片反向匀速滚动、固定胶片孔与书法逐字渐显 | `ppt-dual-filmstrip-scroll` |
| [珍稀鸟类·四色卡片抽拉](./ppt-gradient-card-pullout/SKILL.md) | 四栏渐变卡逐张向上抽拉，标签固定与透明主体同步升起 | `ppt-gradient-card-pullout` |
| [六一儿童节·复古电视轮播](./ppt-retro-tv-photo-carousel/SKILL.md) | 照片旋转退出、缩略图放大入电视，背景随图变色 | `ppt-retro-tv-photo-carousel` |
| [宋风街市·动态放大镜](./ppt-moving-magnifier/SKILL.md) | 可移动镜框、真实局部放大与说明卡切换 | `ppt-moving-magnifier` |
| [二十四节气·四季书签抽拉](./ppt-season-bookmark-pullout/SKILL.md) | 渐变凹口书签固定，四张圆角图片逐条向右抽出 | `ppt-season-bookmark-pullout` |
| [森林考察队·互动抽屉](./ppt-interactive-character-drawer/SKILL.md) | 四色标签任意点选、字窗与人物抽拉和原路返回 | `ppt-interactive-character-drawer` |
| [李白·将进酒曲面长卷](./ppt-poetry-highlight-scroll/SKILL.md) | 上下宣纸弧形遮罩、竖排诗词匀速滚过固定高亮窗 | `ppt-poetry-highlight-scroll` |
| [非遗四川·四分圆环](./ppt-four-sector-heritage-wheel/SKILL.md) | 黑底圆环放大、四扇区逆时针轮转、背景换色与图文横移 | `ppt-four-sector-heritage-wheel` |
| [杜甫·开口自我介绍微课](./ppt-speaking-poet-microclass/SKILL.md) | 仅在明确要求嵌入视频时使用，人物口型与竖排字幕同步 | `ppt-speaking-poet-microclass` |
| [人物介绍·姓名镂空抽拉](./ppt-knockout-name-panel-morph/SKILL.md) | 固定全幅人物照，黑板真镂空姓名与资料整体滑入收回 | `ppt-knockout-name-panel-morph` |
| [森林考察队·火轮指针人物轮播](./ppt-flame-pointer-character-carousel/SKILL.md) | 指针顺时针转动、选中头像放大、人物及文字纵向同步切换 | `ppt-flame-pointer-character-carousel` |
| [裸眼3D·主体突破笔记本屏幕](./ppt-laptop-screen-popout/SKILL.md) | 固定电脑屏框与景色，透明主体放大越框、图文显现 | `ppt-laptop-screen-popout` |
| [活页绘本·双页卷曲翻页](./ppt-ringbinder-calendar-pagecurl/SKILL.md) | 金属环扣、绘本日历及原生双页卷曲转场 | `ppt-ringbinder-calendar-pagecurl` |
| [古风曲面·华丽人物出场](./ppt-ancient-curve-character-reveal/SKILL.md) | 双曲面遮罩分离、古画渐显、人物与片名联动入场 | `ppt-ancient-curve-character-reveal` |
| [团队人物·放大聚光轮播](./ppt-team-spotlight-scale-morph/SKILL.md) | 当前全彩人物等比放大，其余灰化缩小，资料同步切换 | `ppt-team-spotlight-scale-morph` |
| [国风斜切·极限平滑换位](./ppt-diagonal-triple-panel-morph/SKILL.md) | 三块斜切面板展开与镜像反向换位，题名图文联动 | `ppt-diagonal-triple-panel-morph` |
| [乡村振兴·人物立体站起](./ppt-editor-plane-person-popout/SKILL.md) | 演示编辑器平面下沉、透明人物站起放大、左侧图文显现 | `ppt-editor-plane-person-popout` |
| [舞台聚光灯·人物轮播](./ppt-stage-spotlight-character-carousel/SKILL.md) | 候场人物逐一放大变亮进入固定聚光圈，资料同步切换 | `ppt-stage-spotlight-character-carousel` |
| [年度荣誉·透视图文滚动轮播](./ppt-perspective-awards-scroll/SKILL.md) | 倾斜白边照片与倒影、图文同步20秒匀速左移 | `ppt-perspective-awards-scroll` |
