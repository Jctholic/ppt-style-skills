# 配图来源与教程记录

[返回风格库](./README.md)

分享制作方法时，可沿用各技能中的版式与动画参数。分发含图片的模板前，请先看下表。教程链接用于说明设计参考，图片来源和许可另列。换图后请在备注中写明作者、出处、许可及所做的修改，并保留随附的字体许可文件。

## 来源、实现与分发范围

本文件记录图片和设计参考。开发新技能时，请另行记录代码、Agent 指令、手工设计、AI 辅助和测试。引文、AI 生成说明和仓库提交记录本身都不能确定完整的授权范围。请按[制作与分发流程](./docs/skill-development.md)分别检查拟提供的工具和示例。

[折扇生成器](./ppt-folding-fan-morph/technical-package.json)的两份预设只用原生扇片和色标。下表中的荷塘与白鹤属于此前的模板示例，独立技术包不含这套插画和旧模板。

## 教程参考与旧素材核查

教程署名说明哪些作品启发了技能。部分旧模板仍保留具体构图、位置或动作顺序，发布前需逐例对照原作。未完成此项核查的模板不应列作已获商业许可的成品。作者对未标注配图的 AI 生成说明只涉及配图来源。

[旧版](https://github.com/Jctholic/ppt-style-skills/tree/4a141400224647fa35ec297a1c917e074b615f53)的世界历史时间轴、搜索框逐行显现、蓝橙滑动目录、马年灯笼弹出目录和月漫云桥明确提到使用教程画面。现已重做背景和相关画面。搜索框另有两个来源未单列的旧图标，现已改为可编辑路径。

在仓库根目录运行 `python3 tools/check_media.py`，可复查所有 PPTX 包内媒体与这五份旧模板中 13 个文件的 SHA-256。添加 `--csv 新文件.csv` 可导出清单。匹配检测覆盖未在页面显示的媒体，无法识别重新编码、二次裁切或相近的构图，也不判断授权。检查对象是当前文件，旧提交仍保留历史版本。

## 作者补充确认的配图（16 项）

仓库作者确认，原先未标注来源的示例配图均由本人使用 AI 生成。下表列出本次补充说明的模板。表中只记录图片来源，字体、诗文和参考教程另按各自的署名记录处理。

| 技能 | AI 生成的示例配图 |
| --- | --- |
| [帕特农神庙 · 渐变镂空浮入](./ppt-parthenon-knockout-float/SKILL.md) | 帕特农神庙底图 |
| [唐代诗人翻页册](./ppt-poet-book-page-curl/SKILL.md) | 三页诗人配图 |
| [千里江山图 · 撕纸山水](./ppt-torn-paper-blue-green-landscape/SKILL.md) | 青绿山水插画 |
| [花影琉璃 · Bloomlight](./ppt-bloomlight-glass-cover/SKILL.md) | 花卉原图 |
| [乡村振兴 · 斜窗显色](./ppt-harvest-diagonal-reveal/SKILL.md) | 乡村人物配图 |
| [知寒栖花 · 四叶花窗](./ppt-quatrefoil-pan-cover/SKILL.md) | 四叶窗下的横向花卉长图 |
| [逆光而行 · 蓄力成长](./ppt-split-knockout-cover/SKILL.md) | 山景配图 |
| [单击热点 → 放大局部 → 返回总览](./ppt-click-focus-zoom/SKILL.md) | 红金机械人物原图 |
| [流体凹槽式交互导航（P0072）](./ppt-fluid-notch-navigation/SKILL.md) | 两张内嵌业务配图 |
| [立体图卡缩放｜旅行画布](./ppt-isometric-gallery-zoom/SKILL.md) | 五组城市图片 |
| [P0081 高级圆柱数据对比](./ppt-native-cylinder-comparison/SKILL.md) | 蓝色和绿色圆柱填充图 |
| [动态古卷·念奴娇](./ppt-poetry-scroll-unroll/SKILL.md) | 水墨背景和透明卷轴杆 |
| [科技蓝 · 四款高级目录](./ppt-tech-blue-four-agendas/SKILL.md) | 城市配图 |
| [转盘时间轴](./ppt-turntable-timeline/SKILL.md) | 城市全景图 |
| [双片幕布开场](./ppt-two-panel-curtain-reveal/SKILL.md) | 云海背景和两张含数字的褶皱幕布 |
| [匠心传承 · 非遗之美](./ppt-ink-scroll-agenda/SKILL.md) | 山水卷轴配图 |

## 已更换的示例（12 项）

下列模板使用新生成的 AI 插画。人物和故事均为虚构示例。历史场景只用于帮助理解时间节点。

| 技能 | 本次更新 | 模板 |
| --- | --- | --- |
| [世界历史时间轴](./ppt-counter-slide-timeline/SKILL.md) | 五幅历史场景，按时间轴顺序重新拼接 | [template.pptx](./ppt-counter-slide-timeline/assets/template.pptx) |
| [搜索框逐行显现](./ppt-search-bar-line-reveal/SKILL.md) | 庐山瀑布与客轮插画，两个图标改为原生可编辑路径，保留史料链接 | [template.pptx](./ppt-search-bar-line-reveal/assets/template.pptx) |
| [火轮指针·人物轮播](./ppt-flame-pointer-character-carousel/SKILL.md) | 四位考察队员、头像与人物简介 | [template.pptx](./ppt-flame-pointer-character-carousel/assets/template.pptx) |
| [一张合照的镜头缩放人物介绍（P0070）](./ppt-group-photo-camera-zoom/SKILL.md) | 五人合照、镜头焦点和信息卡 | [template.pptx](./ppt-group-photo-camera-zoom/assets/template.pptx) |
| [森林考察队｜交互式抽屉](./ppt-interactive-character-drawer/SKILL.md) | 林地海报、四张透明角色图及对应文案 | [template.pptx](./ppt-interactive-character-drawer/assets/template.pptx) |
| [记事本抽拉标签（P0065）](./ppt-notebook-tab-pullout/SKILL.md) | 六张头像、英语故事和课堂提问 | [template.pptx](./ppt-notebook-tab-pullout/assets/template.pptx) |
| [舞台聚光灯 · 人物轮播](./ppt-stage-spotlight-character-carousel/SKILL.md) | 六张全身图、候场位置与介绍 | [template.pptx](./ppt-stage-spotlight-character-carousel/assets/template.pptx) |
| [合照聚光·逐人介绍（P0122）](./ppt-team-spotlight-morph/SKILL.md) | 合照、五处聚光窗位置和成员资料 | [template.pptx](./ppt-team-spotlight-morph/assets/template.pptx) |
| [蓝橙滑动目录](./ppt-blue-orange-slide-agenda/SKILL.md) | 建筑横幅与可编辑的中英文标题 | [template.pptx](./ppt-blue-orange-slide-agenda/assets/template.pptx) |
| [马年灯笼弹出目录](./ppt-lantern-pop-agenda/SKILL.md) | 灯笼、竹叶、配套遮罩和四条新祝词 | [template.pptx](./ppt-lantern-pop-agenda/assets/template.pptx) |
| [月漫云桥](./ppt-moonbridge-agenda/SKILL.md) | 月色、云海与石桥全景 | [template.pptx](./ppt-moonbridge-agenda/assets/template.pptx) |
| [人物登场｜阵容逐个点亮](./ppt-player-spotlight-fade/SKILL.md) | 五位虚构球员及配套暗场图，球衣无队徽 | [player-spotlight-template.pptx](./ppt-player-spotlight-fade/assets/player-spotlight-template.pptx) |

## 已有制作记录和署名的配图（14 项）

下表中有 13 项为 AI 生成示例，另有 1 项使用署名摄影作品。四城罗盘的摄影署名已与 Wikimedia Commons 各原图页核对，单独分发 PPTX 时也请保留备注。

| 技能 | 已有记录 |
| --- | --- |
| [曲面照片墙飞入](./ppt-curved-photo-wall-fly-in/SKILL.md) | 30 张校园场景 |
| [双页抽拉介绍页](./ppt-drawer-reveal/SKILL.md) | 花束插画 |
| [同轴折扇展开](./ppt-folding-fan-morph/SKILL.md) | 荷塘与白鹤插画 |
| [缺角金边镂空封面](./ppt-gold-notched-windows/SKILL.md) | 园林插画 |
| [四城罗盘变形过渡](./ppt-compass-city-morph/SKILL.md) | [四张城市照片的作者、原图和许可](./ppt-compass-city-morph/assets/PHOTO-CREDITS.md) |
| [共度时光 · 双向胶片滚动](./ppt-dual-filmstrip-scroll/SKILL.md) | 生成的旅行示意图 |
| [乡村振兴 · 人物立体站起](./ppt-editor-plane-person-popout/SKILL.md) | AI 生成人物与田野，模拟编辑器界面 |
| [四色卡片抽拉 · 珍稀鸟类](./ppt-gradient-card-pullout/SKILL.md) | 生成的背景与鸟类插画 |
| [三维斜向照片墙](./ppt-isometric-photo-conveyor/SKILL.md) | 生成的照片墙示意图 |
| [六一儿童节 · 复古电视照片轮播](./ppt-retro-tv-photo-carousel/SKILL.md) | 生成的虚构儿童场景 |
| [三矩形手风琴展示](./ppt-three-panel-accordion-morph/SKILL.md) | 生成的手机概念图 |
| [网页式多图交互轮播](./ppt-web-card-carousel/SKILL.md) | AI 生成的风景插图 |
| [数字镂空章节页](./ppt-number-cutout-transition/SKILL.md) | 数字窗口与背景概念图 |
| [四幕数字抽拉](./ppt-number-drawer-morph/SKILL.md) | 四幅章节背景 |

## 教程原链接待补（22 项）

下列链接指向仓库内的制作记录，可用于追溯参数。原演示作者与发布地址尚未查明。找到原帖后，请在对应技能的参考来源中补上作者、作品名与链接。

| 技能 | 仓库记录 |
| --- | --- |
| [竹影映月｜五幅交错飞入](./ppt-bamboo-moon-panels/SKILL.md) | [制作记录 #24](https://github.com/Jctholic/ppt-style-skills/pull/24) |
| [牛大来与峨眉山｜曲线开幕](./ppt-curved-mask-reveal/SKILL.md) | [制作记录 #8](https://github.com/Jctholic/ppt-style-skills/pull/8) |
| [五朝山河画卷｜横向翻牌](./ppt-dynasty-card-flip/SKILL.md) | [制作记录 #20](https://github.com/Jctholic/ppt-style-skills/pull/20) |
| [小熊邀请函｜单击开信](./ppt-envelope-invitation/SKILL.md) | [制作记录 #22](https://github.com/Jctholic/ppt-style-skills/pull/22) |
| [成都五大景点｜弧形标题与横向相册](./ppt-horizontal-photo-strip-morph/SKILL.md) | [制作记录 #4](https://github.com/Jctholic/ppt-style-skills/pull/4) |
| [湖岸流光发展时间轴](./ppt-lakeside-light-trail-timeline/SKILL.md) | [制作记录 c4264d9](https://github.com/Jctholic/ppt-style-skills/commit/c4264d91d72528b3881f9044fca9b497536a6bf3) |
| [红楼梦｜四人画卷竖幅展开](./ppt-portrait-scroll-morph/SKILL.md) | [制作记录 #18](https://github.com/Jctholic/ppt-style-skills/pull/18) |
| [趣味字谜｜单击翻牌揭晓](./ppt-riddle-reveal-cards/SKILL.md) | [制作记录 #9](https://github.com/Jctholic/ppt-style-skills/pull/9) |
| [人物轮盘｜缺角圆旋转介绍](./ppt-rotating-quadrant-morph/SKILL.md) | [制作记录 #1](https://github.com/Jctholic/ppt-style-skills/pull/1) |
| [世界杯球星图鉴｜单页人物起落](./ppt-stadium-player-rise/SKILL.md) | [制作记录 e9cf045](https://github.com/Jctholic/ppt-style-skills/commit/e9cf045df07efbaa5dd9100ac00ec1498f7aa150) |
| [唐代诗人｜双扇翻牌](./ppt-twin-panel-flip/SKILL.md) | [制作记录 b701386](https://github.com/Jctholic/ppt-style-skills/commit/b701386092c1c016fccb729bb84d3fa87de92021) |
| [公司发展历程｜高架桥金线时间轴](./ppt-viaduct-timeline/SKILL.md) | [制作记录 #6](https://github.com/Jctholic/ppt-style-skills/pull/6) |
| [东方美学与敦煌｜双折扇开场](./ppt-dual-folding-fan/SKILL.md) | [制作记录 #16](https://github.com/Jctholic/ppt-style-skills/pull/16) |
| [荷塘月色｜卷纸开窗](./ppt-lotus-paper-window/SKILL.md) | [制作记录 #7](https://github.com/Jctholic/ppt-style-skills/pull/7) |
| [奔赴山海，不负热爱｜山巅视差开场](./ppt-mountain-parallax-morph/SKILL.md) | [制作记录 #23](https://github.com/Jctholic/ppt-style-skills/pull/23) |
| [携手并进 共创辉煌｜照片循环飞出](./ppt-radial-photo-zoom/SKILL.md) | [制作记录 #21](https://github.com/Jctholic/ppt-style-skills/pull/21) |
| [四季字窗｜春夏秋冬汉字透景](./ppt-seasonal-glyph-window/SKILL.md) | [制作记录 #19](https://github.com/Jctholic/ppt-style-skills/pull/19) |
| [丝绸之路｜撕纸长卷](./ppt-torn-paper-panorama/SKILL.md) | [制作记录 #13](https://github.com/Jctholic/ppt-style-skills/pull/13) |
| [暗夜丛林｜毛玻璃目录与正文卡片](./ppt-jungle-frosted-glass-cards/SKILL.md) | [制作记录 #12](https://github.com/Jctholic/ppt-style-skills/pull/12) |
| [环游四章｜旋转圆环目录](./ppt-rotating-ring-agenda/SKILL.md) | [制作记录 #3](https://github.com/Jctholic/ppt-style-skills/pull/3) |
| [四季工作计划｜镂空编号与立方体翻页](./ppt-seasonal-number-cube/SKILL.md) | [制作记录 #10](https://github.com/Jctholic/ppt-style-skills/pull/10) |
| [春野油画｜四款动态目录](./ppt-spring-landscape-agendas/SKILL.md) | [制作记录 #11](https://github.com/Jctholic/ppt-style-skills/pull/11) |

## 已登记的教程（27 项）

下列条目沿用说明或备注中的原链接。短链接可能失效，署名以现存记录为限。

| 技能 | 参考内容 | 教程 |
| --- | --- | --- |
| [V 型人物破框入场](./ppt-chevron-portrait-popout/SKILL.md) | V 型裁切和人物破框的层次 | [豚胖胖的 PPT](https://xhslink.com/o/65cm7JhVQOd) |
| [立体柱体与数据卡同步擦入](./ppt-quarter-prism-reveal/SKILL.md) | 立体柱与数据卡的同步擦入 | [豚胖胖的 PPT](https://xhslink.com/o/1VmLL3Wc5jB) |
| [古风曲面 · 华丽人物出场](./ppt-ancient-curve-character-reveal/SKILL.md) | 曲面开场与人物入场顺序 | [豚胖胖的 PPT](https://xhslink.com/o/7Taihg030I1) |
| [渐变抽拉目录｜P0124](./ppt-blue-tab-drawer-morph/SKILL.md) | 渐变标签的抽拉与换位 | [豚胖胖的 PPT](https://xhslink.com/o/A5C8uW2Eh8e) |
| [文化寻宝 · 五关课堂闯关](./ppt-classroom-quest-map/SKILL.md) | 五关地图的交互结构 | [豚胖胖的 PPT](https://xhslink.com/o/j0GalK6Kv8) |
| [曲线团队介绍·单页逐人飞入](./ppt-curved-team-rise/SKILL.md) | 六栏人像沿曲线依次入场的节奏 | [教程链接](https://xhslink.com/o/91nptWeGPdT) |
| [P0078 圆柱进度与数字滚轮](./ppt-cylinder-reel-progress/SKILL.md) | 圆柱填充与滚轮读数的同步变化 | [豚胖胖的 PPT](https://xhslink.com/o/4ZaPpPRwx8K) |
| [国风斜切 · 极限平滑换位](./ppt-diagonal-triple-panel-morph/SKILL.md) | 斜切画面的跨页换位 | [感觉鹿 PPT](https://xhslink.com/o/84Kc2VTarya) |
| [四季山色 · 流体图文切换](./ppt-fluid-capsule-morph/SKILL.md) | 五根胶囊与正文同步移动的方式 | [豚胖胖的 PPT](https://xhslink.com/o/qut5XQpR2Q) |
| [年度工作总结 · 动态导航栏](./ppt-folder-nav-morph/SKILL.md) | 文件夹标签和正文的切换方向 | [豚胖胖的 PPT](https://xhslink.com/o/3r4PCejii8L) |
| [非遗四川｜四分圆环转场](./ppt-four-sector-heritage-wheel/SKILL.md) | 四分圆环的旋转和图像朝向 | [豚胖胖的 PPT](https://xhslink.com/o/CsSzYdeJ8O) |
| [最美中国行·发光导航交互](./ppt-glow-tab-travel-navigation/SKILL.md) | 发光图标与景点页的跳转方式 | [教程链接](https://xhslink.com/o/AFO51hP7ogT) |
| [六面透视轮播｜长安夜话](./ppt-hexagon-gallery-morph/SKILL.md) | 六面图组的透视与归位 | [豚胖胖的 PPT](https://xhslink.com/o/8Was7I0rzZX) |
| [人物介绍 · 姓名镂空抽拉](./ppt-knockout-name-panel-morph/SKILL.md) | 姓名镂空和面板抽拉 | [豚胖胖的 PPT](https://xhslink.com/o/3dNw9IbVAE8) |
| [裸眼 3D · 主体突破笔记本屏幕](./ppt-laptop-screen-popout/SKILL.md) | 主体与屏幕边框的前后关系 | [豚胖胖的 PPT](https://xhslink.com/o/9g2tN9tdqk6) |
| [P0082 杂志式多图轮播](./ppt-magazine-carousel/SKILL.md) | 圆形取景与图文轮播 | [豚胖胖的 PPT](https://xhslink.com/o/6DpQsX0p9mL) |
| [动态放大镜 · 宋风街市与寻宝地图](./ppt-moving-magnifier/SKILL.md) | 放大镜的倍率与移动路径 | [豚胖胖的 PPT](https://xhslink.com/o/8ZS1ftkpJCS) |
| [轨道滚动目录｜P0128](./ppt-orbit-roll-agenda/SKILL.md) | 编号沿轨道滚动的节奏 | [豚胖胖的 PPT](https://xhslink.com/o/7ItP4TMyI8E) |
| [年度荣誉 · 透视图文滚动轮播](./ppt-perspective-awards-scroll/SKILL.md) | 透视图卡与倒影的滚动方式 | [感觉鹿 PPT](https://xhslink.com/o/6eT2Z9VyenO) |
| [李白《将进酒》｜曲面长卷滚动](./ppt-poetry-highlight-scroll/SKILL.md) | 诗文长卷与固定亮窗的相对位置 | [豚胖胖的 PPT](https://xhslink.com/o/76jxXo15uJT) |
| [活页绘本·双页卷曲翻页](./ppt-ringbinder-calendar-pagecurl/SKILL.md) | 双页卷曲方向和书页层次 | [豚胖胖的 PPT](https://xhslink.com/o/9oODPMUBWrA) |
| [乡村振兴·双波浪渐变封面](./ppt-rural-wave-cover/SKILL.md) | 双波带裁图与渐变叠放 | [豚胖胖的 PPT](https://xhslink.com/o/u52wQ2gn6k) |
| [二十四节气 · 四季书签抽拉](./ppt-season-bookmark-pullout/SKILL.md) | 四季书签依次展开的顺序 | [豚胖胖的 PPT](https://xhslink.com/o/9MCjkCtBoM0) |
| [杜甫开口微课](./ppt-speaking-poet-microclass/SKILL.md) | 人物讲述与竖排字幕的同步方式 | [豚胖胖的 PPT](https://xhslink.com/o/64Lw7lEvv3s) |
| [动态花语：银白花瓣旋转展开](./ppt-spinning-flower-morph/SKILL.md) | 花瓣绕中心旋转展开的方式 | [教程链接](https://xhslink.com/o/1N8JSDfxHQh) |
| [紫蓝双色叠圆动态目录（P0052）](./ppt-stacked-circle-agenda/SKILL.md) | 叠圆位置和入场节奏 | [豚胖胖的 PPT](https://xhslink.com/o/6RM31EsBopE) |
| [团队人物 · 放大聚光轮播](./ppt-team-spotlight-scale-morph/SKILL.md) | 放大、聚光与灰度切换的配合 | [感觉鹿 PPT](https://xhslink.com/o/Ra6GL0Y9nM) |
