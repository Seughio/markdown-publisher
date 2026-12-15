---
title: "Inspect a Local Installation"
document-kind: Command Guide
---

# Check Available Profiles

Run this command from a terminal where `mdpub` is installed.

```{.powershell kind="command" title="List profiles"}
mdpub profiles --format json
```

The response lists each supported profile and layout.

```{.text kind="output" title="Example response"}
academic-notes: textbook
```

::: {.note title="Environment"}
The command reports the installed registry. It does not check the Pandoc or Typst runtime.
:::
