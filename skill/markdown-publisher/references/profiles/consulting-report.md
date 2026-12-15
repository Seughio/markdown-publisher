# Consulting Report

Use this profile for executive decisions, market outlooks, organizational recommendations, and client-facing analysis.

Organize the report around the decision the reader must make. Put the executive summary and supported findings before detailed evidence, then move from evidence to implication and action. A `.finding` should connect a claim with its evidence nearby. A `.decision` should state an actionable choice already supported by the report. Keep trends, scope, units, sample size, and data caveats visible beside charts and tables.

Use `.insights` when three short conclusions need to be scanned before the supporting analysis. Use `.kpis` only for exactly three existing measures that are comparable enough to read together. The visual system is intentionally not a dashboard: repeated cards or highlights compete with the argument. Reserve the KPI row for values the reader will actually use to judge a decision.

## Supported syntax

- `.decision`, `.finding`, `.exhibit-note`, and `.exhibit` provide report semantics. Exhibits are kept together as a unit and may leave space around them.
- `.kpis` and `.insights` each require exactly three nested `.card` blocks. Each card needs `value` and `label`; `note` is optional.
- `.insights` retains each card’s body text. `.kpis` intentionally does not render card body content.
- Markdown tables and figures remain supported. Front matter may include `report-id`, `report-series`, `report-category`, `organization`, and `confidentiality`.

## Editorial use

Use `.decision` for an actual decision point, `.finding` for a supported finding, and `.exhibit` to keep a real chart or table with its source note. Use three KPI cards only when three existing, comparable values materially help the executive reader. Use `.insights` only when three established findings can be stated without rewriting their evidence.

Do not invent, split, round, or relabel metrics to fill three cards. Do not place important prose in a `.kpis` card body because it will be discarded by the template. If there are fewer than three items, use a normal paragraph or table.

## Constraints and fallback

Two-item or four-item KPI sets and missing `value`/`label` fail the component contract. `.exhibit` may create significant white space for a tall block. Preserve the report’s order and keep ordinary Markdown when a component does not fit.

See [verified Consulting Report examples](../examples/README.md#consulting-report) for a concise finding sequence and the KPI body-content trap.
