# Project history and archive

## Milestones

- **M0–M2.2** established the Markdown parsing experiments, preservation constraints, academic-note profile, and semantic verification.
- **M3** consolidated the shared publication system and technical-report layouts.
- **M4** added research-paper, developer-docs, editorial-essay, and consulting-report profiles, then froze the accepted visual assets.
- **M5** integrated the engine, canonical Skill, installation lifecycle, tests, and ten-layout acceptance corpus.
- **v0.1.0** prepared an independent public source tree, applied MIT to original project work, documented upstream notices, audited the sample corpus, and staged detached release assets.
- **Brand edition** added the approved bilingual identity, original engraving, layout guide, design-notes volume, and editable build sources.

## Archive locations

The complete M0–M5 development tree remains in the sibling `md2pdf` workspace. It includes historical baselines, validation evidence, approved publications, and original design references. It was not copied into the public repository. The complete Astra brand-kit ZIP and rendered review captures remain in `dist/brand-kit/` in this candidate workspace and are excluded from the public source archive and installer ZIP.

The public repository retains the final source assets required to reproduce the brand edition under `brand/` and `docs/brand/`. These files are enumerated in [brand/SHA256SUMS](brand/SHA256SUMS). Engine source and runtime assets remain in `src/mdpub/`. Release assembly is driven by `validation/build_release.py`.

## Freeze manifest

The frozen publication profiles and templates are inventoried in [ASSET-PROVENANCE.csv](ASSET-PROVENANCE.csv). The ten public Gallery sources, PDFs and previews are hashed in [samples/samples.json](samples/samples.json). Brand edition manuscripts, figures, page PDFs and fonts are listed in [docs/brand/press/proofs.json](docs/brand/press/proofs.json). Brand source artwork and build inputs are hashed in [brand/SHA256SUMS](brand/SHA256SUMS).

When preserving a recovery copy, include the public source tree, the final ZIP and wheel, their SHA-256 file, the M0–M5 sibling workspace, and the original brand-kit archive. Do not include local virtual environments or `verification-output/` caches.
