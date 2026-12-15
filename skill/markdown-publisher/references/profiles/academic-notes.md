# Academic Notes

Use this guide for teaching and study material. Select a component only when it makes an existing learning relationship easier to see. Plain headings, paragraphs, lists, tables, math, and examples already publish well.

## Choose the learning path

- `textbook` supports cumulative teaching. Keep prerequisite → explanation → worked example → practice in that order. Use headings to mark a real change in learning objective, not every short paragraph. The layout carries long-form continuity and is the safest choice when the source has no explicit annotation or revision structure.
- `annotated` serves readers who need a short explanation beside the exact definition, step, or paragraph it qualifies. Use adjacent `.note` blocks only where the relationship is immediate. A note that explains a whole section, contains media, or cannot fit beside its anchor should remain in the main flow. The filter pairs only eligible short content and otherwise returns it to sequential reading.
- `review` supports retrieval and exam preparation. Group a few concise, independent recall cues or exercises near a revision topic. Use cards only when the items are truly parallel. Long explanations and derivations belong in the normal page flow.

The layouts change how relationships are shown, not what the notes mean. Do not force a short source into a card grid or turn a textbook chapter into marginalia to make the pages look varied. Leave breathing room around a worked example and its derivation so a learner can follow the reasoning without competing callouts.

## Supported syntax

- `::: example`, `.definition`, `.warning`, `.answer`, `.step`, or `.note` create named instructional blocks. Optional `label` and `title` attributes are display text. An identifier such as `#newton-second-law` is an anchor.
- `.equation` must contain exactly one display-math expression.
- `.chapter-nav` expects a single unordered list.
- `.cards` contains one or more nested `.card` blocks. Cards are suitable for short parallel items, roughly 190 Chinese characters or fewer each. The card body must be in the nested card blocks.
- `.keep` keeps a short block together across pagination. `.wide` requests a wide table/figure placement. `.table-caption` supplies table caption semantics.
- Front matter may include `title`, `subtitle`, `author`, `date`, `abstract`, `keywords`, and `lang`.

## Editorial use

Use `.definition` for a term whose boundaries matter, `.example` for an actual worked example, `.warning` for a real misconception or hazard, and `.answer` for an answer already present in the source. Use `.step` only for a true ordered procedure. A short `note` should add a useful qualification. Keep parallel cards only when each item is independently meaningful and similarly brief.

Do not convert ordinary paragraphs into cards or callouts to increase visual variety. Do not create a missing answer, warning, example, or chapter link. Long card content belongs in normal sequential prose.

## Constraints and fallback

`.cards` activates only when its children are `.card` blocks. Malformed `.chapter-nav` or `.equation` structures may fail conversion. When the relationship is uncertain, leave the original Markdown structure in place. Unsupported classes do not gain a promised special presentation. The source content remains the authority.

See [verified Academic Notes examples](../examples/README.md#academic-notes) for textbook, annotation, and review cases, including a weak card use case.
