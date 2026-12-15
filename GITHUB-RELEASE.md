# GitHub listing and release

## Repository description

Publication-focused Markdown to PDF with ten layouts, an optional Agent Skill, and deterministic local rendering.

## Topics

`markdown`, `pdf`, `typst`, `pandoc`, `publishing`, `agent-skill`, `document-layout`, `python`

## Social preview

Upload [social-preview.png](docs/brand/social-preview.png) in GitHub repository settings under Social preview. It is 1280 × 640 pixels. The vector artwork is [social-preview.svg](brand/artwork/social-preview.svg).

## v0.1.0 release notes

Paste [the prepared release notes](validation/RELEASE-NOTES.md) into the GitHub Release form. Tag the source as `v0.1.0`, target the default branch, and attach:

- `dist/r1/markdown-publisher-v0.1.0.zip`
- `dist/r1/markdown_publishing_engine-0.1.0-py3-none-any.whl`
- `dist/r1/SHA256SUMS`

Copy the two digest values from `SHA256SUMS` into the release description or attach the file unchanged. Publish only after the default branch passes hosted Windows and Linux CI and the maintainer has reviewed the final repository and these exact asset hashes.
