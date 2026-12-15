---
title: Inspect the Layout Registry
document-kind: Command Guide
subtitle: Check a local engine before choosing a layout
lang: en
---

# Read the installed registry

Use PowerShell in an environment where `mdpub` is on your path. The command returns structured data, so you can check the available choices without opening a manuscript.

```{.powershell kind="command" title="Count profiles and layouts"}
$registry = mdpub profiles --format json | ConvertFrom-Json
$registry.profiles.Count
($registry.profiles.layouts).Count
```

```{.text kind="output" title="Markdown Publisher 0.1.0"}
6
10
```

The first number counts the document profiles. The second counts the layout choices across them. A shared layout name can occur under more than one profile.

## Find the default layout

```{.powershell kind="command" title="Print each default"}
$registry.profiles | ForEach-Object {
    $_.id + " / " + $_.default_layout
}
```

```{.text kind="output" title="Profile and default layout"}
academic-notes / textbook
technical-report / engineering-review
editorial-essay / literary
consulting-report / executive-analysis
developer-docs / field-guide
research-paper / journal
```

::: {.note title="Defaults and overrides"}
A default applies when no layout is supplied by the command or the document. Use both flags to select a particular combination.
:::

# Publish a page

Run the following command from the repository root. Open `paper.pdf` to inspect the numbered equation and parameter table.

```{.powershell kind="command" title="Build the journal example"}
$source = "samples/source/research-journal.md"
mdpub convert $source --profile research-paper --layout journal -o paper.pdf
```

If conversion reports a missing dependency or font, use `mdpub doctor` to inspect the environment.
