# Markdown Publisher v0.1.0

Markdown Publisher turns Markdown into publication-ready PDFs through six profiles and ten layouts. An optional agent Skill can select a profile and guide explicitly approved semantic enhancements through a content-fidelity check. The engine renders locally with Pandoc and Typst.

- The offline ZIP contains the engine wheel, pypdf wheel, project-local installers, canonical Skill, documentation, and ten Gallery examples. Compare its SHA-256 against the accompanying digest file before extracting.
- The standalone wheel can be installed into an existing Python 3.11+ environment. Install Pandoc 3.8 or later in the 3.x line, Typst 0.14.2, Poppler, and static Noto Sans SC and Noto Serif SC. Run `mdpub doctor` before converting.
- The original work is MIT licensed. Bundled fonts retain SIL OFL 1.1, and the separate pypdf wheel retains BSD-3-Clause.
- Windows 11 and Python 3.12 were tested for this candidate. Linux and macOS remain unverified on this revision. Use trusted Markdown and local resources.
