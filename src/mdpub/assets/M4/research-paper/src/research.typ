#import "common.typ": sans-face, serif-faces, fit-width, table-edges, a4-width, url-display

#let math-face = "Libertinus Math"
#let code-fonts = ("JetBrains Mono", "Sarasa Mono SC", "Noto Sans SC")
#let sans = (sans-face,)

#let schemes = (
  journal: (
    paper: rgb("#FFFFFF"),
    ink: rgb("#202830"),
    accent: rgb("#34566B"),
    muted: rgb("#67747D"),
    rule: rgb("#CDD5DA"),
    tint: rgb("#F3F5F6"),
  ),
  review: (
    paper: rgb("#FFFFFF"),
    ink: rgb("#292725"),
    accent: rgb("#874B3C"),
    muted: rgb("#706862"),
    rule: rgb("#D2C6BF"),
    tint: rgb("#F2ECE7"),
  ),
)

#let specs = (
  journal: (
    margin-x: 18mm,
    margin-top: 20mm,
    margin-bottom: 20mm,
    full-width: 174mm,
    col-width: 84mm,
    col-gutter: 6mm,
    rail-width: 0mm,
    rail-gap: 0mm,
    main-width: 174mm,
    title-size: 22pt,
    subtitle-size: 11pt,
    body-size: 10pt,
    body-leading: 4pt,
    body-spacing: 5.5pt,
    h1-size: 13pt,
    h1-above: 12pt,
    h1-below: 5.5pt,
    h2-size: 11pt,
    h2-above: 8pt,
    h2-below: 4pt,
    h3-size: 10pt,
    h3-above: 6pt,
    h3-below: 3pt,
    abstract-size: 9.5pt,
    abstract-leading: 4pt,
    caption-size: 8.5pt,
    table-size: 9pt,
    ref-size: 9pt,
    ref-leading: 3.0pt,
    sidenote-size: 8.5pt,
    code-size: 9pt,
    running-size: 8pt,
  ),
  review: (
    margin-x: 20mm,
    margin-top: 22mm,
    margin-bottom: 22mm,
    full-width: 170mm,
    col-width: 170mm,
    col-gutter: 0mm,
    rail-width: 32mm,
    rail-gap: 6mm,
    main-width: 132mm,
    title-size: 26pt,
    subtitle-size: 11pt,
    body-size: 11pt,
    body-leading: 5pt,
    body-spacing: 6.5pt,
    h1-size: 16pt,
    h1-above: 14pt,
    h1-below: 7pt,
    h2-size: 12pt,
    h2-above: 11pt,
    h2-below: 5pt,
    h3-size: 11pt,
    h3-above: 8pt,
    h3-below: 4pt,
    abstract-size: 10pt,
    abstract-leading: 4.5pt,
    caption-size: 9pt,
    table-size: 9.5pt,
    ref-size: 9.5pt,
    ref-leading: 2.9pt,
    sidenote-size: 9pt,
    code-size: 9pt,
    running-size: 8pt,
  ),
)

#let available-space = layout

#let plain-text(body) = {
  if body == none { "" }
  else if type(body) == str { body }
  else if body.has("text") { body.text }
  else if body.has("children") { body.children.map(plain-text).join() }
  else if body.has("body") { plain-text(body.body) }
  else if body == [ ] { " " }
  else { "" }
}

#let abbreviate(value, limit) = {
  let chars = value.clusters()
  if chars.len() <= limit { value } else { chars.slice(0, limit).join() + "…" }
}

#let format-doi(value) = {
  if value == none { none }
  else if value.starts-with("http://") or value.starts-with("https://") {
    link(value, value)
  } else {
    link("https://doi.org/" + value, "DOI: " + value)
  }
}

#let publish(
  layout: "journal",
  title: none,
  title-text: "",
  title-id: none,
  subtitle: none,
  short-title: none,
  article-type: none,
  authors: (),
  author-names: (),
  affiliations: (),
  correspondence: none,
  date: none,
  received: none,
  revised: none,
  accepted: none,
  published: none,
  doi: none,
  journal: none,
  volume: none,
  issue: none,
  pages: none,
  citation: none,
  abstract: none,
  abstract-en: none,
  keywords: (),
  keywords-en: (),
  scope: none,
  key-points: none,
  funding: none,
  data-availability: none,
  conflict: none,
  contributions: none,
  acknowledgments: none,
  bib-files: (),
  csl: none,
  cite-style: none,
  references-title: "参考文献",
  has-citations: false,
  bib-full: false,
  has-sidenotes: false,
  language: "zh-CN",
  render,
) = {
  let is-journal = layout == "journal"
  let is-review = layout == "review"
  let c = schemes.at(layout)
  let l = specs.at(layout)
  let lang-parts = language.split("-")
  let lang = lower(lang-parts.first())
  let region = lang-parts.slice(1).find(part => part.len() == 2)
  let running-title = if short-title != none { abbreviate(short-title, 30) }
    else if title-text != "" { abbreviate(title-text, 30) }
    else { "" }

  let heading-fonts = if is-journal { sans } else { serif-faces }
  let in-appendix = state("rp-in-appendix", false)
  let page-bottom-limit = 297mm - l.margin-bottom - 6pt

  let wide-measure(breakable: true, body) = block(width: 100%, breakable: breakable, body)

  let journal-pub-line = {
    let parts = ()
    if journal != none { parts.push(journal) }
    if volume != none {
      let vol = volume + if issue != none { "(" + issue + ")" } else { "" }
      parts.push(vol)
    }
    if pages != none { parts.push(pages) }
    if parts.len() > 0 { parts.join(", ") } else { none }
  }

  set document(title: title-text, author: author-names, keywords: keywords)
  set page(
    paper: "a4",
    fill: c.paper,
    margin: (x: l.margin-x, top: l.margin-top, bottom: l.margin-bottom),
    header-ascent: 34%,
    footer-descent: 30%,
    header: context {
      let folio = counter(page).get().first()
      if folio > 1 or title == none {
        let left-item = if article-type != none {
          text(font: sans, size: l.running-size, weight: "bold", fill: c.accent, article-type)
        } else if journal-pub-line != none {
          text(font: sans, size: l.running-size, fill: c.muted, journal-pub-line)
        } else {
          text(font: sans, size: l.running-size, fill: c.muted, running-title)
        }
        let right-item = if article-type != none or journal-pub-line != none {
          text(font: sans, size: l.running-size, fill: c.muted, running-title)
        } else {
          let h1s = query(heading.where(level: 1)).filter(h => {
            let pos = h.location().position()
            pos.page < folio or (pos.page == folio and pos.y < l.margin-top + 36pt)
          })
          if h1s.len() > 0 {
            text(font: sans, size: l.running-size, fill: c.muted, abbreviate(plain-text(h1s.last().body), 24))
          } else { [] }
        }
        block(width: 100%, inset: (bottom: 3.5pt), stroke: (bottom: .4pt + c.rule))[
          #grid(
            columns: (1fr, auto),
            column-gutter: 8pt,
            align: (left + bottom, right + bottom),
            left-item,
            right-item,
          )
        ]
      }
    },
    footer: context {
      let folio = counter(page).get().first()
      let left-foot = if folio == 1 and citation != none {
        text(font: sans, size: 7.6pt, fill: c.muted, citation)
      } else if doi != none {
        text(font: sans, size: l.running-size, fill: c.muted, format-doi(doi))
      } else if journal-pub-line != none {
        text(font: sans, size: l.running-size, fill: c.muted, journal-pub-line)
      } else { [] }
      block(width: 100%, inset: (top: 3.5pt), stroke: (top: .4pt + c.rule))[
        #grid(
          columns: (1fr, auto),
          column-gutter: 8pt,
          align: (left + top, right + top),
          left-foot,
          text(font: sans, size: l.running-size, weight: "medium", fill: c.ink, counter(page).display("1 / 1", both: true)),
        )
      ]
    },
  )

  set text(
    font: serif-faces,
    size: l.body-size,
    fill: c.ink,
    lang: lang,
    region: region,
    cjk-latin-spacing: auto,
    ligatures: true,
    kerning: true,
    top-edge: .8em,
    bottom-edge: -.2em,
  )
  set par(
    justify: true,
    leading: l.body-leading,
    spacing: l.body-spacing,
    first-line-indent: if lang == "zh" { (amount: 2em, all: true) } else { 0pt },
    linebreaks: "optimized",
    justification-limits: (
      spacing: if is-journal { (min: 85%, max: 105%) } else { (min: 88%, max: 108%) },
      tracking: if is-journal { (min: -.01em, max: .01em) } else { (min: -.008em, max: .015em) },
    ),
  )
  set smartquote(enabled: true)
  show link: it => {
    set text(fill: c.accent)
    if type(it.dest) == str and (it.dest.starts-with("http://") or it.dest.starts-with("https://")) and it.body.has("text") {
      let txt = plain-text(it.body)
      let is-url-or-doi-text = (txt == it.dest or (it.dest.ends-with(txt) and txt.len() > 14))
      if is-url-or-doi-text and txt.len() > 22 and not txt.contains("\u{200b}") {
        let m = txt.match(regex("^(https?://[^/]+/)(.*)$"))
        let shown = if m != none {
          let head = m.captures.at(0)
          let rest = m.captures.at(1)
          let chars = rest.clusters()
          let tail-start = calc.max(0, chars.len() - 12)
          let mid-chars = chars.slice(0, tail-start)
          let tail-str = chars.slice(tail-start).join()
          let parts = ()
          for (i, ch) in mid-chars.enumerate() {
            parts.push(ch)
            if (ch == "/" or ch == ".") and (chars.len() - 1 - i) >= 12 {
              parts.push("\u{200b}")
            }
          }
          [#box(baseline: 0.2em, head)#"\u{200b}"#parts.join()#box(baseline: 0.2em, tail-str)]
        } else {
          let chars = txt.clusters()
          let tail-start = calc.max(0, chars.len() - 12)
          let mid-chars = chars.slice(0, tail-start)
          let tail-str = chars.slice(tail-start).join()
          [#mid-chars.join()#box(baseline: 0.2em, tail-str)]
        }
        link(it.dest, shown)
      } else { it }
    } else {
      it
    }
  }
  show math.equation: set text(font: math-face, spacing: 100%)
  show math.equation.where(block: true): it => block(breakable: false, inset: (y: 3pt), fit-width(it))

  set raw(tab-size: 4)
  show raw: set text(
    font: code-fonts,
    size: 1em,
    ligatures: false,
    discretionary-ligatures: false,
    historical-ligatures: false,
    features: (calt: 0, liga: 0, dlig: 0),
  )
  show raw.where(block: false): it => text(
    font: code-fonts,
    size: .92em,
    fill: c.accent,
    ligatures: false,
    features: (calt: 0, liga: 0, dlig: 0),
    it,
  )

  show quote.where(block: true): it => block(
    width: 100%,
    above: 6pt,
    below: 7pt,
    inset: (left: 9pt, y: 4pt),
    stroke: (left: 1.5pt + c.rule),
    breakable: true,
  )[
    #set text(size: l.body-size * .95, fill: c.muted)
    #set par(leading: l.body-leading * .95, first-line-indent: 0pt, justify: true)
    #it.body
  ]

  set list(indent: 1.2em, body-indent: .45em, spacing: 4pt)
  set enum(indent: 1.2em, body-indent: .45em, spacing: 4pt)
  show list.item: set par(first-line-indent: 0pt)
  show enum.item: set par(first-line-indent: 0pt)

  set footnote.entry(
    separator: line(length: 28%, stroke: .4pt + c.rule),
    clearance: 6pt,
    gap: 3.5pt,
    indent: 0pt,
  )
  show footnote: set text(fill: c.accent)
  show footnote.entry: it => {
    let loc = it.note.location()
    let num = numbering(it.note.numbering, ..counter(footnote).at(loc))
    set text(font: sans, size: 8pt, fill: c.muted)
    par(justify: false, first-line-indent: 0pt, leading: 3.5pt, spacing: 2pt)[
      #link(loc, super(text(fill: c.accent, num)))#h(.25em)#it.note.body
    ]
  }

  // Headings: academic numbering (1, 1.1, 1.1.1; 附录 A / A.1 in appendix).
  // Skip auto-numbering if heading text already starts with an explicit number or appendix prefix.
  set heading(numbering: (..nums) => {
    let arr = nums.pos()
    context {
      if in-appendix.get() {
        let letter = numbering("A", arr.first())
        if arr.len() == 1 { "附录 " + letter } else { letter + "." + arr.slice(1).map(str).join(".") }
      } else {
        arr.map(str).join(".")
      }
    }
  })

  show heading: it => {
    let level = it.level
    let is-h1 = level == 1
    let is-h2 = level == 2
    let f-size = if is-h1 { l.h1-size } else if is-h2 { l.h2-size } else { l.h3-size }
    let above = if is-h1 { l.h1-above } else if is-h2 { l.h2-above } else { l.h3-above }
    let below = if is-h1 { l.h1-below } else if is-h2 { l.h2-below } else { l.h3-below }
    let weight = if is-journal {
      if is-h1 or is-h2 { "bold" } else { "medium" }
    } else {
      if is-h1 or is-h2 { "bold" } else { "semibold" }
    }
    let fill-color = if not is-h1 and not is-h2 { c.accent } else { c.ink }
    let raw-txt = plain-text(it.body)
    let has-explicit-num = raw-txt.match(regex("^([0-9]+(\\.[0-9]+)*[\\.、]?|第.{1,6}[章节篇]|附录\\s*[A-Z0-9]|Appendix\\s+[A-Z0-9])([ 　]+|$)")) != none

    v(above, weak: true)
    block(
      width: 100%,
      above: 0pt,
      below: below,
      breakable: false,
      sticky: true,
      inset: if is-h1 { (bottom: if is-journal { 2.5pt } else { 3.5pt }) } else { 0pt },
      stroke: if is-h1 { (bottom: .45pt + c.rule) } else { none },
    )[
      #set par(justify: false, first-line-indent: 0pt, leading: .32em)
      #set text(font: heading-fonts, size: f-size, weight: weight, fill: fill-color, spacing: 100%)
      #context {
        let num-str = if it.numbering != none and not has-explicit-num {
          counter(heading).display(it.numbering)
        } else { none }
        if num-str != none [
          #text(fill: c.accent, weight: "bold", num-str)#h(.5em)#it.body
        ] else [
          #it.body
        ]
      }
    ]
  }

  // Components
  let column-flow(balanced: false, body) = {
    if is-journal {
      if balanced {
        available-space(sz => context {
          let single-h = measure(block(width: l.col-width, body)).height
          let rem = page-bottom-limit - here().position().y
          if single-h > 36pt and single-h <= rem * 1.75 {
            let target-h = calc.min(rem, single-h * 0.53 + 16pt)
            block(width: 100%, height: target-h, columns(2, gutter: l.col-gutter, body))
          } else {
            columns(2, gutter: l.col-gutter, body)
          }
        })
      } else {
        columns(2, gutter: l.col-gutter, body)
      }
    } else {
      body
    }
  }

  let margin-flow(body) = body

  let wide-block(breakable: true, body) = wide-measure(breakable: breakable, body)
  let wide-break(breakable: true, body) = wide-measure(breakable: breakable, body)
  let lead-in(body) = block(width: 100%, above: 4pt, below: 3pt, sticky: true, breakable: false)[#body]

  let sci-figure(number, cap, en-cap, note, wide: false, placement: "top", width: none, body) = {
    let img-w = if width != none { eval(width) } else if is-review and not wide { auto } else { 100% }
    let inner = block(width: 100%, above: 5pt, below: 6pt, breakable: false)[
      #set image(fit: "contain", width: img-w)
      #available-space(size => {
        show image: img => context {
          let nat = measure(box(img))
          let final-scale = if nat.width > size.width {
            let w-scale = size.width / nat.width
            let eff-h = nat.height * w-scale
            let h-scale = if eff-h > 185mm { 185mm / eff-h } else { 1.0 }
            w-scale * h-scale
          } else if is-review and not wide and width == none and nat.width < 110mm and nat.height < 95mm {
            calc.min(1.26, calc.min(115mm / nat.width, size.width / nat.width))
          } else {
            if nat.height > 185mm { 185mm / nat.height } else { 1.0 }
          }
          if calc.abs(final-scale - 1.0) > 0.005 {
            align(center, scale(final-scale * 100%, reflow: true, img))
          } else { img }
        }
        align(center, body)
      })
      #if cap != none or en-cap != none or note != none {
        v(2.5pt)
        block(width: 100%, inset: (x: 1pt))[
          #set text(font: sans, size: l.caption-size, fill: c.ink)
          #set par(justify: false, first-line-indent: 0pt, leading: 3.4pt, spacing: 2pt)
          #if cap != none [
            #align(center)[
              #text(weight: "bold", fill: c.ink)[图 #number]#h(.55em)#cap
            ]
          ]
          #if en-cap != none [
            #v(1.5pt)
            #align(center, text(font: serif-faces, size: l.caption-size, fill: c.muted)[Fig. #number#h(.5em)#en-cap])
          ]
          #if note != none [
            #v(2pt)
            #text(size: l.caption-size - 0.3pt, fill: c.muted, note)
          ]
        ]
      }
    ]
    if is-journal and wide {
      let place-align = if placement == "bottom" { bottom + center } else { top + center }
      place(place-align, scope: "parent", float: true, clearance: 10pt, inner)
    } else {
      inner
    }
  }

  let table-cell(role, body) = {
    if role == "heading" { text(font: sans, weight: "bold", fill: c.ink, body) }
    else if role == "numeric" { text(number-width: "tabular", fill: c.ink, body) }
    else if role == "identifier" { text(font: code-fonts, size: .92em, fill: c.accent, body) }
    else if role == "key" { text(weight: "bold", fill: c.ink, body) }
    else { body }
  }

  let data-table(
    widths, aligns, head, body, foot, head-rows, rows, bind, title,
    number: "", stripe: false, profile: "reading", continued: false, status: none, group-breaks: (),
  ) = {
    let is-matrix = profile == "matrix"
    let cols = widths.len()
    let code = "表 " + number
    let start-lbl = label("rp-table-start-" + number)
    let end-lbl = label("rp-table-end-" + number)
    let head-cells = if continued {
      (table.cell(
        x: 0, y: 0, colspan: cols + if bind { 1 } else { 0 },
        inset: 0pt, stroke: none, fill: none,
        context {
          let entries = query(start-lbl)
          if entries.len() > 0 and here().page() > entries.first().location().page() {
            block(width: 100%, inset: (bottom: 2.5pt))[
              #text(font: sans, size: l.caption-size, weight: "bold", fill: c.accent)[#code（续）]
              #if title != none [#h(.5em)#text(font: sans, size: l.caption-size, fill: c.muted, title)]
            ]
          }
        },
      ),) + head
    } else { head }
    let (header-edge, footer-edge) = table-edges(head-cells, foot)
    let cont-footer = if continued and foot.len() == 0 {
      (table.footer(repeat: true,
        table.cell(
          colspan: cols + if bind { 1 } else { 0 },
          fill: none, inset: 0pt,
          stroke: (top: .8pt + c.ink, bottom: none),
          align: right + top,
          context {
            let entries = query(end-lbl)
            if entries.len() > 0 and here().page() < entries.first().location().page() {
              block(width: 100%, inset: (top: 2pt),
                align(right, text(font: sans, size: 7.8pt, fill: c.accent)[#code 接下页 →]))
            }
          },
        ),
      ),)
    } else { footer-edge }

    let offset = if continued { 1 } else { 0 }
    let cell-x = if cols >= 6 { 3pt } else { 4.5pt }
    let cell-y = if is-matrix { 3.1pt } else if cols >= 6 { 3.8pt } else { 4.2pt }

    block(width: 100%, above: 4pt, below: 3pt, breakable: true)[
      #if continued [#place(hide[#metadata(none)#start-lbl])]
      #if title != none or number != "" [
        #block(width: 100%, sticky: true, above: 0pt, below: 4pt)[
          #set text(font: sans, size: l.caption-size, fill: c.ink)
          #set par(justify: false, first-line-indent: 0pt, leading: 3.5pt)
          #align(center)[
            #if number != "" [#text(weight: "bold", fill: c.ink)[#code]#if title != none [#h(.55em)]]
            #if title != none { title }
          ]
        ]
      ]
      #set text(font: serif-faces, size: if cols >= 7 { l.table-size - 0.5pt } else { l.table-size }, fill: c.ink, number-width: "tabular")
      #set par(justify: false, first-line-indent: 0pt, leading: 3.5pt, spacing: 2pt, linebreaks: "simple")
      #table(
        columns: widths + if bind { (0pt,) } else { () },
        align: (x, y) => aligns.at(x, default: left) + if y < head-rows { bottom } else { top },
        inset: (x, y) => if x < cols { (x: cell-x, y: if y < head-rows { cell-y + 0.4pt } else { cell-y }) } else { 0pt },
        fill: none,
        stroke: (x, y) => if x < cols {
          (
            left: none,
            right: none,
            bottom: if y == rows - 1 { .8pt + c.ink }
              else if y == head-rows - 1 { .5pt + c.ink }
              else if is-matrix and y >= head-rows and y < rows - 1 { .35pt + c.rule },
            top: if y == offset { .8pt + c.ink }
              else if not is-matrix and y > head-rows and (y - head-rows) in group-breaks { .35pt + c.rule },
          )
        },
        ..header-edge,
        ..body,
        ..cont-footer,
      )
      #if continued [#place(hide[#metadata(none)#end-lbl])]
    ]
  }

  let sci-table-wrap(wide: false, continued: false, break-wide: false, placement: "bottom", en-caption: none, note: none, body) = {
    let wrapped = block(width: 100%, above: 1pt, below: 5pt, breakable: true)[
      #body
      #if note != none [
        #block(width: 100%, above: 1pt, below: 2pt, inset: (x: 1pt))[
          #set text(font: sans, size: l.caption-size - 0.3pt, fill: c.muted)
          #set par(justify: false, first-line-indent: 0pt, leading: 3.2pt)
          #note
        ]
      ]
    ]
    if is-journal and wide and not break-wide {
      let place-align = if placement == "top" { top + center } else { bottom + center }
      place(place-align, scope: "parent", float: true, clearance: 10pt, wrapped)
    } else {
      wrapped
    }
  }

  let sci-equation(number, wide: false, body) = {
    let eq = available-space(size => context {
      let lbl = text(font: serif-faces, size: l.body-size, fill: c.ink)[(#number)]
      let edge = measure(box(lbl)).width + 6pt
      let centered = align(center, fit-width(body))
      if edge * 2 > size.width * 0.4 {
        centered
        align(right, lbl)
      } else {
        grid(columns: (edge, 1fr, edge), align: horizon, [], centered, align(right, lbl))
      }
    })
    let rendered = block(width: 100%, above: 5pt, below: 5.5pt, breakable: false, eq)
    if is-review and wide {
      wide-measure(breakable: false, rendered)
    } else {
      rendered
    }
  }

  let render-note-card(item, mode: "rail") = {
    let tag = item.label
    let kind = item.at("kind", default: "note")
    let body = item.body
    let anchor-node = if "id" in item and item.id != "" [#box(width: 0pt, height: 0pt)[#metadata(none)#label(item.id)]] else []
    if mode == "journal" {
      block(
        width: 100%,
        above: 5pt,
        below: 6pt,
        inset: (left: 7pt, y: 4pt),
        stroke: (left: 1.5pt + c.accent),
        fill: c.tint,
        breakable: true,
      )[
        #anchor-node
        #set text(font: sans, size: l.sidenote-size, fill: c.ink)
        #set par(justify: false, first-line-indent: 0pt, leading: 3.5pt, spacing: 3pt)
        #text(weight: "bold", fill: c.accent, tag)
        #v(2pt)
        #text(fill: c.muted, body)
      ]
    } else if mode == "rail" {
      block(width: 100%, inset: (top: 3.5pt, bottom: 3.5pt), stroke: (top: .45pt + c.rule), breakable: false)[
        #anchor-node
        #set text(font: sans, size: l.sidenote-size, fill: c.ink)
        #set par(justify: false, first-line-indent: 0pt, leading: 3.4pt, spacing: 2.2pt)
        #set list(indent: .35em, body-indent: .28em, spacing: 2pt)
        #set enum(indent: .35em, body-indent: .28em, spacing: 2pt)
        #text(size: 7.8pt, weight: "bold", tracking: .04em, fill: c.accent, tag)
        #v(2pt)
        #set text(size: l.sidenote-size - 0.3pt, fill: c.muted)
        #body
      ]
    } else if kind == "term" {
      // Glossary: compact inline heading + description without heavy background or extra rule stack.
      block(
        width: l.full-width,
        above: 3.5pt,
        below: 3.5pt,
        inset: (left: 6pt, y: 1.5pt),
        stroke: (left: 1.2pt + c.accent),
        breakable: true,
      )[
        #anchor-node
        #set par(justify: false, first-line-indent: 0pt, leading: 3.4pt, spacing: 2pt)
        #text(font: sans, size: 8.5pt, weight: "bold", fill: c.accent)[#tag：]#h(.2em)#text(font: serif-faces, size: l.body-size * .90, fill: c.ink, body)
      ]
    } else if kind == "key-papers" {
      // Key Papers: compact structured bibliography list without background card or excess rules.
      block(
        width: l.full-width,
        above: 3pt,
        below: 4pt,
        inset: (x: 1pt, y: 1pt),
        breakable: true,
      )[
        #anchor-node
        #set par(justify: false, first-line-indent: 0pt, leading: 3.0pt, spacing: 1.5pt)
        #text(font: sans, size: 8.5pt, weight: "bold", tracking: .03em, fill: c.accent, tag)
        #v(1.5pt)
        #set text(font: serif-faces, size: l.body-size * .88, fill: c.muted)
        #set list(marker: text(fill: c.accent, weight: "bold")[–], indent: .55em, body-indent: .4em, spacing: 1.5pt)
        #body
      ]
    } else {
      // Lightweight inline engineering/sidenote fallback: no fill, thin accent left rule.
      block(
        width: l.full-width,
        above: 5pt,
        below: 6pt,
        inset: (left: 9pt, y: 3.5pt),
        stroke: (left: 1.2pt + c.accent),
        breakable: true,
      )[
        #anchor-node
        #set par(justify: false, first-line-indent: 0pt, leading: 3.6pt, spacing: 2.5pt)
        #text(font: sans, size: 8.2pt, weight: "bold", tracking: .03em, fill: c.accent, tag)
        #h(.6em)
        #text(font: sans, size: l.sidenote-size - 0.3pt, fill: c.muted, body)
      ]
    }
  }

  let margin-note-card(tag, kind: "note", body) = render-note-card((label: tag, kind: kind, body: body), mode: if is-review { "rail" } else { "journal" })
  let margin-note(tag, body) = margin-note-card(tag, body)

  let sidenote-band(main-body, notes) = if not is-review {
    [#main-body#for item in notes { render-note-card(item, mode: "journal") }]
  } else {
    let rail-stack = for item in notes { render-note-card(item, mode: "rail") }
    context {
      let main-h = measure(block(width: l.main-width, main-body)).height
      let notes-h = measure(block(width: l.rail-width, rail-stack)).height
      if main-h > 0pt and notes-h <= main-h + 18pt {
        block(width: l.full-width, above: 4pt, below: 6pt, breakable: true)[
          #grid(
            columns: (l.main-width, l.rail-width),
            column-gutter: l.rail-gap,
            align: (left + top, left + top),
            main-body,
            rail-stack,
          )
        ]
      } else {
        [#main-body]
        for item in notes { render-note-card(item, mode: "inline") }
      }
    }
  }

  let key-points-box(kp) = {
    if kp == none or kp.items.len() == 0 { return [] }
    let title-str = if kp.title != none { kp.title } else { "研究要点 / KEY POINTS" }
    block(
      width: 100%,
      above: 6pt,
      below: 8pt,
      inset: (x: 10pt, y: 8pt),
      radius: 0pt,
      fill: c.tint,
      stroke: (left: 2pt + c.accent),
      breakable: true,
    )[
      #set par(first-line-indent: 0pt)
      #text(font: sans, size: 8.8pt, weight: "bold", tracking: .04em, fill: c.accent, title-str)
      #v(4pt)
      #set text(font: serif-faces, size: l.abstract-size, fill: c.ink)
      #set par(leading: l.abstract-leading, spacing: 3.5pt, first-line-indent: 0pt, justify: true)
      #for item in kp.items [
        #grid(
          columns: (8pt, 1fr),
          column-gutter: 4pt,
          align: (left + top, left + top),
          text(fill: c.accent, weight: "bold")[▪],
          item,
        )
        #v(2pt)
      ]
    ]
  }

  let topic-box(tag, title-str, wide: false, body) = {
    let is-short = plain-text(body).clusters().len() <= 360
    let rendered = block(
      width: 100%,
      above: 7pt,
      below: 8pt,
      inset: (x: 10pt, y: 8pt),
      radius: 0pt,
      fill: c.tint,
      stroke: (left: 2pt + c.accent),
      breakable: not is-short,
    )[
      #set par(first-line-indent: 0pt)
      #block(sticky: true, above: 0pt, below: 4pt, breakable: false)[
        #text(font: sans, size: 9pt, weight: "bold", fill: c.accent, tag)
        #if title-str != none and title-str != "" [#h(.55em)#text(font: sans, size: 9pt, weight: "bold", fill: c.ink, title-str)]
      ]
      #set text(font: serif-faces, size: l.body-size * .95, fill: c.ink)
      #set par(leading: l.body-leading * .95, spacing: 4pt, first-line-indent: 0pt, justify: true)
      #body
    ]
    if is-review and wide { wide-measure(breakable: not is-short, rendered) } else { rendered }
  }

  let summary-list(title-str, body) = {
    let is-short = plain-text(body).clusters().len() <= 380
    block(width: 100%, above: 5pt, below: 5pt, breakable: not is-short)[
      #block(sticky: true, above: 2pt, below: 4pt, breakable: false)[
        #set par(justify: false, first-line-indent: 0pt)
        #text(font: heading-fonts, size: l.h2-size, weight: "bold", fill: c.ink, title-str)
      ]
      #set par(first-line-indent: 0pt, spacing: 2.8pt)
      #set enum(spacing: 2.8pt)
      #set list(spacing: 2.8pt)
      #body
    ]
  }

  let theorem-box(label-text, title-str, sticky: false, body) = block(
    width: 100%,
    above: 6pt,
    below: 7pt,
    inset: (y: 5pt),
    stroke: (top: .6pt + c.rule, bottom: .6pt + c.rule),
    breakable: true,
    sticky: sticky,
  )[
    #set par(leading: l.body-leading + 0.8pt, spacing: 4pt, first-line-indent: 0pt, justify: true)
    #text(font: sans, size: l.body-size * .95, weight: "bold", fill: c.accent, label-text)
    #if title-str != none [#h(.4em)#text(font: sans, size: l.body-size * .95, weight: "bold", fill: c.ink)[（#title-str）]]
    #h(.5em)#body
  ]

  let proof-box(label-text, body) = block(
    width: 100%,
    above: 4pt,
    below: 7pt,
    inset: (left: 8pt, y: 2pt),
    stroke: (left: 1.2pt + c.rule),
    breakable: true,
  )[
    #set par(leading: l.body-leading, spacing: 4pt, first-line-indent: 0pt, justify: true)
    #text(font: sans, size: l.body-size * .95, weight: "bold", fill: c.muted)[#label-text：]
    #body#h(1fr)#text(fill: c.accent)[□]
  ]

  let declaration-block(title-str, body) = block(
    width: 100%,
    above: 3pt,
    below: 3pt,
    inset: (top: 4pt),
    stroke: (top: .5pt + c.rule),
    breakable: true,
  )[
    #set par(first-line-indent: 0pt)
    #if title-str != none and title-str != "" [
      #block(sticky: true, above: 1pt, below: 3pt, breakable: false)[
        #set par(justify: false, first-line-indent: 0pt)
        #text(font: heading-fonts, size: l.h2-size - 0.5pt, weight: "bold", fill: c.ink, title-str)
      ]
    ]
    #set text(size: l.abstract-size, fill: c.muted)
    #set par(leading: l.abstract-leading, spacing: 2.5pt, first-line-indent: 0pt)
    #body
  ]

  let note-block(body) = block(
    width: 100%,
    above: 5pt,
    below: 6pt,
    inset: (left: 8pt, y: 3pt),
    stroke: (left: 1.5pt + c.rule),
    breakable: true,
  )[
    #set text(font: sans, size: l.abstract-size, fill: c.muted)
    #set par(leading: l.abstract-leading, spacing: 3pt, first-line-indent: 0pt, justify: false)
    #body
  ]

  let code-panel(language, title-str, source, numbers: false, wide: false) = {
    let clean = source.replace("\r\n", "\n")
    let lines-count = clean.split("\n").len()
    let can-break = lines-count > 16
    let code-sz = if is-journal and not wide { 8.5pt } else if wide { 8.6pt } else { 9pt }
    let rendered = block(
      width: 100%,
      above: 6pt,
      below: 7pt,
      breakable: can-break,
      stroke: .45pt + c.rule,
      fill: c.tint,
    )[
      #set par(first-line-indent: 0pt)
      #if title-str != none [
        #block(
          width: 100%,
          inset: (x: 8pt, y: 4.5pt),
          stroke: (bottom: .45pt + c.rule),
          fill: c.tint.darken(3%),
          sticky: true,
          breakable: false,
        )[
          #grid(
            columns: (1fr, auto),
            align: (left + horizon, right + horizon),
            text(font: sans, size: 8.5pt, weight: "bold", fill: c.accent, title-str),
            if language != none { text(font: code-fonts, size: 7.8pt, fill: c.muted, upper(language)) },
          )
        ]
      ]
      #block(width: 100%, inset: (x: 8pt, y: 6pt), breakable: can-break)[
        #show raw.where(block: true): set text(font: code-fonts, size: code-sz)
        #set text(
          font: code-fonts,
          size: code-sz,
          fill: c.ink,
          lang: "en",
          ligatures: false,
          discretionary-ligatures: false,
          historical-ligatures: false,
          features: (calt: 0, liga: 0, dlig: 0),
        )
        #set par(justify: false, first-line-indent: 0pt, leading: 3.4pt, spacing: 0pt)
        #if numbers {
          let digits = calc.max(2, str(lines-count).len())
          let nw = digits * 0.6em + 0.35em
          show raw.line: line => block(
            width: 100%,
            above: 0pt,
            below: 0pt,
            breakable: false,
            grid(
              columns: (nw, 1fr),
              column-gutter: 7pt,
              align: (right + top, left + top),
              text(font: code-fonts, size: 7.8pt, fill: c.muted, str(line.number)),
              line.body,
            ),
          )
          raw(clean, block: true, lang: language, theme: "developer-code.tmTheme", tab-size: 2)
        } else {
          show raw.line: line => block(width: 100%, above: 0pt, below: 0pt, breakable: false, line.body)
          raw(clean, block: true, lang: language, theme: "developer-code.tmTheme", tab-size: 2)
        }
      ]
    ]
    if is-journal and wide and not can-break {
      place(bottom + center, scope: "parent", float: true, clearance: 7pt, rendered)
    } else {
      rendered
    }
  }

  let appendix-enter() = [
    #if is-journal {
      context {
        if here().position().x < l.margin-x + l.col-width {
          colbreak(weak: true)
        } else {
          v(10pt, weak: true)
        }
      }
    }
    #in-appendix.update(true)
    #counter(heading).update(0)
  ]
  let appendix-exit() = [
    #in-appendix.update(false)
  ]

  let decl-rendered = state("rp-decl-rendered", false)
  let render-yaml-decl() = {
    let has-end-decl = (
      acknowledgments != none or contributions != none or conflict != none
      or (is-review and (funding != none or data-availability != none))
    )
    if not has-end-decl { return [] }
    [
      #decl-rendered.update(true)
      #declaration-block("声明与致谢")[
        #if is-review and funding != none [#text(weight: "bold", fill: c.ink)[基金项目：]#funding#parbreak()]
        #if is-review and data-availability != none [#text(weight: "bold", fill: c.ink)[数据可用性：]#data-availability#parbreak()]
        #if acknowledgments != none [#text(weight: "bold", fill: c.ink)[致谢：]#acknowledgments#parbreak()]
        #if contributions != none [#text(weight: "bold", fill: c.ink)[作者贡献：]#contributions#parbreak()]
        #if conflict != none [#text(weight: "bold", fill: c.ink)[利益冲突：]#conflict]
      ]
    ]
  }

  let references-block(title: none) = {
    let decl-block = render-yaml-decl()

    if bib-files.len() == 0 or (not has-citations and not bib-full) {
      return decl-block
    }
    let resolved-csl = if csl != none { csl }
      else if cite-style == "author-date" or (cite-style == none and is-review) { "apa" }
      else { "elsevier-vancouver" }
    let bib-arg = if bib-files.len() == 1 { bib-files.first() } else { bib-files }
    let ref-heading = if title != none { title } else { references-title }
    let bib-content = block(width: 100%, above: 2pt, below: 2pt, breakable: true)[
      #heading(level: 1, numbering: none, ref-heading)
      #show bibliography: it => {
        show "～": "–"
        set text(font: serif-faces, size: l.ref-size, fill: c.ink)
        set par(
          leading: l.ref-leading,
          spacing: 2.0pt,
          hanging-indent: 1.4em,
          first-line-indent: 0pt,
          justify: false,
        )
        set block(above: 0pt, below: 2.0pt)
        set grid(row-gutter: 3.0pt)
        show grid.cell: cell => block(breakable: false, cell)
        show par: p => available-space(sz => context {
          let h = measure(block(width: sz.width, p)).height
          block(breakable: h > 160mm, p)
        })
        it
      }
      #bibliography(bib-arg, title: none, style: resolved-csl, full: bib-full)
    ]
    [#decl-block#bib-content]
  }

  // Authors & Affiliations
  let render-authors = if authors.len() > 0 {
    let items = authors.map(a => {
      let sup-parts = ()
      if a.aff != "" { sup-parts.push(a.aff) }
      if a.corresponding { sup-parts.push("*") }
      [
        #text(font: serif-faces, size: if is-journal { 10pt } else { 10.5pt }, weight: "medium", fill: c.ink, a.name)
        #if sup-parts.len() > 0 { super(text(font: sans, size: 7.5pt, fill: c.accent, sup-parts.join(","))) }
      ]
    })
    items.join([，])
  } else { none }

  let render-affiliations = if affiliations.len() > 0 {
    block(above: 3.5pt, below: 0pt)[
      #set text(font: sans, size: if is-journal { 8.5pt } else { 8.8pt }, fill: c.muted)
      #set par(justify: false, first-line-indent: 0pt, leading: 3pt, spacing: 1.5pt)
      #for aff in affiliations [
        #if affiliations.len() > 1 or authors.any(a => a.aff != "") [
          #super(text(fill: c.accent, aff.id))#h(.25em)
        ]
        #aff.name
        #linebreak()
      ]
    ]
  } else { none }

  let explicit-corr = authors.filter(a => a.corresponding)
  let email-only = authors.filter(a => a.email != none)
  let format-corr-list(list) = list.map(a => {
    let mail = if a.email != none { [（#link("mailto:" + a.email, a.email)）] } else { [] }
    [#a.name#mail]
  }).join([；])
  let corr-is-star = correspondence != none or explicit-corr.len() > 0
  let auto-correspondence = {
    if correspondence != none { correspondence }
    else if explicit-corr.len() > 0 { format-corr-list(explicit-corr) }
    else if email-only.len() > 0 { format-corr-list(email-only) }
    else { none }
  }
  let corr-prefix = if corr-is-star { "* 通信作者：" } else { "联系邮箱：" }

  // Masthead & Opening Block
  if title != none or subtitle != none or authors.len() > 0 or abstract != none or key-points != none {
    if is-journal {
      let has-top-bar = article-type != none or journal-pub-line != none or doi != none or date != none
      block(width: 100%, above: 0pt, below: 10pt, breakable: false)[
        #set par(first-line-indent: 0pt)
        #if title-id != none { box(width: 0pt, height: 0pt)[#metadata(none)#label(title-id)] }
        #if has-top-bar [
          #grid(
            columns: (1fr, auto),
            column-gutter: 8pt,
            align: (left + horizon, right + horizon),
            [
              #if article-type != none {
                box(inset: (x: 4.5pt, y: 1.5pt), stroke: .5pt + c.accent)[
                  #text(font: sans, size: 7.8pt, weight: "bold", fill: c.accent, article-type)
                ]
              }
              #if article-type != none and journal-pub-line != none [#h(6pt)]
              #if journal-pub-line != none {
                text(font: sans, size: 8pt, fill: c.muted, journal-pub-line)
              }
            ],
            [
              #if doi != none { text(font: sans, size: 8pt, fill: c.muted, format-doi(doi)) }
              #if doi != none and date != none [#h(8pt)]
              #if date != none { text(font: sans, size: 8pt, fill: c.muted, date) }
            ],
          )
          #v(4pt)
          #line(length: 100%, stroke: .65pt + c.accent)
          #v(7pt)
        ]
        #if title != none {
          block(above: 0pt, below: 4pt)[
            #set par(justify: false, first-line-indent: 0pt, leading: .32em)
            #text(font: serif-faces, size: l.title-size, weight: "bold", fill: c.ink, title)
          ]
        }
        #if subtitle != none {
          block(above: 0pt, below: 5pt)[
            #set par(justify: false, first-line-indent: 0pt, leading: .35em)
            #text(font: serif-faces, size: l.subtitle-size, fill: c.muted, subtitle)
          ]
        }
        #if render-authors != none {
          block(above: 2pt, below: 2pt)[
            #set par(justify: false, first-line-indent: 0pt, leading: 3.5pt)
            #render-authors
          ]
        }
        #if render-affiliations != none { render-affiliations }
        #if auto-correspondence != none {
          block(above: 2pt, below: 0pt)[
            #set par(justify: false, first-line-indent: 0pt, leading: 3pt)
            #set text(font: sans, size: 8.2pt, fill: c.muted)
            #text(weight: "bold", fill: c.accent, corr-prefix)#auto-correspondence
          ]
        }

        #let has-dates = received != none or revised != none or accepted != none or published != none
        #let has-abstract-block = abstract != none or abstract-en != none or keywords.len() > 0 or keywords-en.len() > 0 or has-dates or funding != none or data-availability != none
        #if has-abstract-block [
          #v(6pt)
          #block(
            width: 100%,
            inset: (y: 6.5pt),
            stroke: (top: .5pt + c.rule, bottom: .8pt + c.accent),
          )[
            #if abstract != none [
              #set text(font: serif-faces, size: l.abstract-size, fill: c.ink)
              #set par(leading: l.abstract-leading, spacing: 3.5pt, first-line-indent: 0pt, justify: true)
              #text(font: sans, size: 8.8pt, weight: "bold", fill: c.accent)[摘要]#h(.6em)#abstract
            ]
            #if abstract-en != none [
              #v(if abstract != none { 4.5pt } else { 0pt })
              #set text(font: serif-faces, size: l.abstract-size, fill: c.ink)
              #set par(leading: l.abstract-leading, spacing: 3.5pt, first-line-indent: 0pt, justify: true)
              #text(font: sans, size: 8.8pt, weight: "bold", fill: c.accent)[Abstract]#h(.6em)#abstract-en
            ]
            #if keywords.len() > 0 [
              #v(4.5pt)
              #set text(font: sans, size: 8.5pt, fill: c.muted)
              #set par(justify: false, first-line-indent: 0pt, leading: 3.2pt)
              #text(weight: "bold", fill: c.accent)[关键词：]#keywords.join([；])
            ]
            #if keywords-en.len() > 0 [
              #v(2.5pt)
              #set text(font: sans, size: 8.5pt, fill: c.muted)
              #set par(justify: false, first-line-indent: 0pt, leading: 3.2pt)
              #text(weight: "bold", fill: c.accent)[Keywords: ]#keywords-en.join([; ])
            ]
            #if has-dates or funding != none or data-availability != none [
              #v(4pt)
              #line(length: 100%, stroke: .35pt + c.rule)
              #v(3.5pt)
              #set text(font: sans, size: 8pt, fill: c.muted)
              #set par(justify: false, first-line-indent: 0pt, leading: 3pt, spacing: 2pt)
              #if has-dates [
                #let date-items = ()
                #if received != none { date-items.push([收稿：#received]) }
                #if revised != none { date-items.push([修回：#revised]) }
                #if accepted != none { date-items.push([录用：#accepted]) }
                #if published != none { date-items.push([发表：#published]) }
                #date-items.join([ · ])#linebreak()
              ]
              #if funding != none [
                #text(weight: "bold", fill: c.ink)[基金项目：]#funding#linebreak()
              ]
              #if data-availability != none [
                #text(weight: "bold", fill: c.ink)[数据可用性：]#data-availability
              ]
            ]
          ]
        ] else [
          #v(5pt)
          #line(length: 100%, stroke: .8pt + c.accent)
        ]
        #if key-points != none [
          #v(6pt)
          #key-points-box(key-points)
        ]
      ]
    } else {
      // Review opening: left rail focuses on keywords & scope; correspondence & dates sit compactly below affiliations;
      // funding & data-availability route to end declarations to avoid inflating the left rail past the abstract.
      let rail-entries = ()
      if keywords.len() > 0 { rail-entries.push((label: "关键词", body: keywords.join([；]))) }
      if keywords-en.len() > 0 { rail-entries.push((label: "KEYWORDS", body: keywords-en.join([; ]))) }
      if scope != none { rail-entries.push((label: "研究范围", body: scope)) }

      let review-dates-line = {
        let items = ()
        if received != none { items.push([收稿：#received]) }
        if revised != none { items.push([修回：#revised]) }
        if accepted != none { items.push([录用：#accepted]) }
        if published != none { items.push([发表：#published]) }
        if items.len() == 0 and date != none { items.push(date) }
        if items.len() > 0 { items.join([ · ]) } else { none }
      }

      let use-asymmetric-rail = rail-entries.len() >= 2 and (abstract != none or key-points != none)
      let has-top-bar = article-type != none or doi != none or journal-pub-line != none

      block(width: 100%, above: 0pt, below: 10pt, breakable: false)[
        #set par(first-line-indent: 0pt)
        #if title-id != none { box(width: 0pt, height: 0pt)[#metadata(none)#label(title-id)] }
        #if has-top-bar [
          #grid(
            columns: (1fr, auto),
            column-gutter: 8pt,
            align: (left + horizon, right + horizon),
            [
              #if article-type != none {
                text(font: sans, size: 8pt, weight: "bold", tracking: .06em, fill: c.accent, article-type)
              }
              #if article-type != none and journal-pub-line != none [#h(8pt)]
              #if journal-pub-line != none {
                text(font: sans, size: 8pt, fill: c.muted, journal-pub-line)
              }
            ],
            [
              #if doi != none { text(font: sans, size: 8pt, fill: c.muted, format-doi(doi)) }
            ],
          )
          #v(4pt)
          #line(length: 100%, stroke: .65pt + c.accent)
          #v(8pt)
        ]
        #if title != none {
          available-space(size => context {
            let name = text(font: serif-faces, size: l.title-size, weight: "bold", fill: c.ink, title)
            let nat = measure(box(name)).width
            let w = if nat > size.width and nat < size.width * 1.45 { calc.max(size.width * 0.60, nat * 0.58) } else { 100% }
            block(width: w, above: 0pt, below: 4pt)[
              #set par(justify: false, first-line-indent: 0pt, leading: .28em, linebreaks: "optimized")
              #name
            ]
          })
        }
        #if subtitle != none {
          block(above: 0pt, below: 5pt)[
            #set par(justify: false, first-line-indent: 0pt, leading: .35em)
            #text(font: serif-faces, size: l.subtitle-size, fill: c.muted, subtitle)
          ]
        }
        #if render-authors != none {
          block(above: 2pt, below: 2pt)[
            #set par(justify: false, first-line-indent: 0pt, leading: 3.5pt)
            #render-authors
          ]
        }
        #if render-affiliations != none { render-affiliations }
        #if auto-correspondence != none [
          #block(above: 2.5pt, below: 0pt)[
            #set par(justify: false, first-line-indent: 0pt, leading: 3pt)
            #set text(font: sans, size: 8.5pt, fill: c.muted)
            #text(weight: "bold", fill: c.accent, corr-prefix)#auto-correspondence
          ]
        ]
        #if review-dates-line != none [
          #block(above: 2pt, below: 0pt)[
            #set par(justify: false, first-line-indent: 0pt, leading: 3pt)
            #text(font: sans, size: 8pt, fill: c.muted, review-dates-line)
          ]
        ]
        #v(6pt)
        #line(length: 100%, stroke: .55pt + c.rule)
        #v(7pt)

        #let review-main-front = [
          #if abstract != none [
            #block(above: 0pt, below: 6pt)[
              #text(font: sans, size: 9pt, weight: "bold", tracking: .05em, fill: c.accent)[摘要  ABSTRACT]
              #v(3pt)
              #set text(font: serif-faces, size: l.abstract-size, fill: c.ink)
              #set par(leading: l.abstract-leading, spacing: 4pt, first-line-indent: 0pt, justify: true)
              #abstract
            ]
          ]
          #if abstract-en != none [
            #block(above: 2pt, below: 6pt)[
              #set text(font: serif-faces, size: l.abstract-size, fill: c.ink)
              #set par(leading: l.abstract-leading, spacing: 4pt, first-line-indent: 0pt, justify: true)
              #text(font: sans, size: 8.5pt, weight: "bold", fill: c.accent)[Abstract: ]#abstract-en
            ]
          ]
          #if key-points != none { key-points-box(key-points) }
        ]

        #if use-asymmetric-rail {
          grid(
            columns: (l.rail-width, l.main-width),
            column-gutter: l.rail-gap,
            align: (left + top, left + top),
            [
              #set text(font: sans, size: 8.2pt, fill: c.muted)
              #set par(justify: false, first-line-indent: 0pt, leading: 3.2pt, spacing: 2pt)
              #for (idx, item) in rail-entries.enumerate() [
                #if idx > 0 [#v(4pt)#line(length: 100%, stroke: .3pt + c.rule)#v(4pt)]
                #text(size: 7.8pt, weight: "bold", tracking: .04em, fill: c.accent, item.label)
                #v(1.5pt)
                #item.body
              ]
            ],
            review-main-front,
          )
        } else {
          review-main-front
          if rail-entries.len() == 1 [
            #set text(font: sans, size: 8.5pt, fill: c.muted)
            #set par(first-line-indent: 0pt)
            #text(weight: "bold", fill: c.accent)[#rail-entries.first().label：]#rail-entries.first().body
          ]
        }
        #v(4pt)
        #line(length: 100%, stroke: .7pt + c.accent)
      ]
    }
  }

  render((
    column-flow: column-flow,
    margin-flow: margin-flow,
    wide-block: wide-block,
    wide-break: wide-break,
    lead-in: lead-in,
    sci-figure: sci-figure,
    data-table: data-table,
    table-cell: table-cell,
    sci-table-wrap: sci-table-wrap,
    sci-equation: sci-equation,
    margin-note: margin-note,
    margin-note-card: margin-note-card,
    sidenote-band: sidenote-band,
    key-points-box: key-points-box,
    topic-box: topic-box,
    summary-list: summary-list,
    theorem-box: theorem-box,
    proof-box: proof-box,
    code-panel: code-panel,
    declaration-block: declaration-block,
    note-block: note-block,
    appendix-enter: appendix-enter,
    appendix-exit: appendix-exit,
    references-block: references-block,
  ))

  context if not decl-rendered.get() {
    render-yaml-decl()
  }
}
