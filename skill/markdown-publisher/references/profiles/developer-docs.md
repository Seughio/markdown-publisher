# Developer Docs

Use `developer-docs/field-guide` when readers need to use a software interface, command, API, configuration, SDK, or procedure.

Order content by the developer’s task: prerequisites, minimal successful path, expected output, options, failure states, and reference details. Keep runnable commands beside the explanation of where and why to run them. Put literal output in an output block so it cannot be mistaken for input. A code title should identify a useful file, command, or state, not repeat the adjacent heading.

Use a callout only when the reader needs to notice a genuine risk, prerequisite, or shortcut at the point where it matters. Many consecutive callouts weaken urgency. Keep parameter names, types, defaults, constraints, and descriptions in their original relationships in API tables. Preserve code exactly unless the user authorizes code edits. The layout’s code typography already supplies visual hierarchy, so do not add semantic labels to every fence.

## Supported syntax

- Callout fenced Divs use a supported type as their first class: `.note`, `.info`, `.tip`, `.caution`, `.attention`, `.warning`, or `.danger`. Optional `title` supplies a heading. There is no required `.callout` wrapper class.
- Code fences may include language and `title`, `kind`, `numbers`, or `header` attributes. Explicit `kind` overrides automatic classification.
- Automatic code kinds include `tree`, `output`, `command`, `shell`, `config`, `signature`, and `listing`. Typst gives `tree`, `output`, and `command` specialized treatment; other kinds use the standard code presentation.
- Tables accept `table-kind`, `columns`, `continued`, and semantic column attributes. Recognized API parameter headings also influence column widths.

## Editorial use

Keep commands copyable and complete. Identify shell or language only when known. Use `output` for literal output and `command` for executable input. A caution or warning must describe a real condition present in the source. Parameter tables need stable parameter, type, requirement, and description relationships.

Do not rewrite code for visual consistency. Do not mark arbitrary prose as command output. Do not use warning styling for routine notes.

## Constraints and fallback

If `kind` is unrecognized, standard code presentation applies. Long code may continue across pages with a repeated header. An unsupported first Div class has no guaranteed callout style. Preserve all code and use a plain fenced block when the semantic kind is uncertain.

See [verified Developer Docs examples](../examples/README.md#developer-docs) for a task-oriented command/output pairing and a misplaced-warning counterexample.
