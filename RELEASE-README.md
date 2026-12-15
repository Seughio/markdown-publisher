# Markdown Publisher v0.1.0

Markdown Publisher turns trusted local Markdown into a checked, publication-ready PDF. It provides six profiles and ten layouts. The optional Agent Skill can choose a layout from reader intent and guide semantic enhancements when explicitly approved. The CLI works without an Agent.

## Install

Install Python 3.11+, Pandoc 3.8 or 3.9, Typst 0.14.2, Poppler, and static Noto Sans SC and Noto Serif SC. Unzip this package into your project and verify it.

```powershell
python install/verify_release.py
python install/manage_engine.py install --project-root .
python install/manage_engine.py doctor --project-root .
$mdpub = ".\.mdpub\Scripts\mdpub.exe"
& $mdpub profiles
& $mdpub convert .\samples\source\research-journal.md --profile research-paper --layout journal -o paper.pdf
```

The optional Codex project Skill installs with `python install/manage_skill.py install --host codex --scope project --project-root .`. Open a new Codex session after installation.

## Package contents

- `engine/` contains the source-built Markdown Publisher wheel and the pypdf dependency wheel.
- `install/` contains offline engine and Skill installers, integrity verification and symlink-protected directory operations.
- `samples/` contains the ten layout sources, PDFs, previews and individual attribution.
- `docs/` contains architecture, installation, operation, maintenance, host compatibility and limitations.

For the editable identity, original illustrations, full bilingual layout guides and design-notes volume, use the source repository. They are not duplicated in this offline installer.

## Compatibility

GitHub Actions completed the source tests, wheel build, detached offline installation and all ten layouts on Windows and Ubuntu with Python 3.11/3.12, Pandoc 3.8, Typst 0.14.2 and Poppler. Windows 11 was also tested locally with Pandoc 3.9.0.2. macOS remains unvalidated. Other Agent hosts have setup instructions but no invocation test.

Use trusted Markdown, local resources and tool binaries. A document can reference local files accessible to the current account. This package is a local publishing tool, not a service for unrestricted external uploads. [Security policy](SECURITY.md)

Project-authored work uses the MIT License. Fonts and dependencies retain their upstream licenses in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
