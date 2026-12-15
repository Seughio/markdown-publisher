#import "common.typ": sans-face, serif-faces, mono-faces, math-face, fit-width, table-edges, a4-width, url-display, two-up
// Layouts share the same component hierarchy and use their own reading measures.
#let layouts = (
  textbook: (left: 28mm, right: 26mm, top: 21mm, bottom: 19mm, rail: 0mm, gap: 0mm,
    body: 10pt, leading: .66em, space: .48em, title: 21pt, chapter: 15.5pt,
    section: 11.5pt, code: 8.4pt, table: 9.2pt),
  annotated: (left: 17mm, right: 15mm, top: 20mm, bottom: 18mm, rail: 40mm, gap: 7.5mm,
    body: 9.8pt, leading: .66em, space: .48em, title: 20pt, chapter: 15pt,
    section: 11.2pt, code: 8.2pt, table: 9pt),
  review: (left: 22mm, right: 22mm, top: 21mm, bottom: 17mm, rail: 0mm, gap: 0mm,
    body: 9.4pt, leading: .58em, space: .42em, title: 19pt, chapter: 14pt,
    section: 10.8pt, code: 8pt, table: 8.8pt),
)

#let colors = (
  blue: (ink: rgb("#1B2733"), body: rgb("#222B33"), accent: rgb("#2A5C8A"),
    rule: rgb("#B9C4CC"), pale: rgb("#E9EFF4"), paper: rgb("#FCFCFA"), muted: rgb("#536373"),
    display: "bold", section: "semibold"),
  slate: (ink: rgb("#132C42"), body: rgb("#212B34"), accent: rgb("#386B8A"),
    rule: rgb("#B0C5D1"), pale: rgb("#E7F0F5"), paper: rgb("#FDFCF9"), muted: rgb("#4B636F"),
    display: "bold", section: "bold"),
  moss: (ink: rgb("#1C2825"), body: rgb("#212C28"), accent: rgb("#7C5A10"),
    rule: rgb("#BAC4BE"), pale: rgb("#F4EFDA"), paper: rgb("#FAFAF6"), muted: rgb("#54635D"),
    display: "bold", section: "bold"),
)

#let font-roles = (
  serif: (body: serif-faces, heading: (sans-face, serif-faces.first())),
  sans: (body: (sans-face,), heading: (sans-face,)),
)

#let presets = (
  textbook: (color: "blue", font: "serif"),
  annotated: (color: "slate", font: "serif"),
  review: (color: "moss", font: "sans"),
)
#let available-space = layout

#let plain-text(body) = {
  if body.has("text") { body.text }
  else if body.has("children") { body.children.map(plain-text).join() }
  else if body.has("body") { plain-text(body.body) }
  else if body == [ ] { " " }
  else { "" }
}

#let abbreviate(value, limit) = {
  let chars = value.clusters()
  if chars.len() <= limit { value } else { chars.slice(0, limit).join() + "…" }
}

#let publish(
  layout: "textbook", paper: "tinted", sidenotes: "right", major: 1, title: none,
  title-id: none, title-text: none, short-title: none, subtitle: none, authors: (),
  author-names: (), date: none, eyebrow: none, abstract: none, keywords: (), language: "zh-CN", doc,
) = {
  let l = layouts.at(layout)
  let c = colors.at(presets.at(layout).color)
  let f = font-roles.at(presets.at(layout).font)
  let sans = (sans-face,)
  let mono = mono-faces
  let is-annotated = layout == "annotated"
  let is-review = layout == "review"
  let outer = is-annotated and sidenotes == "outer"
  let note-margin = l.right + l.gap + l.rail
  let main-width = a4-width - l.left - note-margin
  let margin = if outer { (inside: l.left, outside: note-margin, top: l.top, bottom: l.bottom) }
    else { (left: l.left, right: note-margin, top: l.top, bottom: l.bottom) }
  let running-width = main-width + l.gap + l.rail
  let warn-ink = rgb("#8C361F")
  let warn-pale = rgb("#FCF5ED")
  let lang-parts = language.split("-")
  let lang = lower(lang-parts.first())
  let region = lang-parts.slice(1).find(part => part.len() == 2)
  let short = if short-title != none { abbreviate(plain-text(short-title), 24) }
    else if title-text != none { abbreviate(title-text, 24) }
    else { "" }

  let rule(paint: c.rule, weight: .4pt) = line(length: 100%, stroke: weight + paint)
  let tag(body, ink: c.accent) = text(font: sans, weight: "bold", size: 8.6pt, fill: ink, body)
  let caption(body) = {
    set par(justify: false)
    text(font: sans, size: 8.8pt, spacing: 100%, fill: c.ink, body)
  }

  let on-left(folio) = outer and calc.even(folio)
  let running(folio, body) = move(dx: if on-left(folio) { -l.gap - l.rail } else { 0pt },
    block(width: running-width, body))
  // Elastic full-measure container for Annotated layout:
  // - sidenotes: "right" -> spans main + rail cleanly, including across page breaks.
  // - sidenotes: "outer" -> unbreakable wide blocks dynamically align with the page's outer rail;
  //   multi-page breakable blocks stay in main-width since Typst cannot flip dx mid-table across recto/verso.
  let wide-measure(breakable: false, body) = {
    if not is-annotated {
      block(width: 100%, breakable: breakable, body)
    } else if not outer {
      block(width: running-width, breakable: breakable, body)
    } else if not breakable {
      context {
        let dx = if on-left(here().page()) { -l.gap - l.rail } else { 0pt }
        move(dx: dx, block(width: running-width, breakable: false, body))
      }
    } else {
      block(width: 100%, breakable: true, body)
    }
  }
  let rail-content(body) = block(width: 100%,
    inset: (top: 4pt), stroke: (top: .4pt + c.rule), body)

  // Locating the note inside its anchor block gives the final folio parity,
  // including when a sticky heading or an unbroken group moves the anchor.
  let rail-mark(body) = context {
    let dx = if on-left(here().page()) { -l.gap - l.rail } else { main-width + l.gap }
    place(top + left, dx: dx, block(width: l.rail, body))
  }
  let rail-pair(body, annotation) = available-space(size => {
    if size.width < main-width - 1pt { body; annotation }
    else {
      block(width: 100%, breakable: false)[
        #context {
          let height = measure(block(width: l.rail, annotation), width: l.rail).height
          rail-mark(annotation)
          grid(columns: (1fr, 0pt), body, block(height: height))
        }
      ]
    }
  })

  set document(title: title-text, author: author-names, keywords: keywords)
  set page("a4", margin: margin, fill: if paper == "white" { white } else { c.paper },
    header-ascent: 39%, footer-descent: 30%,
    header: context {
      let folio = here().page()
      if folio != 1 or title == none {
        let chapters = query(heading.where(level: major)).filter(head => {
          let pos = head.location().position()
          pos.page < folio or (pos.page == folio and pos.y < l.top + 40pt)
        })
        let name = if chapters.len() == 0 { "" }
          else { abbreviate(plain-text(chapters.last().body), 24) }
        if name != "" or short != "" {
          set text(font: sans, size: 8pt, fill: c.muted)
          let current = if name != short { name } else { "" }
          running(folio)[
            #grid(columns: (1fr, 1fr), column-gutter: 10pt,
              if on-left(folio) { current } else { short },
              align(right, if on-left(folio) { short } else { current }))
            #v(3.5pt)
            #rule(paint: c.accent, weight: .65pt)
          ]
        }
      }
    },
    footer: context {
      let folio = here().page()
      running(folio)[
        #rule(paint: c.accent, weight: .55pt)
        #v(3.5pt)
        #align(if on-left(folio) { left } else { right },
          text(font: sans, size: 9pt, weight: "bold", fill: c.accent, str(folio)))
      ]
    },
  )
  set text(font: f.body, size: l.body, fill: c.body, lang: lang, region: region,
    top-edge: .82em, bottom-edge: -.24em, spacing: if lang == "zh" { 88% } else { 100% })
  set smartquote(enabled: true)
  set par(leading: l.leading, spacing: l.space, justify: false)
  set par(justify: true, linebreaks: "optimized", justification-limits: (
    spacing: (min: 86%, max: 108%), tracking: (min: -.008em, max: .012em),
  )) if lang == "zh"
  set enum(spacing: .30em) if is-review
  set list(spacing: .30em) if is-review
  set heading(numbering: none)
  show heading: it => {
    let chapter = it.level == major
    let section = it.level == major + 1
    let contents(body) = text(font: f.heading,
      size: if chapter { l.chapter } else if section { l.section } else { l.body },
      weight: if chapter { c.display } else { c.section }, spacing: 100%, fill: c.ink, body)
    // Weak space can disappear next to a Pandoc block boundary.
    v(if chapter { 24pt } else { 14pt })
    block(above: 0pt, below: if chapter { 9pt } else { 5pt },
      breakable: false, sticky: true, width: 100%)[
      #set block(spacing: 0pt, sticky: false)
      #set par(justify: false, leading: .36em)
      #if chapter {
        context {
          let parts = if it.body.has("children") { it.body.children } else { (it.body,) }
          let first = parts.first(default: [])
          let heading-prefix = regex("^([0-9]+[.、]?|第.{1,8}[章节篇]|附录)([ 　]+|$)")
          let written = if first.has("text") { first.text.match(heading-prefix) }
          let marker = none
          let name = it.body
          if written != none and (parts.len() > 1 or written.end < first.text.len()) {
            marker = written.captures.first()
            let rest = (text(first.text.slice(written.end)),) + parts.slice(1)
            name = rest.join()
          } else if plain-text(it.body).match(regex("^([0-9]+[.、　 ]|第.{1,8}[章节篇]|附录)")) == none {
            let number = query(selector(heading.where(level: major)).before(it.location(), inclusive: true)).len()
            marker = (if number < 10 { "0" } else { "" }) + str(number)
          }
          if marker == none { contents(name) } else {
            grid(columns: (auto, 1fr), column-gutter: 9pt, align: left + horizon,
              text(font: sans, size: l.chapter * 1.07, weight: "bold", fill: c.accent, marker),
              contents(name),
            )
          }
        }
      } else { contents(it.body) }
    ]
  }

  show link: set text(fill: c.accent)
  show math.equation: set text(font: math-face, spacing: 100%)
  // Inset stays with a display formula at a page break and keeps its ink off neighboring paragraphs.
  show math.equation.where(block: true): it => block(breakable: false, inset: (y: 3.5pt),
    fit-width(it))


  set raw(tab-size: 4)
  show raw: set text(font: mono)
  show raw.where(block: true): it => {
    let long = it.text.split("\n").len() > 12 or it.text.len() > 1400
    let max-cols = it.text.split("\n").map(line => line.clusters().len()).fold(0, calc.max)
    let box-body = block(width: 100%, breakable: long,
      above: 10pt, below: 9pt, stroke: .4pt + c.rule, inset: (x: 10pt, y: 7pt), {
        set text(font: mono, size: l.code, spacing: 100%)
        set par(leading: .42em, spacing: 0pt, justify: false)
        set block(above: 0pt, below: .38em)
        it
      })
    if is-annotated and max-cols >= 48 and (not long or not outer) {
      wide-measure(breakable: long, box-body)
    } else {
      box-body
    }
  }
  show raw.line: it => available-space(size => context {
    if measure(box(it.body)).width <= size.width { it.body }
    else {
      // Each fragment is measured in the code font. The source line remains
      // in raw.text and visual wrapping leaves its characters in order.
      let chars = it.text.replace("\t", "    ").clusters()
      let columns = calc.max(1, calc.floor(size.width / measure(box("0")).width))
      let start = 0
      while start < chars.len() {
        let count = calc.min(columns, chars.len() - start)
        while count > 1 and measure(box(chars.slice(start, start + count).join())).width > size.width {
          count = calc.max(1, calc.floor(count * .84))
        }
        box(chars.slice(start, start + count).join())
        start += count
        if start < chars.len() { linebreak() }
      }
    }
  })

  set figure(numbering: none, supplement: none, gap: 6.5pt)
  show figure.where(kind: image): it => block(above: 10pt, below: 14pt, breakable: false,
    inset: (bottom: if is-annotated { 0pt } else { 5pt }))[
    #if is-annotated and it.caption != none and plain-text(it.caption.body).len() <= 180 {
      rail-pair(align(center, it.body), rail-content(caption(it.caption.body)))
    } else {
      show figure.caption: set text(font: sans, size: 8.8pt, spacing: 100%, fill: c.ink)
      show figure.caption: set par(justify: false)
      it
    }
  ]
  set footnote.entry(indent: 0pt, gap: .4em)
  show footnote.entry: set text(font: sans, size: 8.2pt, spacing: 100%, fill: c.muted)
  show footnote.entry: set par(leading: .5em, justify: false)
  show footnote.entry: it => {
    let loc = it.note.location()
    link(loc, super(numbering(it.note.numbering, ..counter(footnote).at(loc))))
    h(.3em)
    it.note.body
  }
  show footnote: set text(fill: c.accent)
  show quote.where(block: true): it => block(inset: (left: 10pt), stroke: (left: 1pt + c.rule), it)
  show terms: it => it.children.map(child =>
    block(sticky: false)[#strong(child.term)#linebreak()#child.description]).join()

  let chapter-nav(body) = block(above: 7pt, below: 5pt, breakable: false, width: 100%,
    stroke: (top: .4pt + c.rule, bottom: .4pt + c.rule), inset: (y: 4pt))[
    #set text(font: sans, size: 8.8pt, spacing: 100%, fill: c.muted)
    #set par(justify: false)
    #show link: set text(fill: c.muted)
    #show list: it => it.children.map(item => item.body).join([#h(.45em)·#h(.45em)])
    #body
  ]

  let note(label, body) = block(width: 100%, above: 3pt, below: 3pt)[
    #set text(font: sans, size: 8pt, spacing: 100%, fill: c.muted)
    #set par(leading: .56em, spacing: .42em, justify: false)
    #show strong: set text(fill: c.accent)
    #let content = [
      #if label != none { block(sticky: true, below: 2pt, text(weight: "bold", fill: c.accent, label)) }
      #body
    ]
    #if is-annotated { rail-content(content) } else {
      block(width: 100%, inset: (left: 7pt, y: 2pt), stroke: (left: .8pt + c.rule), content)
    }
  ]

  let annotated(label, fit, notes, body) = {
    let step = if label == none { body } else {
      block(above: 5pt, below: 4pt)[#box(tag(label))#h(.55em)#body]
    }
    let annotation = notes.join()
    if is-annotated and fit and notes.len() > 0 {
      block(above: 6pt, below: 6pt, rail-pair(step, annotation))
    } else if is-review and fit and notes.len() > 0 {
      block(width: 100%, above: 5pt, below: 5pt, breakable: false)[
        #grid(
          columns: (1.65fr, 1fr),
          column-gutter: 5.5mm,
          align: (left + top, left + top),
          { set par(justify: false); step },
          annotation,
        )
      ]
    } else {
      step
      annotation
    }
  }

  let panel(kind, label, body) = {
    let ink = if kind == "warning" { warn-ink } else { c.accent }
    let marker = if kind == "warning" { [△#if label != none { [ #label] }] } else { label }
    let content = if marker == none { body } else { [#box(tag(marker, ink: ink))#h(.55em)#body] }
    if kind == "definition" {
      block(width: 100%, above: 7pt, below: 6pt, inset: (y: 5pt),
        stroke: (top: .5pt + c.rule, bottom: .5pt + c.rule), content)
    } else if kind == "example" {
      block(width: 100%, above: 7pt, below: 5pt, inset: (left: 8pt, y: 2pt),
        stroke: (left: 1.5pt + c.accent), content)
    } else if kind == "warning" {
      block(width: 100%, above: 7pt, below: 6pt, inset: (x: 8pt, y: 5pt),
        radius: 0pt, fill: warn-pale, stroke: (left: 2pt + warn-ink), content)
    } else {
      block(width: 100%, above: 5pt, below: 4pt)[
        #set text(font: sans, size: 8.7pt, spacing: 100%, fill: c.muted)
        #set par(leading: .5em, justify: false)
        #content
      ]
    }
  }

  let card(label, body) = block(width: 100%, breakable: true, above: 4pt, below: 4pt,
    stroke: (top: .55pt + c.rule), inset: (top: 4pt))[
    #set par(justify: false)
    #if label != none { block(sticky: true, below: 3pt, tag(label)) }
    #body
  ]
  let cards(items, pair) = block(above: 8pt, below: 8pt)[
    #if pair and items.len() > 1 {
      grid(columns: (1fr, 1fr), column-gutter: 5mm, row-gutter: 7pt, ..items)
    } else { items.join() }
  ]

  let formula(label, body) = block(above: 7pt, below: 7pt, breakable: false, width: 100%)[
    #let centered = align(center, body)
    #if label == none { centered } else {
      available-space(size => context {
        let number = text(font: f.body, size: .92em, weight: "semibold", fill: c.accent, label)
        let edge = measure(box(number)).width + 7pt
        if edge * 2 > size.width / 3 {
          centered
          align(right, number)
        } else {
          grid(columns: (edge, 1fr, edge), align: horizon, [], centered, align(right, number))
        }
      })
    }
  ]
  let keep(short, body) = block(above: 8pt, below: 8pt, breakable: not short, body)
  let table-caption(body) = {
    let cap = block(sticky: true, width: 100%, breakable: false, above: 12pt, below: 0pt)[
      #rule()
      #v(6pt)
      #caption(body)
    ]
    if is-annotated and not outer { wide-measure(breakable: false, cap) } else { cap }
  }
  let url = url-display

  let data-table(widths, aligns, head, body, foot, head-rows, rows, bind, title) = {
    let cols = widths.len()
    let dense = cols >= 7
    let row-inset = if not dense { 5pt }
      else if is-annotated { 2.7pt } else if is-review { 2.85pt } else { 3.6pt }
    let (header-cell, footer-cell) = table-edges(head, foot)
    let tbl = block(above: 14pt, below: 11pt, inset: (top: 4pt), breakable: true)[
      #if title != none {
        block(width: 100%, sticky: true, below: 6pt, caption(title))
      }
      #set text(font: sans, size: if dense { l.table * .92 } else { l.table }, spacing: 100%)
      #set par(leading: .42em, spacing: .34em, justify: false)
      #table(
        columns: widths + if bind { (0pt,) } else { () },
        align: (x, _) => aligns.at(x, default: left) + horizon,
        inset: (x: if dense { 3pt } else { 5pt }, y: row-inset),
        stroke: (x, y) => (
          top: if x < cols and y == 0 { .95pt + c.ink } else { none },
          bottom: if x >= cols { none }
            else if y == rows - 1 or y == head-rows - 1 { .65pt + c.ink }
            else { .3pt + c.rule.lighten(22%) },
        ),
        fill: (x, y) => if x < cols and y < head-rows { c.pale.lighten(36%) }
          else if x < cols and rows > 18 and calc.odd(y) { c.pale.lighten(64%) },
        ..header-cell, ..body, ..footer-cell,
      )
    ]
    if is-annotated and dense { wide-measure(breakable: true, tbl) } else { tbl }
  }

  let wide(body) = wide-measure(breakable: false, body)
  // Hybrid single/two-column grid for Review layout:
  // Multi-unit narrow-friendly runs (adjacent steps, short paragraphs, stacked notes,
  // answer+summary pairs) render in balanced side-by-side columns via grid(), avoiding
  // Typst's unbalanced auto-height columns() pitfall while wide elements stay full-width.
  let flow-group(items) = {
    if is-review and items.len() >= 2 {
      block(width: 100%, above: 5pt, below: 6pt)[
        #set text(size: l.body * .96)
        #set par(justify: false, leading: .56em, spacing: .40em)
        #two-up(5.5mm, 6pt, items)
      ]
    } else {
      items.join()
    }
  }

  if title != none or subtitle != none or authors.len() > 0 or date != none or eyebrow != none {
    let titleblock = wide-measure(breakable: false, block(width: 100%, above: 0pt, below: 14pt,
      breakable: false, sticky: true, stroke: (bottom: .8pt + c.accent), inset: (bottom: 8pt))[
      #set par(justify: false)
      #set text(spacing: 100%)
      #if eyebrow != none { tag(eyebrow); v(5pt) }
      #if title != none {
        available-space(size => context {
          let name = text(font: f.heading, size: l.title, weight: c.display, fill: c.ink, title)
          let natural = measure(box(name)).width
          let width = if size.width < natural and natural < size.width * 1.23 { 79% } else { 100% }
          set par(leading: .35em, linebreaks: "optimized")
          block(width: width, name)
        })
      }
      #if subtitle != none { v(5pt); text(font: sans, size: 11pt, fill: c.muted, subtitle) }
      #if authors.len() > 0 or date != none {
        v(5pt)
        text(font: sans, size: 8.8pt, fill: c.muted, (authors + if date != none { (date,) } else { () }).join([ · ]))
      }
    ])
    [#titleblock#if title-id != none and title-id != "" { label(title-id) }]
  }
  if abstract != none { block(above: 4pt, below: 13pt, inset: (left: 9pt), stroke: (left: .7pt + c.rule), abstract) }
  doc((chapter-nav: chapter-nav, note: note, annotated: annotated, panel: panel, card: card, cards: cards,
    formula: formula, keep: keep, url: url, data-table: data-table, table-caption: table-caption,
    wide: wide, flow-group: flow-group))
}
