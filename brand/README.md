[项目首页](../README.zh-CN.md) · [English home](../README.md) · [品牌规范](../BRAND.md) · [来源与许可](SOURCES.md) · [SHA-256](SHA256SUMS)

# Markdown Publisher 视觉资产

[![书标、排版和功能图标](../docs/brand/standards.png)](../docs/brand/standards.png)

**取用成品**　网站和印刷优先选 SVG，预览、社交分享和位图工具选 PNG。图形与字形保留矢量路径，含纸张透视、阴影和真实 PDF 的作品嵌入了栅格图。编辑文字与数据时修改对应的源文件。英文为默认版本，中文加 `-zh`，窄屏加 `-mobile`，中文窄屏加 `-mobile-zh`。

| 用途 | SVG 或源文件 | 成品与示例 |
| --- | --- | --- |
| 标志、头像、站点图标 | [11 种标志](identity/) · [12 个图标](identity/icons/) | [标志使用图](../docs/brand/standards.png) · [头像](identity/avatar.png) |
| 古典图书馆、原稿插图 | [插画母版](illustration/) | [阅览室全幅](illustration/reading-room.png) · [札记插图](../docs/brand/press/) |
| 双语首页和导航 | [图版](artwork/) · [导航 SVG](../docs/brand/nav/) | [English](../docs/brand/hero.png) · [手机](../docs/brand/hero-mobile-zh.png) · [导航 PNG](identity/nav/) |
| 六类总览、十张整页与细节 | [宽窄两套图版](gallery/) | [六类](../docs/brand/gallery.png) · [十版导览](../docs/brand/layouts.zh-CN.md) · [整页对照](../docs/brand/press/folio.png) |
| 稿件对照、出版流程 | [对照](artwork/before-after-zh.svg) · [流程](artwork/workflow-zh.svg) | [对照图](../docs/brand/before-after-zh.png) · [流程图](../docs/brand/workflow-zh.png) |
| 社交分享 | [母版](artwork/social-preview.svg) | [1280 × 640 PNG](../docs/brand/social-preview.png) |
| 品牌图板 | [总览](board.svg) · [标志](standards.svg) · [应用](applications.svg) | [总览](../docs/brand/board.png) · [标志](../docs/brand/standards.png) · [应用](../docs/brand/applications.png) |
| 十篇设计札记 | [出版记录](../docs/brand/press/proofs.json) · [装帧](source/binding.typ) | [合订本](../docs/brand/design-notes.pdf) · [各篇源稿和 PDF](../docs/brand/README.md) |

## 本地查看首页

在源码目录中用浏览器打开 [preview/index.html](preview/index.html) 或 [preview/zh-CN.html](preview/zh-CN.html)。右上角切换深浅色，缩窄窗口可查看手机图版。需要检视纸张小字时，点版式导览中的图或其下方的 PDF 链接。页面直接读取相对路径，保留整个目录结构即可离线查看。

预览将项目 Markdown 交给 `cmarkgfm`，本地加载 `github-markdown-css` 及少量外框样式。阅读器、主题按钮和 PowerShell 语法高亮只用于本地审阅。托管端的净化规则、可用栏宽和系统字体可能造成差异。正文依赖 GitHub 支持的 [picture](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/quickstart-for-writing-on-github)、[相对链接与标题锚点](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)，保留 `img` 回退和替代文字。

## 按需重建

使用项目源码根目录。下面的 PowerShell 命令只用于维护品牌素材。使用引擎或浏览成品无需安装这些依赖。

### 1　检查交付文件

以 Python 3.12 的独立环境为例。`--check` 在本地核对清单、出版记录、样稿、布局标识、相对链接和 HTML 是否同步，不调用下载或排版。

```powershell
python -m venv .brand-venv
$py = ".\.brand-venv\Scripts\python.exe"
$build = "brand/source/build.py"
& $py -m pip install -r brand/source/requirements.txt
& $py $build --check
```

如果只改首页或导览的文案，运行 `& $py brand/source/preview.py`。本地 HTML 生成器只接收项目自己的可信文档。校对完成后再更新校验清单。

### 2　生成图版和装帧

将 `pdftoppm` 和 Typst 加到 `PATH`，或通过 `MD2PDF_TYPST` 指定 Typst 可执行文件。成品使用 Poppler 26.11.0 的 `pdftoppm`、Typst 0.14.2 和[锁定版本的 Python 包](source/requirements.txt)。首次准备中文图版时加 `--fetch-fonts`，调用 `curl` 下载所需的三份固定版本 Noto SC 字体并逐份校验。离线环境可把对应的 OTF 放进 `verification-output/brand-cache/fonts/`，文件名与摘要见 [printshop.py](source/printshop.py)。

```powershell
& $py $build --fetch-fonts
& $py $build --check
```

平时运行 `& $py $build` 即可。它会读取已确认的 PDF，重新生成光栅图、标志、页面合成、图板、样册和 HTML。若需从线条开始重画建筑并复核札记插图，运行 `& $py $build --redraw`。插图先在临时目录与现有 PNG 核对。绘制大型版画和导出总览板需要几分钟。不同平台的光栅化与压缩库可能改变二进制结果。

### 3　另行复现十篇设计札记

按[快速开始](../README.zh-CN.md#快速开始)准备本地引擎与工具。下例使用源码安装后的 `.venv`。也可把 `$mdpub` 改为离线安装后的 `.\.mdpub\Scripts\mdpub.exe`。

```powershell
$mdpub = ".\.venv\Scripts\mdpub.exe"
& $py $build --typeset $mdpub --fetch-fonts
```

此步骤与图版构建相互独立。它补齐六份固定版本的 Noto SC 静态字体，在子进程里隔离系统字体，按[出版记录](../docs/brand/press/proofs.json)逐篇调用 `mdpub convert`。结果保存在 `verification-output/brand-cache/printed/`，逐份与参考 PDF 比较。字体齐备后可省略 `--fetch-fonts`。

### 4　维护版本

1. 从[注册表](../src/mdpub/registry.py)核对文档类型和布局。版本变更时同步横幅题签、装帧、图版索引与两份 README。
2. [公开短样稿](../samples/ATTRIBUTION.md)和[设计札记](../docs/brand/README.md)各有独立清单。发现哈希差异时先检查原稿、字体、工具或图像是否发生变化。变更札记须先重排和审阅 PDF，确认源稿与插图许可后再更新对应记录。
3. [标志路径](source/identity.py)、[建筑](source/engraving.py)、[封面](source/covers.py)、[细节选区](source/gallery.py)、[工作流](source/explain.py)与[图板](source/board.py)分别维护。仅需重建单张图版时，运行对应模块，以后续引用它的图版为复核范围。
4. 复核 PDF、SVG、PNG 及深浅色页面后，用 `& $py $build --record` 记录此次审定的文件，再运行 `& $py $build --check`。清单覆盖两个首页、品牌规范、英文指南、换行规则以及 `brand/`、`docs/brand/`，排除清单自身与 Python 缓存。临时输出、工具环境、参考稿和本地校样截图不进公开目录。

这套视觉文件随源码维护。离线安装流程只需随附 `docs/` 的阅读素材。品牌脚本不写入引擎、模板、Skill 或原有样稿目录。

*Editorial elegance. Engineering precision.*
