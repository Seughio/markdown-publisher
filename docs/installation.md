# Installation

Use Python 3.11 or newer. Install Pandoc, Typst, Poppler, and any required system fonts separately. Their tested versions and supported Agent hosts are listed in [hosts.md](hosts.md).

Install static Noto Sans SC and Noto Serif SC, or set `TYPST_FONT_PATHS` to their directory. Typst supplies the default Libertinus Serif, New Computer Modern Math, and DejaVu Sans Mono. The engine bundles the additional code and math fonts required by Developer Docs and Research Paper. [Noto CJK fonts](https://github.com/notofonts/noto-cjk)

From the extracted release package, create a project-local engine installation:

```powershell
python .\install\manage_engine.py install --project-root .
```

Install the Skill for a Codex project:

```powershell
python .\install\manage_skill.py install --host codex --scope project --project-root .
```

For other hosts and maintenance commands, see [usage.md](usage.md). Verify the release file hashes with `python install/verify_release.py` before installation.
