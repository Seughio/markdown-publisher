# Contributing

Contributions should preserve the project's publication quality and content fidelity. Start with a focused issue describing the user need, expected behavior, and affected profile or runtime. Keep changes scoped and include a reproducible example for behavior changes.

Before submitting, run the test suite and relevant release validation. Do not submit manuscripts, PDFs, images, fonts, or other assets unless their redistribution rights are documented. Do not include credentials, personal data, local machine paths, or private agent logs.

Run `python -m unittest discover -s tests -v` with Pandoc available. Run `python -m build` to check the source and wheel builds. For release changes, follow the workflow in `.github/workflows/ci.yml` to exercise the offline installers and all ten layouts.

Project contributions are submitted under the MIT License. Include the source, version, and redistribution terms for any third-party material.
