# Architecture

Markdown Publisher separates the agent-facing canonical Skill from the deterministic `mdpub` engine. The Skill routes a request to a document profile and coordinates review and authorization. The engine transforms Markdown through Pandoc, applies publication assets, and renders through Typst. Verification checks the output before a candidate PDF is promoted.

The profile guides define publication choices. Engine assets provide templates, Lua filters, CSL data, and fonts. The installer places the engine in a project-local environment and installs the Skill into an explicitly selected host scope.

The wheel includes the runtime assets, MIT license and third-party notices. [License audit](../LICENSE-AUDIT.md)
