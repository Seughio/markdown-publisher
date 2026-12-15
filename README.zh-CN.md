<picture><source media="(max-width: 700px)" srcset="docs/brand/hero-mobile-zh.png"><img src="docs/brand/hero-zh.png" width="100%" alt="Markdown Publisher · From Markdown to Publication. 六类文档，十种布局，在本地将 Markdown 排版成 PDF。"></picture>

<p align="center">
  <a href="#快速开始"><picture><source media="(max-width: 700px)" srcset="docs/brand/nav/start-mobile-zh.svg"><img src="docs/brand/nav/start-zh.svg" alt="快速开始"></picture></a> &nbsp; <a href="#版式选择"><picture><source media="(max-width: 700px)" srcset="docs/brand/nav/layouts-mobile-zh.svg"><img src="docs/brand/nav/layouts-zh.svg" alt="浏览版式"></picture></a> &nbsp; <a href="docs/README.md"><picture><source media="(max-width: 700px)" srcset="docs/brand/nav/guide-mobile-zh.svg"><img src="docs/brand/nav/guide-zh.svg" alt="使用指南"></picture></a>
</p>

<p align="center"><a href="README.md">English</a> · <b>简体中文</b> · <a href="#agent-skill">Agent Skill</a> · <a href="#离线安装">离线安装</a></p>

**Markdown Publisher** 在本地将 Markdown 文稿排版成 PDF。你可以在命令行指定版式，也可以告诉 [Agent Skill](#agent-skill) 文稿写给谁、用来做什么，由它选择合适的布局。两种方式都调用 `mdpub` 引擎。命令行可以独立使用。

## 版式选择

<picture><source media="(max-width: 700px)" srcset="docs/brand/gallery-mobile-zh.png"><img src="docs/brand/gallery-zh.png" width="100%" alt="六张完整的 PDF 出版页，依次为学术笔记、技术报告、研究论文、咨询报告、评论文章和开发者文档。"></picture>

[翻阅十种布局的 PDF 样册](docs/brand/design-notes.pdf) · [整页对照](docs/brand/press/folio.png) · [逐篇查看源稿](docs/brand/README.md)

先选文档类型（`--profile`），再按阅读目的选择布局（`--layout`）。点击布局标识，可以对照整页、放大细节和源稿。例如，同样是 `review`，在学术笔记中用于复习自测，在研究论文中则用于比较研究方法和归纳结论。

| 文档类型 | 布局与阅读目的 |
| --- | --- |
| **学术笔记**<br>`academic-notes` | [`textbook`](docs/brand/layouts.zh-CN.md#教材讲义) 跟着例题推导<br>[`annotated`](docs/brand/layouts.zh-CN.md#边注讲义) 对照原文与边注<br>[`review`](docs/brand/layouts.zh-CN.md#复习提要) 回忆与自测 |
| **技术报告**<br>`technical-report` | [`engineering-review`](docs/brand/layouts.zh-CN.md#工程审查) 核查试验结论<br>[`technical-publication`](docs/brand/layouts.zh-CN.md#技术出版) 并读两个子系统 |
| **评论文章**<br>`editorial-essay` | [`literary`](docs/brand/layouts.zh-CN.md#文学论述) 连续阅读散文 |
| **咨询报告**<br>`consulting-report` | [`executive-analysis`](docs/brand/layouts.zh-CN.md#决策分析) 据指标判断方案 |
| **开发者文档**<br>`developer-docs` | [`field-guide`](docs/brand/layouts.zh-CN.md#实用指南) 执行命令并核对输出 |
| **研究论文**<br>`research-paper` | [`journal`](docs/brand/layouts.zh-CN.md#期刊论文) 核对公式与量纲<br>[`review`](docs/brand/layouts.zh-CN.md#文献综述) 比较研究并归纳结论 |

[浏览全部十种布局](docs/brand/layouts.zh-CN.md) · [样稿归属](samples/ATTRIBUTION.md) · [文件校验值](samples/samples.json)

封面的五张页面均取自本项目的[设计札记](docs/brand/README.md)。最前方的两页分别是[缩图细节研究](docs/brand/press/reduction.pdf)和[色彩对比度报告](docs/brand/press/colour.pdf)。

## 快速开始

下面的命令在**源码根目录**用 Windows PowerShell 执行。请先安装 Python 3.11 或更高版本、Pandoc 3.8 或 3.9、Typst 0.14.2 和 Poppler，确保 `PATH` 中能找到 `pdftotext` 与 `pdffonts`。安装静态版 **Noto Sans SC** 和 **Noto Serif SC**，也可用 `TYPST_FONT_PATHS` 指向字体目录。[字体配置](docs/installation.md) · [使用离线包](#离线安装)

```powershell
python -m venv .venv
$bin = ".\.venv\Scripts"
& "$bin\pip.exe" install .
$mdpub = "$bin\mdpub.exe"
& $mdpub doctor

$dir = "samples/source"
$src = "$dir/research-journal.md"
& $mdpub convert $src `
  --profile research-paper `
  --layout journal -o paper.pdf
```

打开 `paper.pdf`，对照源稿第 10 至 19 行。期刊版式为阻抗公式添加了编号，参数表中的数值和单位也已逐行对齐。

<picture><source media="(max-width: 700px)" srcset="docs/brand/before-after-mobile-zh.png"><img src="docs/brand/before-after-zh.png" width="100%" alt="期刊论文源稿第 10 至 19 行排版后的阻抗公式、编号及参数表。"></picture>

[阅读 Markdown 源稿](samples/source/research-journal.md) · [查看 PDF](samples/research-journal.pdf) · [查看完整页面](samples/preview/research-journal.png)

## 出版流程

<picture><source media="(max-width: 700px)" srcset="docs/brand/workflow-mobile-zh.png"><img src="docs/brand/workflow-zh.png" width="100%" alt="命令行直接调用 mdpub。Agent Skill 根据读者和用途选择版式，经授权可在副本上增强语义。两条路径都由 mdpub 排版并检查 PDF。"></picture>

在**命令行**中，显式传入的 `--profile` 和 `--layout` 优先于文稿开头的对应元数据（`document-type` 或 `profile`，以及 `layout`）。若两处均未指定，引擎使用 `academic-notes` 和 `textbook`。只指定文档类型时，采用该类型的默认布局。

```powershell
& $mdpub profiles --format json
& $mdpub inspect $src
& $mdpub check paper.pdf
```

三条命令分别用于列出已安装的文档类型与布局、分析文稿结构、独立检查 PDF。正常转换时，引擎会自动检查输出。

### Agent Skill

首次在源码目录中使用 Codex 时，将[完整技能目录](skill/markdown-publisher/SKILL.md)复制到 `.agents/skills/markdown-publisher`。复制一次即可。在快速开始所用的终端里设置 `MDPUB_EXECUTABLE`，然后从该终端启动 Codex。新开终端时需重新设置这个变量。

```powershell
$skills = ".agents/skills"
New-Item -ItemType Directory `
  -Force $skills | Out-Null
Copy-Item -Recurse `
  skill/markdown-publisher $skills
$env:MDPUB_EXECUTABLE = `
  (Resolve-Path $mdpub).Path
```

> $markdown-publisher 将 samples/source/research-journal.md 排成供期刊读者阅读的 paper.pdf。保留原文，告诉我采用了哪种布局。

Skill 优先遵循你明确指定的版式，再依次参考读者与用途、文稿元数据和正文结构。缺少有效线索时，使用默认布局。[选型规则](skill/markdown-publisher/references/profile-routing.md) · [宿主安装指南](docs/hosts.md)

### 内容保真

普通转换只读取原稿。经你明确授权后，Skill 可以为已有内容添加语义标记，例如将一段文字标为定义或解题步骤。

1. 在原稿旁创建 `*.publish-draft.md` 副本，展示逐项差异，记录获准添加的标记。
2. 比对原文和副本，检查标题层级与顺序、表格关系、代码、公式、引用及资源指向。
3. 检查候选 PDF 的文本覆盖情况。只有原稿、副本和候选 PDF 的哈希都与验证记录一致，候选文件才会替换目标 PDF。

验证失败时保留已有输出。改写原文、修订数据或改变论点需要另行授权。[保真检查与授权规则](skill/markdown-publisher/references/preservation-and-authorization.md)

## 离线安装

如果解压后的安装包中有 `release.json`、`SHA256SUMS.json` 和 `engine/`，可以使用随包提供的 wheel 安装引擎，省去从源码安装的步骤。外部工具和字体仍需按上文准备。

```powershell
python install/verify_release.py
python install/manage_engine.py `
  install --project-root .
python install/manage_engine.py `
  doctor --project-root .
$bin = ".\.mdpub\Scripts"
$mdpub = "$bin\mdpub.exe"
```

随后从[快速开始](#快速开始)中的 `$dir = "samples/source"` 一行继续执行。如需安装 Skill，执行 `python install/manage_skill.py install --host codex --scope project --project-root .` 后开启新会话。启动器可以自动发现项目中的 `.mdpub` 环境。

## 技术架构与兼容性

Pandoc 解析 Markdown，Lua 过滤器按文档类型组织内容，Typst 套用出版模板并生成临时 PDF。引擎通过 pypdf 和 Poppler 检查文字边界、字体嵌入、Unicode 映射与链接，检查通过后以原子操作替换目标文件，并返回页数和 SHA-256 摘要。[架构说明](docs/architecture.md)

- **复现条件** · 固定原稿、资源、字体和工具版本。不同机器的字体回退可能影响分页。超宽表格、长公式和密集图件仍需在成稿中复核。
- **验证环境** · GitHub Actions 已在 Windows 与 Ubuntu 上完成 Python 3.11/3.12、Pandoc 3.8、Typst 0.14.2、Poppler、隔离安装及十布局转换验证。另在 Windows 11 本机测试 Pandoc 3.8/3.9.0.2、Poppler 25.02.0 和 Codex CLI 0.177.4。macOS 尚未验证。Claude Code、Gemini CLI 与 WorkBuddy 提供安装指引，实际调用仍待验证。[已知限制](docs/known-limits.md)
- **输入文件** · 使用可信文稿和本地资源。涉及参考文献时，请备好所需的书目数据和 CSL 文件。[安全说明](SECURITY.md)

## 项目与许可

项目原创内容采用 [MIT 许可证](LICENSE)，随附字体和依赖保留[上游许可条款](THIRD-PARTY-NOTICES.md)。[授权审计](LICENSE-AUDIT.md) · [插图与排版说明](docs/brand/README.md)

[用户手册](docs/README.md) · [使用指南](docs/usage.md) · [维护指南](docs/maintenance.md) · [贡献指南](CONTRIBUTING.md) · [变更记录](CHANGELOG.md) · [品牌总览板](docs/brand/board.png) · [社交封面](docs/brand/social-preview.png)

*Editorial elegance. Engineering precision.*
