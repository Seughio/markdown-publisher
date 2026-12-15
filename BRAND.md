[项目首页](README.zh-CN.md)　·　[English](README.md)　·　[资产目录与重建](brand/README.md)　·　[来源与许可](brand/SOURCES.md)

# Markdown Publisher 品牌规范

*Editorial elegance. Engineering precision.*

[![Markdown Publisher 品牌总览，含展开书页标志、字体、色彩、出版物和两条出版路径](docs/brand/board.png)](docs/brand/board.png)

**Markdown Publisher** 始终分写，两个词的首字母大写。横幅副标题用 *From Markdown to Publication.*，完整标志下方用 **OPEN SOURCE PUBLISHING**。命令行程序写作 `mdpub`，在正文和代码中保留小写。

品牌图版用于项目介绍、文档导航和传播。PDF 有各自的阅读目的和排版规则。品牌更新只调整图版、说明和外部装帧，保留出版引擎、模板、字体回退及 Skill 原样。

## 书标

[![书标的正色、反白、构造留白、简化形式及功能图标](docs/brand/standards.png)](docs/brand/standards.png)

最下方是有厚度的封壳。向上三层书页依次内收，纸缝在书脊处汇拢。中央 M 的粗斜笔偏左，细回笔向右收起。上下两段书缝在字母前断开。保留母版中的字形与负空间，避免用键入的 M 替换、对称复制半个字母或给全图加描边。

| 场景 | 建议显示宽度 | 直接使用 |
| --- | --- | --- |
| 扉页、项目介绍 | 320 px 起 | [完整组合](brand/identity/lockup.svg) · [单色](brand/identity/lockup-mono.svg) · [反白](brand/identity/lockup-reverse.svg) |
| 页眉、横向署名 | 380 px 起 | [横排](brand/identity/signature.svg) |
| 栏头、狭长署名 | 120 px 起 | [紧凑组合](brand/identity/compact.svg) |
| 独立书标 | 64 px 起 | [正色](brand/identity/mark.svg) · [单色](brand/identity/mark-mono.svg) · [反白](brand/identity/mark-reverse.svg) |
| 账号头像 | 40 px 起 | [方形 SVG](brand/identity/avatar.svg) · [1280 px PNG](brand/identity/avatar.png) |
| 小图标 | 16 至 63 px | [简化书标](brand/identity/small.svg) · [深底站点图标](brand/identity/favicon.svg) · [16](brand/identity/favicon-16.png) / [24](brand/identity/favicon-24.png) / [32](brand/identity/favicon-32.png) / [48](brand/identity/favicon-48.png) px |

**留白按书宽计算。** 完整书标的画框为 512 × 332 单位，四周各留 64 单位。若书宽为 192 px，则四周各留 24 px。组合标志以内部书标的宽度取八分之一，在组合外缘留出等量空间。头像已有内边距，可直接用于正方形或圆形裁切。小尺寸版收成一条翻页曲线，保留更粗的笔画。[比例计算](docs/brand/press/measure.pdf) · [三个尺寸的比较](docs/brand/press/variants.pdf)

## 五种颜色

| 色名 | sRGB | 对 Paper 的对比度 | 用法 |
| --- | --- | ---: | --- |
| Ink | `#243D48` | 10.68∶1 | 品牌名称、正文、小字、单色印刷 |
| Teal | `#527F80` | 4.17∶1 | 书页、图标细节、结构线 |
| Slate | `#7A9199` | 3.09∶1 | 书缝、边界、图案次要层次 |
| Accent | `#A85540` | 4.85∶1 | 引文短线、图序、放大区域定位 |
| Paper | `#F8F7F4` | 1∶1 | 图版底色、反白字、留白 |

按 [W3C 相对亮度](https://www.w3.org/WAI/WCAG22/Understanding/relative-luminance.html)计算实色对比度，表中保留两位小数。常规小字以 Ink 为主，Teal 和 Slate 留给图形。强调处同时写明含义。带纹理的背景需要重新检查局部对比度。[对比度要求](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) · [计算与实测用色](docs/brand/press/colour.pdf)

正色标志置于白色或 Paper 上，反白置于 Ink 上。深色界面保留出版页原来的纸色，周边文字和链接交由阅读器切换。印刷时用单色母版制作专色版，四色转换按印厂目标配置打样。

## 字体与版心

- **Playfair Display** 用于品牌名称与展示标题。标准字标字重 670，横幅 655。保留双层字标的行间距与字距。
- **Source Serif 4** 用于叙述和长句。正文用常规字重，行距约为字号的 1.35 至 1.5 倍。副标题及短引文用原生斜体。
- **Inter** 用于图序、功能说明和按钮。标签用中等或半粗字重。全大写辅助文字适当拉开字距，完整标志使用 0.212 em。
- 中文叙述用 Noto Serif SC，标签用 Noto Sans SC。代码片段用 JetBrains Mono。SVG 中的字形已转为路径。正文、目录、命令和授权说明仍为可选择的文本。

宽屏横幅的设计稿为 1536 × 664，主标题、副标题、正文的字号依次为 72、44、28 个设计单位。对齐左边界，以短铜线引出说明。分隔线采用 Slate 的浅色调，留白优先于边框。图标共用 48 单位网格、圆角线端与 2.25 单位主笔画。[图标目录](brand/identity/icons/)

## 插图与出版页面

[![移动端封面、社交封面、建筑局部、稿件对照及出版流程](docs/brand/applications.png)](docs/brand/applications.png)

[阅览室](brand/illustration/reading-room.png)是一座虚构的图书馆。以排线疏密区分天光、石材、树影和远景。穹顶、柱廊和山花内的小书构成主轮廓。把建筑留在标题右侧，越靠近文字，线条越淡。[门廊细节](docs/brand/press/portico.png) · [远岸风景](docs/brand/press/far-shore.png)

横幅前景为五张[设计札记](docs/brand/README.md)的实际 PDF 页面。透视、轻微弯曲、纸边与投影只用于封面。版式导览使用无透视的整页及等比裁切。展示新页面时，先核实稿件、数据、引文和插图的公开许可，保存原稿、引擎参数与 PDF 哈希，再渲染图版。不要重排截图里的文字、删改页眉或补造图表。

## 交付与复核

- 宽屏横幅导出 3072 × 1328 px。视口不超过 700 px 时改用 1536 × 1640 px 的独立竖幅。按钮和版式导航各自链接到文档或章节。[宽屏](docs/brand/hero.png) · [手机](docs/brand/hero-mobile.png)
- [社交封面](docs/brand/social-preview.png)为 1280 × 640 px，使用两行品牌名称。维护者确认公开后，可在仓库设置中手动上传。[GitHub 社交预览说明](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview)
- 印刷优先使用矢量标志。含 PDF 页面或透视效果的 SVG 内嵌位图，印前要按最终尺寸检查有效分辨率。以 300 ppi 为目标时，4800 px 宽的总览板可印约 406 mm 宽。
- 更新时先核对版本号、注册表和样稿，再按[重建步骤](brand/README.md)生成。至少复核小图标、320 px 窄屏、桌面首屏、两种主题和中英文链接。完整图版与源码的授权记录见[来源清单](brand/SOURCES.md)。

[总览板 SVG](brand/board.svg)　·　[标志应用 SVG](brand/standards.svg)　·　[传播应用 SVG](brand/applications.svg)　·　[十版样册](docs/brand/design-notes.pdf)
