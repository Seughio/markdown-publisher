# File-level provenance

[ASSET-PROVENANCE.csv](ASSET-PROVENANCE.csv) records the origin, license, role, disposition, and SHA-256 of each engine, Skill, installer, documentation, sample, and bundled font file covered by the audit. Historical locations are given relative to the private development tree so the maintainer can cross-check them.

- Accepted source copies and subsequent candidate edits are identified separately in the CSV. The original engine, templates, filters, Skill, syntax theme, and release code are MIT under the maintainer's grant.
- Font binaries were compared against the JetBrains Mono 2.304, Sarasa Mono SC 1.0.44, and Libertinus 7.051 distribution archives. The official Sarasa Mono SC TTF archive matches the SHA-256 published on GitHub. The redistributed notices match the upstream texts. [Third-party notices](THIRD-PARTY-NOTICES.md)
- The theme file is byte-identical to the Developer Docs profile source. Its name, palette and syntax scope assignments match the project's design specification. The Research Paper profile reused the same theme.
- The public sample corpus contains no separate image or CSL assets. Derived PDFs and previews are traced to the approved Markdown inputs. [Gallery attribution](samples/ATTRIBUTION.md)
