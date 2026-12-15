# Preservation and authorization

## Conversion

Ordinary conversion reads the source and writes a PDF. It does not create a Markdown draft. Profile selection is allowed by an ordinary publish request. Semantic markup and content editing require separate authorization.

## Semantic enhancement

Use semantic enhancement only when requested or clearly authorized. It may add supported classes, attributes, IDs, or profile/layout metadata around existing content. It must preserve all original words, heading levels and order, table cells and relationships, code, math, citations and keys, links, image targets, and resource paths.

Before editing, create a sidecar with `python PATH_TO_SKILL/scripts/prepare_publish_draft.py SOURCE`. The helper makes `<stem>.publish-draft.md` in the same directory, uses a numbered suffix when needed, opens the target exclusively, and returns source/draft hashes as JSON. It never replaces an existing file. Same-directory placement keeps image, bibliography, CSL, and other relative resource paths valid. Convert the sidecar with `-o` set to the user’s requested location. When no PDF location was given, use `<original-stem>.pdf`, not a PDF named after the sidecar. Keep the source and sidecar unless the user asked to remove a draft.

Show the exact diff. Prepare a reviewed JSON allowlist from only the approved additions, then run:

```text
python PATH_TO_SKILL/scripts/verify_semantic_fidelity.py verify SOURCE DRAFT --allowlist ALLOWLIST.json --profile PROFILE --format json
```

For an actual rendered-PDF content check, add `--pdf OUTPUT.pdf`. The verifier uses Pandoc locally and does not access the network. A passing result is required before rendering a semantic-only draft.

Render the draft to a new candidate beside the requested final PDF, such as `report.candidate.pdf`. If that candidate path exists, choose a free suffix such as `report.candidate-2.pdf`. Do not render over the requested target or reuse an existing candidate. Run the verifier again with `--pdf` set to that candidate, save its JSON result, then promote only that exact candidate:

```text
python PATH_TO_SKILL/scripts/promote_verified_pdf.py report.candidate.pdf report.pdf --source report.md --draft report.publish-draft.md --verifier-result fidelity-result.json
```

The helper requires a passing `semantic-fidelity` result with PDF text coverage, compares its PDF SHA-256 with the candidate and its source/draft hashes with the current files, and uses same-directory `os.replace` for promotion. It refuses a failed verifier, changed source or draft, missing or mismatched hash, non-PDF paths, and cross-directory promotion. If verification or promotion fails, preserve the existing target and report the error. A candidate that failed verification can be deleted after reporting unless the user asks to inspect it.

If the first fidelity check fails, use the returned code and detail to inspect the sidecar diff and the selected Profile guide. Correct only a syntax/structure mistake within the user-approved semantic change. Do not add unrelated wrappers, loosen the allowlist, or edit protected text to force a pass. Re-run the verifier; if it still fails or requires a content change, stop and report the blocker. If an authorized content edit was requested, show that change separately and do not describe it as a semantic-only pass.

The allowlist contains `schema_version: "1"`, the exact `source_sha256`, a `profile`, optional scalar `metadata_additions`, `wrappers`, and `node_updates`. Every inserted fenced Div must have a unique ID listed in `wrappers`, with its exact classes and attributes. Node updates identify an unchanged source AST node using `inventory` output, then list only added classes or attributes. The verifier rejects any content, structure, existing attribute, resource target, or unlisted component change.

For intentional text editing, use the content-edit authorization explicitly given by the user. Preserve the original and sidecar, show a textual diff, and do not claim that a semantic-only fidelity pass authorizes or validates content changes.

## Hash and Markdown inventory

Get source hash and eligible nodes with:

```text
python PATH_TO_SKILL/scripts/verify_semantic_fidelity.py inventory SOURCE --format json
```

The verifier’s original-file hash detects changes to the protected source after review. It parses a copy of source and draft with Pandoc, checks structural and semantic content, validates component contracts that can drop or misplace content, and can check visible text coverage in the rendered PDF. Raw TeX/HTML blocks are kept as AST leaves and are not automatically authorized for semantic rewriting.

Do not treat equal word counts or equal AST leaf text alone as sufficient proof. Also inspect the diff and preserve heading hierarchy, table relationships, citation targets, and non-text resources.
