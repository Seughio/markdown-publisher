# Profile and layout selection

Use the document’s purpose, intended reader, structure, and metadata together. The file name alone is weak evidence. Select the profile that matches the job the document must do.

| Profile | Choose when | Main distinction |
| --- | --- | --- |
| `academic-notes` | Teaching notes, course material, worked examples, or a study/review handout | Learning sequence and explanation are the organizing purpose |
| `technical-report` | Engineering assessment, design review, commissioning, measurement, or technical publication | Evidence, method, specification, and engineering interpretation are central |
| `editorial-essay` | A literary or argumentative essay whose prose is the primary form | Continuous authored prose is the publication structure |
| `consulting-report` | Executive decisions, market analysis, recommendations, or client-facing findings | Decision, finding, and business implication organize the document |
| `developer-docs` | API reference, CLI guide, SDK manual, or implementation documentation | The reader is learning to use a software interface or procedure |
| `research-paper` | Original research, scholarly review, or journal-style academic article | Scholarly claims, citations, methods, results, and bibliography form the argument |

## Reliable signals

- Bibliography, citation keys, DOI, abstract, research methods/results, or scholarly declarations support `research-paper`. A bibliography by itself is insufficient when the document is teaching material about sources.
- API signatures, endpoint tables, command examples, configuration blocks, and procedural instructions support `developer-docs` when the reader’s task is to use software.
- Measurements, test evidence, requirements, engineering recommendations, or design alternatives support `technical-report`.
- Executive audience, options, decisions, recommendations, KPI evidence, or commercial outlook support `consulting-report`.
- A syllabus, lesson sequence, learning objectives, worked examples, and explanatory exercises support `academic-notes`.
- Literary analysis, reflective argument, or an essay organized around authored prose supports `editorial-essay`.

## Confusable cases

- `research-paper/review` means a scholarly literature review. `academic-notes/review` means a study or revision layout. Use the document’s purpose, not the shared word.
- `developer-docs` explains how to call or configure a system. `technical-report` evaluates its engineering properties or test evidence.
- `consulting-report` recommends a decision for an organization. `technical-report` documents technical evidence and engineering judgment, even if it ends with a recommendation.
- `academic-notes` teaches a topic. `research-paper` advances or synthesizes scholarly claims for a research readership.
- `editorial-essay` has no special semantic component vocabulary. Do not invent callouts to make it look more designed.

## Layout selection

- Follow an explicit layout request.
- `academic-notes`: `textbook` for coherent instructional chapters; `annotated` when short explanatory notes belong beside matching paragraphs; `review` for concise revision material.
- `technical-report`: `engineering-review` for evidence-led assessment and vertical paired comparisons; `technical-publication` for a more formal report with supported local columns.
- `editorial-essay`: `literary`.
- `consulting-report`: `executive-analysis`.
- `developer-docs`: `field-guide`.
- `research-paper`: `journal` for a conventional research article; `review` for scholarly synthesis where margin notes are requested or useful.
- If no evidence supports a non-default layout, use the registry default. Never add content or force a layout merely to activate a component.

Resolve a clear choice directly. Ask at most one question when intended audience or publication purpose leaves two materially different profiles equally likely.
