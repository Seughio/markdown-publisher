<picture><source media="(max-width: 700px)" srcset="docs/brand/hero-mobile.png"><img src="docs/brand/hero.png" width="100%" alt="Markdown Publisher · From Markdown to Publication. Local publishing with six document profiles and ten layouts."></picture>

<p align="center">
  <a href="#quick-start"><picture><source media="(max-width: 700px)" srcset="docs/brand/nav/start-mobile.svg"><img src="docs/brand/nav/start.svg" alt="Get started"></picture></a> &nbsp; <a href="#layouts"><picture><source media="(max-width: 700px)" srcset="docs/brand/nav/layouts-mobile.svg"><img src="docs/brand/nav/layouts.svg" alt="Explore layouts"></picture></a> &nbsp; <a href="docs/guide.md"><picture><source media="(max-width: 700px)" srcset="docs/brand/nav/guide-mobile.svg"><img src="docs/brand/nav/guide.svg" alt="Documentation"></picture></a>
</p>

<p align="center"><b>English</b> · <a href="README.zh-CN.md">简体中文</a> · <a href="#agent-skill">Agent Skill</a> · <a href="#offline-installation">Offline</a></p>

**Markdown Publisher** turns a local Markdown file into a typeset PDF. Choose a layout yourself, or tell the [Agent Skill](#agent-skill) who will read the document and why. Both paths use the same `mdpub` engine. The CLI works on its own.

## Layouts

<picture><source media="(max-width: 700px)" srcset="docs/brand/gallery-mobile.png"><img src="docs/brand/gallery.png" width="100%" alt="Six complete PDF pages from the illustrated design notes, one per document profile."></picture>

[Read the ten-layout PDF](docs/brand/design-notes.pdf) · [Compare full pages](docs/brand/press/folio.png) · [Explore the sources](docs/brand/README.md)

Pick a profile (`--profile`) and follow a layout link (`--layout`) to see a page detail. The same name can serve different readers. For example, `review` means self-testing in academic notes and a synthesis of studies in a research paper.

| Profile | Layout and reading goal |
| --- | --- |
| **Academic Notes**<br>`academic-notes` | [`textbook`](docs/brand/layouts.md#textbook) Work through an example<br>[`annotated`](docs/brand/layouts.md#annotated) Keep notes beside the text<br>[`review`](docs/brand/layouts.md#study-review) Recall and self-test |
| **Technical Report**<br>`technical-report` | [`engineering-review`](docs/brand/layouts.md#engineering-review) Audit a test result<br>[`technical-publication`](docs/brand/layouts.md#technical-publication) Compare two subsystems |
| **Editorial Essay**<br>`editorial-essay` | [`literary`](docs/brand/layouts.md#literary) Read uninterrupted prose |
| **Consulting Report**<br>`consulting-report` | [`executive-analysis`](docs/brand/layouts.md#executive-analysis) Weigh a recommendation |
| **Developer Docs**<br>`developer-docs` | [`field-guide`](docs/brand/layouts.md#field-guide) Run a command and check its output |
| **Research Paper**<br>`research-paper` | [`journal`](docs/brand/layouts.md#journal) Check equations and units<br>[`review`](docs/brand/layouts.md#research-review) Synthesize findings across studies |

[Browse all ten layouts](docs/brand/layouts.md) · [Sample credits](samples/ATTRIBUTION.md) · [PDF checksums](samples/samples.json)

The banner shows five of the ten original [design notes](docs/brand/README.md). The first two pages are [a study of image reduction](docs/brand/press/reduction.pdf) and [a report on colour contrast](docs/brand/press/colour.pdf).

## Quick start

Run these commands in **PowerShell** at the root of the source checkout on Windows. Install Python 3.11+, Pandoc 3.8 or 3.9, Typst 0.14.2 and Poppler (`pdftotext` and `pdffonts` on `PATH`). Install static **Noto Sans SC** and **Noto Serif SC**, or point `TYPST_FONT_PATHS` to their directory. [Font setup](docs/installation.md) · [Using the offline bundle](#offline-installation)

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

Open `paper.pdf`. The source defines an impedance equation and a small table. The journal layout numbers the equation and aligns each value with its unit.

<picture><source media="(max-width: 700px)" srcset="docs/brand/before-after-mobile.png"><img src="docs/brand/before-after.png" width="100%" alt="Lines 10–19 of the journal sample become a numbered impedance equation and a parameter table."></picture>

[Read the Markdown](samples/source/research-journal.md) · [Open the PDF](samples/research-journal.pdf) · [Inspect the full page](samples/preview/research-journal.png)

## Publishing workflow

<picture><source media="(max-width: 700px)" srcset="docs/brand/workflow-mobile.png"><img src="docs/brand/workflow.png" width="100%" alt="CLI passes Markdown to mdpub. The Agent Skill uses reader intent to choose a layout. Both use the same engine to check and write the PDF."></picture>

In the **CLI**, an explicit `--profile` or `--layout` takes precedence over the corresponding front matter (`document-type` or `profile`, and `layout`). With neither flags nor metadata, `mdpub` uses `academic-notes` and `textbook`. Each profile has its own default layout.

```powershell
& $mdpub profiles --format json
& $mdpub inspect $src
& $mdpub check paper.pdf
```

These commands list the installed registry, inspect the manuscript and independently check the PDF. Conversion already checks its output.

### Agent Skill

For a **new Codex project** in a source checkout, copy the complete [Skill directory](skill/markdown-publisher/SKILL.md) into `.agents/skills/markdown-publisher`. Run the copy step once. Set `MDPUB_EXECUTABLE` in the quick-start shell and launch Codex from there. Set it again when you start a new shell.

```powershell
$skills = ".agents/skills"
New-Item -ItemType Directory `
  -Force $skills | Out-Null
Copy-Item -Recurse `
  skill/markdown-publisher $skills
$env:MDPUB_EXECUTABLE = `
  (Resolve-Path $mdpub).Path
```

> $markdown-publisher Publish samples/source/research-journal.md as paper.pdf for journal readers. Preserve the wording and report which layout you used.

The Skill honors explicit choices first. It then considers audience and purpose, source metadata and document structure. It uses the default when there is no useful signal. [Routing rules](skill/markdown-publisher/references/profile-routing.md) · [Host setup](docs/hosts.md)

### Content fidelity

Ordinary conversion leaves the Markdown untouched. If you explicitly authorize semantic markup, the Skill can label an existing passage as a definition or a worked step, for example.

1. It creates a sibling `*.publish-draft.md`, shows the exact diff and records the approved additions.
2. A verifier compares the draft with the original, including heading order, table relationships, code, math, citations and resource targets.
3. It checks text coverage in a candidate PDF. The original, draft and PDF hashes must still match the verified files before the candidate can replace the destination.

A failed check preserves the previous output. Editing a claim, value or sentence needs separate approval. [Preservation and authorization](skill/markdown-publisher/references/preservation-and-authorization.md)

## Offline installation

Use this path in an **extracted installer bundle** containing `release.json`, `SHA256SUMS.json` and `engine/`. The bundled wheels replace the source installation step. You still need the external tools and fonts listed above.

```powershell
python install/verify_release.py
python install/manage_engine.py `
  install --project-root .
python install/manage_engine.py `
  doctor --project-root .
$bin = ".\.mdpub\Scripts"
$mdpub = "$bin\mdpub.exe"
```

Resume at `$dir = "samples/source"` in [Quick start](#quick-start). To add the optional Skill, run `python install/manage_skill.py install --host codex --scope project --project-root .` and start a new session. The launcher can find the local `.mdpub` environment.

## Architecture and compatibility

Pandoc parses the manuscript. Profile-specific Lua filters prepare the content for the Typst templates. Typst writes a temporary PDF. The engine uses pypdf and Poppler to check text bounds, embedded fonts, Unicode maps and links before it atomically replaces the target. The result includes a page count and SHA-256 digest. [Architecture](docs/architecture.md)

- **Reproducibility** · Keep the input, resources, fonts and tool versions fixed. Font fallback and pagination can vary between machines. Review wide tables, long equations and dense figures in the final PDF.
- **Tested environment** · Hosted Windows and Ubuntu CI with Python 3.11/3.12, Pandoc 3.8, Typst 0.14.2 and Poppler. Windows 11 was also tested locally with Pandoc 3.8/3.9.0.2, Poppler 25.02.0 and Codex CLI 0.177.4. macOS remains unvalidated. Claude Code, Gemini CLI and WorkBuddy have setup guidance only. [Known limits](docs/known-limits.md)
- **Inputs** · Use trusted manuscripts and local resources. Supply any required bibliography and CSL files. [Security policy](SECURITY.md)

## Project and license

Original project work is available under the [MIT License](LICENSE). Bundled fonts and dependencies retain their [upstream terms](THIRD-PARTY-NOTICES.md). [License audit](LICENSE-AUDIT.md) · [Illustrations and source notes](docs/brand/README.md)

[CLI guide](docs/guide.md) · [Manual in Chinese](docs/README.md) · [Maintenance](docs/maintenance.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [Brand board](docs/brand/board.png) · [Social preview](docs/brand/social-preview.png)

*Editorial elegance. Engineering precision.*
