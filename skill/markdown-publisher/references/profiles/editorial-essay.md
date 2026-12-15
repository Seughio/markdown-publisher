# Editorial Essay

Use `editorial-essay/literary` when the document’s authored prose, argument, literary reading, or reflection is the primary form. This profile uses standard Markdown structure rather than custom publication Divs.

Keep the essay’s argument and paragraph movement in control of the page. Use headings only where the thought changes scale or direction. The template’s typography, margins, and paragraph rhythm provide the visual structure; additional semantic blocks would interrupt that reading. Preserve quotations and attribution in place.

## Supported syntax

Use Markdown headings, paragraphs, block quotes, footnotes, lists, code, and math. Front matter can include `essay-type`, `short-title`, `subtitle`, `abstract`, `author`, `date`, and `lang`. When there is no title metadata, the first H1 can supply the title.

## Editorial use

Preserve paragraph sequence, quotation attribution, footnotes, and the author’s voice. Use headings to reflect the argument already present. Provide metadata only when it is known.

## Constraints and fallback

There is no supported `.essay-callout` or custom essay component vocabulary. Do not add cards, color blocks, or side notes. Standard Markdown is the complete input. Unsupported classes have no guaranteed essay styling. Leave uncertain structure as prose.

Editorial Essay intentionally has no separate component-example catalogue. Its canonical example is an ordinary essay built from headings and prose.
