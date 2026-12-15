# Diagnostics

Use the machine-readable `code` returned by the `mdpub_cli.py` launcher. Run one diagnostic that addresses the reported failure. Avoid repeating a successful conversion or routine dependency checks.

| Error code | Action |
| --- | --- |
| `MDPUB_NOT_FOUND`, `MDPUB_LAUNCH_FAILED` | Read [runtime setup](runtime-setup.md). Do not search other directories for binaries or wheels. |
| `TOOL_MISSING`, `TOOL_VERSION_UNSUPPORTED` | Run `python PATH_TO_SKILL/scripts/mdpub_cli.py doctor --profile PROFILE --layout LAYOUT --format json`. Report which independent executable is missing or unsupported. |
| `FONT_MISSING` | Run profile-scoped `doctor`. Explain the missing font and its supported installation or `--font-path` option. Do not change the profile to evade the requirement. |
| `RESOURCE_MISSING` | Check the resource target relative to the Markdown file being converted. For sidecars, keep the same directory and resource paths. |
| `BIBLIOGRAPHY_INVALID` | Check the named local BibTeX/CSL resource and citation keys. Never invent bibliographic data. |
| `PANDOC_FAILED`, `TYPST_FAILED` | Use compiler detail to locate the source construct. Offer the smallest authorized correction in a sidecar and show the diff. |
| `PDF_CHECK_FAILED` | Report the PDF quality finding. Keep any prior PDF intact. Modify source only when requested. |
| `OUTPUT_WRITE_FAILED` | Check destination permissions and whether another process has locked the file. Preserve existing output. |
| `PROFILE_UNKNOWN`, `LAYOUT_UNSUPPORTED` | List supported values with `python PATH_TO_SKILL/scripts/mdpub_cli.py profiles --format json`. |
| Verifier `SOURCE_CHANGED` | Recompute the hash and review the current original before continuing. |
| Verifier `CONTENT_CHANGED`, `NODE_STRUCTURE_CHANGED`, `METADATA_CHANGED` | Inspect the verifier’s source/draft and allowlist. Revert unauthorized changes. |
| Verifier `COMPONENT_DROPS_BODY`, `COMPONENT_INVALID` | Use the profile guide. Restructure only with user authorization and preserve all information. |
| Verifier `PDF_CONTENT_MISSING` | Inspect the named missing text in the rendered PDF. Do not accept the draft on AST equality alone. |
| Verifier `PDF_MATH_CONTENT_MISSING` | Inspect the rendered equation symbols. This check verifies visible symbol presence, while the AST comparison verifies the exact source formula. |
| Promotion `PDF_PROMOTION_REJECTED` | Keep the existing target. Confirm that the final verifier result passed against the same candidate PDF and that candidate and target are in one directory. |

`mdpub_cli.py inspect` analyzes Markdown structure. `mdpub_cli.py check` inspects an existing PDF. Use `mdpub_cli.py doctor` for environment diagnosis, scoped to the selected profile/layout.
