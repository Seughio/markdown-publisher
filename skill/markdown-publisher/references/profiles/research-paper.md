# Research Paper

Use this profile for original research and scholarly synthesis. Keep claims, methods, results, qualifications, citations, figures, tables, and references in their source order and preserve their relationships.

## Choose the scholarly reading path

- `journal` serves a conventional article whose contribution is an original or formally reported study. Establish the research question, method, evidence, and conclusion in the article’s argument order. The body is two-column; wide figures, tables, or code should be reserved for material that truly requires the full measure. Keep each caption, note, and source attached to its object. A cross-column object should follow its first substantive discussion closely, while remaining in the source’s scholarly order.
- `review` serves synthesis across a body of literature. Organize by themes, concepts, comparison dimensions, or unresolved questions rather than turning each citation into a one-paragraph abstract. A broad comparison matrix is useful when rows and columns encode stable dimensions. Margin notes should carry a local definition, citation cue, or concise engineering qualification tied to the adjacent passage. They are optional and may fall back into the main text when they are too long or space is tight.

Use a figure for evidence or a conceptual relation that is harder to explain in prose. Use a table when readers need precise lookup or cross-study comparison. Put interpretation in the surrounding text, not only in a caption or table note. Numbered equations need an in-text reason to exist and a stable reference target. Theorem environments should represent claims with stated assumptions and proof status. Highlights and key points should report content already present in the article, never generated conclusions.

The visual cadence should preserve uninterrupted reasoning between section headings. Avoid placing a box, equation wrapper, table, and figure consecutively when one ordinary paragraph can explain the transitions. Journal and Review have distinct reading jobs despite sharing many component names. A Research Paper `review` is still scholarly synthesis, not a student revision handout.

## Supported syntax

- `.equation` contains one standalone display equation. `.figure` starts with one image Figure, followed only by supported `.source` or `.figure-note` blocks.
- `.research-table`, `.matrix`, and `.comparison-matrix` start with one Markdown table and may be followed by `.source` or `.table-note`. Wide tables with at least five columns span both columns automatically.
- `.theorem`, `.lemma`, `.proposition`, `.corollary`, `.definition`, `.remark`, `.example`, and `.proof` mark actual formal statements and proofs. `.appendix` and `.declarations` structure existing content.
- `.key-points`, `.highlights`, `.topic-box`, `.box`, `.synthesis`, `.future-issues`, `.summary-points`, `.sidenote`, `.margin-note`, `.term-note`, `.glossary`, `.key-papers`, and `.engineering-note` are supported editorial components. Use them only when the content truly serves that function.
- `.wide` requests full-width treatment. Figure and table attributes include supported numbering, width, placement, caption, and column hints documented in the Research Paper syntax guide.
- BibTeX or CSL references use Pandoc citations and local bibliography/CSL files. DOI links should come from source metadata or the cited record. Do not fabricate missing sources.

## Editorial use

Use a Journal for a conventional research paper and Review for scholarly synthesis. Distinguish both from `academic-notes/review`, which is a revision handout. A figure’s source note belongs to its figure; a table note belongs to its table. Add theorem labels only to claims that are already stated formally. Margin notes should be concise annotations, not containers for sections of the argument.

## Constraints and fallback

Malformed equation, figure, or table wrappers may fail conversion. Citation keys without a local bibliography fail; never guess citations or DOI values. In Review, overlong margin notes can move into the main text. Journal notes use a restrained inline note treatment. Dense figure floats, last-page reference balance, very wide tables, and extra-long formulas have known pagination limits. Retain ordinary Markdown where component boundaries are unclear, then inspect the rendered PDF when those constructs matter.

See [verified Research Paper examples](../examples/README.md#research-paper) for journal equation/table relationships and a review matrix with local notes.
