[Markdown Publisher](../README.md) · [简体中文使用指南](usage.md) · [Printed examples](brand/layouts.md)

# Publish a Markdown document

Use the [source quick start](../README.md#quick-start) or [offline installer](../README.md#offline-installation) to set up the engine and the PowerShell variable `$mdpub`. The examples below run in that shell, from the project root.

## Choose a layout

The profile describes the kind of document. The layout describes how the reader will use it. An instructor might teach from a worked example, annotate a definition beside the text, or prepare a revision sheet. All three belong to `academic-notes`.

```powershell
& $mdpub profiles --format json
$dir = "samples/source"
$file = "academic-annotated.md"
$paper = "$dir/$file"
& $mdpub inspect $paper
& $mdpub convert $paper `
  --profile academic-notes `
  --layout annotated `
  -o notes.pdf
```

[Compare the three teaching layouts](brand/layouts.md#academic-notes) · [View the original](../samples/source/academic-annotated.md) · [Read the reference PDF](../samples/academic-annotated.pdf)

To keep a layout choice with your manuscript, put the metadata block at the start of the file. For example, save the following as `lesson.md` in a new working directory.

```markdown
---
title: "Reading a Page"
document-type: academic-notes
layout: annotated
lang: en
---

# A note in the margin

Keep a short explanation near
the phrase it qualifies.

::: {.note}
An extended discussion belongs
in the body.
:::
```

Pass the path of the new file to `convert`. Without `-o`, the engine writes `lesson.pdf` next to it. Flags override the matching metadata fields. Use a new output name to keep an earlier edition.

## Check the result

```powershell
& $mdpub check notes.pdf `
  --format json
```

`convert` already checks the PDF before replacing an existing target. Use `check` to inspect a saved copy. Compare the page count, font list and SHA-256 digest with your own previous build. To reproduce the same bytes, keep the exact input files, fonts and toolchain fixed.

For a different format, use the [layout index](brand/layouts.md). Every entry has a small example, a full manuscript and its printed page. Each input is UTF-8 Markdown. Keep the layout-specific markup with the profile that defines it.

## Use the Skill

Once you have [installed the Skill](../README.md#agent-skill), tell it the audience and the reading task. An ordinary request can select the layout without changing the text.

> $markdown-publisher Publish my lecture notes for a class reading alongside the examples. Keep my wording and tell me which layout you chose.

If a passage already explains a nearby term, you may want it in the margin. Ask for that specific markup and approve the changes separately.

> $markdown-publisher On a copy of my annotated notes, mark only the short definition following the first paragraph as a note. Show the diff and verify the text and PDF before replacing the output.

Keep the original, the draft and the verification result together. The [authorization guide](../skill/markdown-publisher/references/preservation-and-authorization.md) describes the allowed changes and the verification steps.

## Diagnose a conversion

| Symptom | First check |
| --- | --- |
| Missing tool or font | Run `& $mdpub doctor`. Check the [font setup](installation.md) and the versions in [known limits](known-limits.md). |
| Unsupported combination | Read `& $mdpub profiles --format json`. Match the layout to its profile. |
| Missing image or reference | Check the path relative to the Markdown file. Provide the local bibliography and style file if required. |
| A table, long equation or figure is crowded | Inspect the final PDF. Review the surrounding source and the relevant profile instructions before editing. |

Use [trusted local inputs](../SECURITY.md). The Skill runs in the agent host you chose. Its data handling depends on that host.

[Architecture](architecture.md) · [Host notes](hosts.md) · [Design Notes PDF](brand/design-notes.pdf) · [License](../LICENSE)
