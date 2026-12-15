# Engine setup

The Skill provides a portable CLI launcher, while the engine wheel is installed separately. Run `scripts/mdpub_cli.py` and let it resolve the installation. It must not crawl unrelated directories or guess paths. Pass the source Markdown or PDF by its absolute path if the host may run shell commands from another working directory. The launcher searches only the source’s ancestor folders for a project-local `.mdpub` environment.

## Preferred project-local setup

When installed from the complete v0.1.0 release bundle, use its offline engine installer once in the project root:

```text
python PATH_TO_RELEASE/install/manage_engine.py install --project-root PROJECT_ROOT
```

The helper creates a `.mdpub` virtual environment under the project root and installs the bundled engine and Python dependency wheels without network access. It refuses to replace an existing `.mdpub` directory and removes the newly created environment if installation fails, so setup can be retried after the cause is fixed. Keep the release bundle, environment, source files, and outputs in workspace-managed locations. Pandoc, Typst, Poppler (for PDF checks), and required fonts remain separate dependencies. Configure `MD2PDF_PANDOC` and `MD2PDF_TYPST` in the host/workspace process environment when they are not already on PATH.

For a standalone engine wheel installation outside the release bundle, use `scripts/setup_project_engine.py` and provide the wheel path explicitly.

For an existing supported Python environment, install the wheel into that environment and expose `mdpub` on PATH. The launcher also accepts `MDPUB_EXECUTABLE` when a host explicitly configures an engine executable.

## Runtime failure

If the launcher reports that `mdpub` is unavailable, stop and report the exact error. Do not search unrelated directories, virtual environment caches, or package caches. Ask the workspace owner to supply the approved wheel or configure an existing engine installation before retrying.
