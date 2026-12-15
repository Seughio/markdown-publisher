[Brand guidelines](../BRAND.md) · [Asset index](README.md) · [Design Notes](../docs/brand/README.md) · [File checksums](SHA256SUMS)

# Sources and rights · 来源与许可

Copyright © 2026 The Markdown Publisher maintainer. Original lettering, drawings, manuscripts, composition, documentation and build scripts created for this edition are offered under the [project MIT License](../LICENSE). The following records identify the separate permissions for the fonts, CSS and printed pages.

## 原创图形

| 作品 | 作者工作与来源 | 可编辑文件 |
| --- | --- | --- |
| 展开书页与 M | 依据维护者指定的视觉方向重新绘制。封壳、三层书页、字母、书缝和简化字形均有独立路径。参考板仅供设计比对，未复制图像像素，也未随包分发。 | [书标](source/identity.py) · [矢量文件](identity/) |
| The Reading Room | 虚构的阅览室。穹顶、灯亭、柱廊、山花中的书、远树和橡树由原始线条与复用图形构成。门廊及横向景别裁自同一幅画。 | [线稿](illustration/reading-room.svg) · [绘图源文件](source/engraving.py) |
| The Far Shore | 为缩图研究创作的山地风景。天空、山体排线、树岸与水面均在本项目绘制。 | [风景原图](illustration/far-shore.svg) · [绘制过程](source/proofs.py) |
| 图标、标注和图解 | 12 个原创图标与两组导航控件。书标构造图、封面尺寸图、配色图表和流程图均为本套设计的一部分。 | [图标](source/icons.py) · [图解](source/studies.py) · [流程与对照](source/explain.py) |

本组图形由本项目借助 AI 辅助编写的绘图与排版代码制作，未引入外部建筑照片、插画、图标库或成品模型。矢量图中嵌入的位图来自本项目绘制的图形、纸张光影合成和下列已核对的实际 PDF 页面。

## 页面、数据与文字

**十份公开短样稿。** [逐稿归属](../samples/ATTRIBUTION.md)记录了授权、示例数据与公开版本的处理方式。[样稿清单](../samples/samples.json)提供每份源稿、PDF 及预览的 SHA-256。构建时核对十项归属、三类文件、Skill 中同名源稿及[正式注册表](../src/mdpub/registry.py)。十幅版式细节、六项局部对照的图像来自这些 PDF 的第一页。前后对照直接读取[论文源稿](../samples/source/research-journal.md)第 10 至 19 行，右图取自[对应 PDF](../samples/research-journal.pdf)。

**十篇设计札记。** [目录](../docs/brand/README.md)逐篇链接到本次编写的英文原稿、原始插图、实际 PDF 和无透视整页图。[出版记录](../docs/brand/press/proofs.json)包含每篇的文档类型、布局、页数、所用字体与逐文件哈希。十份 PDF 均由未改动的 `mdpub` 0.1.0 在本地生成。样册单独制作了封面、可点击目录和版权页，中间十页保持原有版心、纸张尺寸和内容。英文正文里出现的中文图表标签来自对应的模板。

| 使用位置 | 页面或数据来源 |
| --- | --- |
| 横幅、社交封面、总览板 | 由前至后为 09 缩图研究、04 色彩对比度、01 书标比例、06 图书馆随笔、08 命令指南。纸张弯曲、厚度、灯光和阴影在[合成](source/covers.py)时加入。 |
| 六类总览 | 01、04、09、07、06、08 的整页，保持原始长宽比。十版整页对照依照注册表排列。[整页对照](../docs/brand/press/folio.png) |
| 01、02、03、05、06、10 | 以本套书标和插图为研究对象。书标尺寸与留白为本项目约定。随笔中的引语属于原创正文。 |
| 04 | 按 W3C 的[相对亮度](https://www.w3.org/WAI/WCAG22/Understanding/relative-luminance.html)与[对比度](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)定义计算实色值。[计算与图表](source/proofs.py) |
| 07、08 | 封面尺寸取自实际设计稿。命令输出从 `mdpub profiles --format json` 提取，并用稿内的 PowerShell 命令复核。 |
| 09 | 在 2400 × 750 的原创[风景](../docs/brand/press/far-shore.png)上按六种正方形块宽求均值。灰度采用存储的 RGB 码值，色彩对比度采用线性化通道。计算见 [readings](source/studies.py)。 |

**复现条件。** 设计札记使用 Pandoc 3.9.0.2、Typst 0.14.2 和项目持续集成固定的六份静态 Noto SC 字体，禁用系统字体。原有短样稿保留各自发布时的字节。本次十份都能复现其公开 PDF 哈希，其中六份使用本地字体环境，另四份使用固定字体环境。统一切换到固定字体后，十份重建值与[最终布局验证记录](../validation/final-layout-results.json)相符，其中六份与公开 PDF 的字节有差异。图版始终使用公开清单指定的 PDF。光栅化采用 Poppler `pdftoppm` 26.11.0、216 dpi，整页与细节等比缩放。

## Fonts

The four unmodified variable font binaries under [source/fonts](source/fonts/) come from Google Fonts revision `99c71a05dd6b9e1224bd42d3ecef52ad91f72f65`. Local filenames omit axis suffixes. Each upstream family notice accompanies the files.

| Font and use | Upstream file at that revision | Included license |
| --- | --- | --- |
| Playfair Display 1.203 · wordmark and titles | [PlayfairDisplay, wght](https://github.com/google/fonts/tree/99c71a05dd6b9e1224bd42d3ecef52ad91f72f65/ofl/playfairdisplay) | [OFL 1.1 · Playfair Display Project Authors](source/fonts/playfairdisplay-OFL.txt) |
| Source Serif 4 4.004 · reading text and italics | [SourceSerif4 and SourceSerif4-Italic, opsz and wght](https://github.com/google/fonts/tree/99c71a05dd6b9e1224bd42d3ecef52ad91f72f65/ofl/sourceserif4) | [OFL 1.1 · Source Serif 4 Project Authors](source/fonts/sourceserif4-OFL.txt) |
| Inter 4.001 · labels and navigation | [Inter, opsz and wght](https://github.com/google/fonts/tree/99c71a05dd6b9e1224bd42d3ecef52ad91f72f65/ofl/inter) | [OFL 1.1 · Inter Project Authors](source/fonts/inter-OFL.txt) |

Illustration captions use shaped outlines. The binding pages embed subsets of locally instantiated fonts under the family names MP Display, MP Serif and MP Sans. The temporary instances stay in the build directory. Keep the original licenses with separately distributed font binaries. See the [SIL Open Font License FAQ](https://openfontlicense.org/ofl-faq/) for information on artwork, embedding and reserved names.

Chinese labels use [Noto CJK at the pinned revision](https://github.com/notofonts/noto-cjk/tree/f8d157532fbfaeda587e826d4cd5b21a49186f7c). Original Noto binaries are fetched only on request and stay outside the artwork package. [Sans notice](../licenses/third-party/NotoSansSC-OFL.txt) · [Serif notice](../licenses/third-party/NotoSerifSC-OFL.txt)

The manuscript excerpt uses JetBrains Mono 2.304 from the existing engine resources. PDF subsets include Noto Sans SC, Noto Serif SC, JetBrains Mono, Libertinus Serif, Libertinus Math, New Computer Modern Math and DejaVu Sans Mono. The per-page record lists the actual faces. [Project notices](../THIRD-PARTY-NOTICES.md) · [Bundled license texts](../licenses/third-party/) · [Typst font assets](https://github.com/typst/typst-assets/tree/main/files/fonts)

## Local reading proofs

[Sindre Sorhus’s github-markdown-css 5.9.0](https://github.com/sindresorhus/github-markdown-css/tree/v5.9.0) supplies the unmodified [light](preview/github-markdown-light.css) and [dark](preview/github-markdown-dark.css) stylesheets under the [MIT License](preview/github-markdown-LICENSE.txt). The small reader frame, theme button and preview generator are project work. The HTML uses local paths. No screenshot is a capture of a published repository.

The [design requirements](source/requirements.txt) describe the local toolchain. Python packages, Poppler, Typst, Pandoc and the browser are installed separately. The artwork does not add a dependency to the publishing engine.

## Records

The historical file audit covers the preceding project edition. For the current homepages, additional guides and this visual system, use [brand/SHA256SUMS](SHA256SUMS). Paths are relative to the project root. The checksum file excludes itself and build caches. Retain [LICENSE](../LICENSE) and the applicable font and CSS notices when redistributing these assets.
