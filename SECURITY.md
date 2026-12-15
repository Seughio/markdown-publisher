# Security policy

Run Markdown Publisher locally with trusted Markdown, wheels, tool binaries, and project directories. A manuscript can reference images, bibliographies, and CSL files outside its own directory, including through symlinks. Use a restricted account or isolated environment with only the files needed for the job if processing external documents. The CLI is unsuitable as an unrestricted upload-and-convert service.

Machine-readable output and compiler diagnostics may include local paths or fragments of manuscript text. Redact them before sharing logs. Report vulnerabilities privately through GitHub's Security tab once private reporting is enabled.
