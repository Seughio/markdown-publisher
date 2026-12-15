# Markdown Publishing Engine

The engine packages the Pandoc, Lua and Typst publishing profiles behind one Python API and CLI. Pandoc and Typst are installed separately. Windows is the validated platform for this release.

## Install

```sh
python -m pip install dist/markdown_publishing_engine-0.1.0-py3-none-any.whl
mdpub doctor
```

Pandoc 3.8 and 3.9, Typst 0.14.2, and Poppler 25.02.0 are validated. Pandoc and Typst are independent executables. The package does not download or update them. PDF validation requires Poppler's `pdftotext` and `pdffonts` on `PATH`. Run `mdpub doctor` to check tools and profile-specific fonts. Developer Docs and Research Paper ship JetBrains Mono, Sarasa Mono SC, and Libertinus Math with their licenses. Other fonts are expected from the operating system or `--font-path`.

## CLI

```sh
mdpub convert input.md
mdpub convert paper.md --profile research-paper --layout journal -o paper.pdf --format json
mdpub inspect paper.md --format json
mdpub check paper.pdf --format json
mdpub doctor --profile research-paper --layout review --format json
mdpub profiles --format json
```

The default profile is Academic Notes / Textbook. Explicit profile and layout choices are deterministic. `inspect` analyzes Markdown source structure. `check` validates an existing PDF. JSON output uses `schema_version: "1"`, a `kind` field, and stable error codes.

### Agent JSON contract

Pass `--format json` to `convert`, `inspect`, `check`, `doctor`, or `profiles`. Each call writes one UTF-8 JSON object to standard output. Successful conversions return `kind: "conversion-result"` with the absolute output path, selected profile/layout, page count, input byte count, PDF hash, and quality report.

```json
{"schema_version":"1","kind":"conversion-result","output":"C:/docs/paper.pdf","profile":"research-paper","layout":"journal","pages":4,"sha256":"<sha256>","input_bytes":18420,"warnings":[],"quality":{"pages":4,"text_free_pages":[]}}
```

Failures return `kind: "error"` with a stable `code`, human-readable `message`, compiler detail when available, and an optional `hint`. The command exits with status 2.

```json
{"schema_version":"1","kind":"error","code":"RESOURCE_MISSING","message":"找不到图片 missing.svg","detail":"","hint":""}
```

Agents should branch on `kind` and `code`, not parse the message or compiler detail. `inspect` returns `kind: "markdown-analysis"`. `check` returns `kind: "pdf-check"` and PDF quality facts. Those commands inspect different artifacts and are not interchangeable.

## Python API

```python
from mdpub import ConversionRequest, convert

result = convert(ConversionRequest("input.md", profile="research-paper", layout="journal"))
print(result.output, result.pages, result.sha256)
```

The engine supports `ConversionRequest.semantic_mode="preserve"` and leaves the Markdown source intact.

## Errors

`ConversionError` exposes `code`, `message`, `detail`, and `hint`. CLI failures return exit code 2. The engine renders to a same-directory staging file, runs PDF quality checks on that file, then atomically replaces the target. A Pandoc/Typst compile failure, PDF quality failure, or final write failure leaves an existing target unchanged. Stable codes include `INPUT_INVALID`, `PROFILE_UNKNOWN`, `LAYOUT_UNSUPPORTED`, `TOOL_MISSING`, `TOOL_VERSION_UNSUPPORTED`, `FONT_MISSING`, `RESOURCE_MISSING`, `BIBLIOGRAPHY_INVALID`, `PANDOC_FAILED`, `TYPST_FAILED`, `PDF_CHECK_FAILED`, and `OUTPUT_WRITE_FAILED`.

## Profile registry

| Profile | Layouts | Default |
| --- | --- | --- |
| `academic-notes` | `textbook`, `annotated`, `review` | `textbook` |
| `technical-report` | `engineering-review`, `technical-publication` | `engineering-review` |
| `editorial-essay` | `literary` | `literary` |
| `consulting-report` | `executive-analysis` | `executive-analysis` |
| `developer-docs` | `field-guide` | `field-guide` |
| `research-paper` | `journal`, `review` | `journal` |

The default profile is Academic Notes / Textbook. This is a deterministic fallback, not automatic semantic classification.

