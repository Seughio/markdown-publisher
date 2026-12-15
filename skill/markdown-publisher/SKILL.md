---
name: markdown-publisher
description: Convert Markdown documents to publication-quality PDFs with mdpub. Select a suitable document profile and layout, preserve source files, use verified publishing semantics when authorized, and diagnose conversion problems.
---

# Markdown Publisher

Use this skill when a user asks to publish, typeset, format, or diagnose a Markdown document using the local `mdpub` engine.

## Default behavior

- Choose in this order: honor any explicit profile/layout constraint; match the user’s stated purpose and audience; use source metadata; confirm against headings and the minimum relevant content; then use the default below if no reliable signal remains. A layout name that is shared across profiles must be resolved from purpose. Never override an explicit choice to match the content.
- Treat ordinary “convert/export this Markdown” requests as permission to select a profile and layout. Load [profile-routing.md](references/profile-routing.md) when choosing.
- If the request and source contain no useful selection signal, use `academic-notes` / `textbook`.
- Keep ordinary conversion read-only. Do not add publication markup or create an intermediate Markdown file.
- Do not ask routine questions. Ask one concise question only when two materially different profiles remain equally plausible and the choice affects the publication.

## Convert

Invoke the engine through this Skill’s `scripts/mdpub_cli.py` launcher, passing its path as installed by the host. It resolves `MDPUB_EXECUTABLE`, a `mdpub` on PATH, a project-local `.mdpub` environment, or a module in the current Python environment, in that order. If none is available, consult [engine setup](references/runtime-setup.md) once. Do not search the repository or user directories for an executable.

Use `python PATH_TO_SKILL/scripts/mdpub_cli.py inspect SOURCE --format json` when source structure helps selection. It analyzes Markdown. Do not run it as a routine preflight when the profile is explicit. Load only the chosen guide from [references/profiles](references/profiles/) when semantic markup is relevant.

Convert once and rely on the returned JSON:

```text
python PATH_TO_SKILL/scripts/mdpub_cli.py convert SOURCE --profile PROFILE --layout LAYOUT --format json
```

Use `-o PDF_PATH` when the user specifies an output location. Otherwise use the engine’s default output beside the source. Pass a resolved source path to the launcher when the host may start shell commands from a different working directory. Report the selected profile/layout and absolute PDF path. Do not repeat `doctor` or `check` after a successful conversion unless the user asks for diagnostics or independent validation.

For an error, branch on JSON `code`, then consult [diagnostics.md](references/diagnostics.md). Run `python PATH_TO_SKILL/scripts/mdpub_cli.py doctor --profile PROFILE --layout LAYOUT --format json` only for dependency or font errors. `python PATH_TO_SKILL/scripts/mdpub_cli.py check PDF --format json` checks a PDF and does not analyze its Markdown source.

## Semantic changes

Choosing a profile is authorized by the request. Adding semantic markup, editing text, or repairing source is a separate action. Before semantic enhancement, read [preservation-and-authorization.md](references/preservation-and-authorization.md) and the selected profile guide. Load [verified examples](references/examples/README.md) when considering a nontrivial component. Run `prepare_publish_draft.py` from this Skill’s `scripts/` directory, keep the original unchanged, show the exact diff, and run the fidelity verifier. If verification fails, recover only within the user-approved semantic scope and preserve every protected content relationship. Render to a candidate PDF, run the final verifier against the candidate with `--pdf`, then run `promote_verified_pdf.py` from this Skill’s `scripts/` directory to replace the requested target only when the verifier result and candidate hash match. A failed verifier never promotes the candidate.

Do not alter facts, data, units, citations, formulas, code, image/resource targets, or argumentative claims without explicit user authorization. “Format”, “publish”, and “make publication-ready” do not authorize those edits.

## Context loading

Load only the routing guide for ordinary profile selection. Load one profile guide when considering that profile’s components. Load preservation instructions and run the verifier only for an authorized semantic draft. Load diagnostics only after an error. Do not read all six profile guides for a normal conversion.
