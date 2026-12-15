# Technical Report

Use this profile for engineering assessment, design review, commissioning evidence, measurements, and formal technical publication. Preserve the distinction between evidence, interpretation, and recommendation.

## Choose the engineering reading path

- `engineering-review` is for an assessor who must inspect requirements, evidence status, findings, and corrective actions. Keep criteria and findings discrete. Use evidence labels only where the source establishes whether a claim is measured, specified, illustrative, or pending. The layout emphasizes the review trail and stacks paired comparisons for deliberate top-to-bottom reading.
- `technical-publication` is for a reader following a continuous technical account. Keep method, result, and interpretation in the narrative sequence. Use local `.columns` or `.pair` only for short, balanced material that benefits from simultaneous comparison. Long derivations and evidence explanations need the full measure.

Across both layouts, place each chart or table beside the paragraph that introduces the evidence question. Explain what was measured and under which boundary before interpreting the trend. Do not put a chart first merely because it is visually prominent. Separate vendor specification from observed performance, and state the scope before drawing implications. A `.ledger` is useful when a handful of quantitative findings share traceable references. A `.analysis` is useful when method, figure, and reading form one compact three-part unit. Neither component should replace the reasoning around it.

Visual rhythm should alternate substantive prose with evidence at the point of need. Repeated evidence badges, strips, and side-by-side blocks flatten the hierarchy. When an item needs several paragraphs or qualifications, keep it as prose instead of compressing it into a panel.

## Supported syntax

- Chapter headings accept `code`, `aux`, and `deck` attributes for the report’s existing heading system.
- `.prose` and `.clause` support editorial prose and numbered clauses. `.clause` uses `code` and `ref` attributes and expects a heading followed by body content.
- `.analysis` contains exactly three blocks in order: method, figure, interpretation.
- `.ledger` groups `.metric` blocks. Every metric needs `value` and an existing `ref`; optional `status` is source-provided.
- `.pair` and `.inset-pair` contain exactly two `.column` blocks. `.columns` marks a local two-column region. `.wide` requests a wider region.
- `.figure` starts with one image and can include `.source` afterward. `.lead` is a short lead of at most 260 characters. `.technical-table` and `.equation` provide table and single-equation semantics.
- Evidence wrappers include `.measured`, `.specification`, `.illustrative`, and `.pending`. Use only when the source establishes the evidence status.
- Front matter may use `report-meta`, `evidence-legend`, and the report metadata supported by the selected layout.

## Editorial use

Use `.analysis` only when all three method, evidence, and reading blocks already exist. Keep engineering comparisons in `.pair` only when the two sides are genuinely comparable. The `engineering-review` layout stacks pairs vertically; `technical-publication` can place supported local columns side by side. Apply `.columns` only to content deliberately grouped together.

The status label records source evidence. Do not infer “measured” from a precise-looking number or “specification” from formal wording. Do not split paragraphs or turn them into metrics to fill a ledger.

## Constraints and fallback

Malformed `.analysis`, `.ledger`, `.pair`, `.clause`, `.figure`, or `.equation` structures may fail the filter. Fix only with permission and without losing content. Keep ordinary prose and tables when requirements are unmet. Long `.lead` text should remain an ordinary paragraph. Unsupported classes retain Markdown content without a guaranteed report component.

See [verified Technical Report examples](../examples/README.md#technical-report) for an evidence-led review and a continuous publication layout.
