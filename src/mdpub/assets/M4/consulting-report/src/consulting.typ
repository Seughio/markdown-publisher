#import "common.typ": sans-face as sans, mono-faces as mono, fit-width, url-display

#let paper = rgb("#FAFBFA")
#let ink = rgb("#1F2933")
#let body-ink = rgb("#263442")
#let muted = rgb("#5A6577")
#let rule = rgb("#D9E0E8")
#let soft-rule = rgb("#E5EAF0")
#let navy = rgb("#16324F")
#let teal = navy
#let orange = rgb("#B83A2D")
#let pale-teal = rgb("#F4F6F8")
#let pale-blue = rgb("#EDF1F5")
#let display-serif = "Noto Serif SC"

#let label(body, fill: muted, size: 7.5pt, weight: "medium") = text(
  font: sans, size: size, weight: weight, tracking: .06em, fill: fill, body)

#let exhibit-title(number, title, gap: 2.2mm) = grid(
  columns: (auto, 1fr), column-gutter: gap, align: left + bottom,
  label(number, fill: orange, size: 8pt, weight: "bold"),
  text(font: sans, size: 8.8pt, weight: "bold", fill: ink, title),
)

#let short-title(title) = {
  let clusters = title.clusters()
  if clusters.len() > 30 { clusters.slice(0, 30).join() + "…" } else { title }
}

#let report(title: none, title-id: none, short-title: none, report-id: none,
  category: [研究简报], series: [INSIGHT REPORT], subtitle: none, authors: (),
  organization: none, date: none, abstract: none, confidentiality: [研究资料],
  language: "zh-CN", render,
) = {
  let running-title = if short-title != none { short-title } else if title != none { title } else { "" }
  let region = if language.starts-with("zh-") { language.slice(3) } else { none }
  show: doc => {
    set document(title: if title != none { title } else { none }, author: authors)
    set page(
      "a4",
      fill: paper,
      margin: (x: 20mm, top: 22mm, bottom: 19mm),
      header-ascent: 36%,
      footer-descent: 30%,
      header: context {
        if counter(page).get().first() > 1 {
          block(width: 100%, inset: (bottom: 2mm), stroke: (bottom: .3pt + soft-rule))[
            #grid(columns: (auto, 1fr, auto), column-gutter: 4mm,
              align: bottom,
              label("M4.2", fill: navy, weight: "bold"),
              label(running-title, fill: muted, size: 7.2pt),
              label(if report-id == none { "" } else { report-id }, fill: muted, size: 7.2pt),
            )
          ]
        }
      },
      footer: context {
        let current = counter(page).display("1")
        grid(columns: (1fr, auto), align: bottom,
          label(confidentiality, fill: muted, size: 7pt),
          text(font: mono, size: 8pt, fill: ink, current),
        )
      },
    )
    doc
  }

  set text(font: sans, size: 9.4pt, fill: body-ink, lang: if language.starts-with("zh") { "zh" } else { language },
    region: region, cjk-latin-spacing: auto, ligatures: true, kerning: true,
    top-edge: .8em, bottom-edge: -.22em)
  set par(justify: true, leading: .58em, spacing: 1.08em, linebreaks: "optimized",
    justification-limits: (tracking: (min: -.01em, max: .02em)))
  show link: set text(fill: teal)
  show raw: set text(font: mono, size: 8.2pt)
  show raw.where(block: true): it => block(width: 100%, above: 1em, below: 1em,
    inset: 3mm, fill: pale-blue, breakable: true)[#it]
  show quote.where(block: true): it => block(width: 100%, above: .75em, below: .85em,
    inset: (left: 4mm, right: 3mm, top: 2mm, bottom: 2mm), fill: pale-teal,
    stroke: (left: 1.5pt + orange), breakable: true)[
      #set text(size: 9.2pt, fill: body-ink)
      #it.body
    ]
  show image: set image(fit: "contain", height: 40mm)
  set figure(supplement: [图], numbering: "01")
  show figure: set figure.caption(position: top)
  show figure: set block(above: 3.4mm, below: 4.2mm, breakable: false)
  show figure.caption: it => context block(width: 100%, above: 0mm, below: 1mm,
    exhibit-title([#it.supplement #it.counter.display(it.numbering)], it.body, gap: 4.8pt))

  set heading(numbering: none)
  show heading: it => if it.level == 1 {
    counter("consulting-section").step()
    context block(width: 100%, above: 1.55em, below: .72em, sticky: true, breakable: false)[
      #if counter("consulting-section").get().first() > 1 {
        v(1mm)
        line(length: 100%, stroke: .5pt + rule)
        v(2.5mm)
      }
      #grid(columns: (11mm, 1fr), column-gutter: 2mm, align: bottom,
        label(counter("consulting-section").display("01"), fill: orange, size: 11pt, weight: "bold"),
        text(font: display-serif, size: 15pt, weight: "bold", fill: ink, it.body),
      )
    ]
  } else if it.level == 2 {
    block(width: 100%, above: 1.25em, below: .48em, sticky: true, breakable: false)[
      #text(size: 11.2pt, weight: "bold", fill: ink, it.body)
    ]
  } else {
    block(width: 100%, above: .9em, below: .35em, sticky: true, breakable: false)[
      #text(size: 9.6pt, weight: "bold", fill: teal, it.body)
    ]
  }

  let decision(body) = block(width: 100%, above: .8em, below: 1em,
    inset: (left: 5mm, right: 4mm, top: 3mm, bottom: 3mm), fill: pale-teal,
    stroke: (left: 2.2pt + navy), body)
  let finding(body) = block(width: 100%, above: .65em, below: .8em,
    inset: (left: 4mm, right: 3mm, top: 2mm, bottom: 2mm), fill: pale-blue,
    stroke: (left: .8pt + navy), body)

  let kpi-strip(items) = block(width: 100%, above: .45em, below: 1em,
    inset: (left: 3mm, right: 3mm, top: 1.7mm, bottom: 1.7mm), fill: pale-teal)[
    #grid(columns: (1fr, 1fr, 1fr), column-gutter: 4mm, align: top,
      ..items.map(item => block(width: 100%, inset: (left: 2mm, top: 1mm),
        stroke: (left: .35pt + rule))[
        #text(font: display-serif, size: 19pt, weight: "bold",
          fill: if item.value.starts-with("−") or item.value.starts-with("-") { orange } else { navy }, item.value)
        #v(.3em)
        #text(size: 7.8pt, weight: "medium", fill: ink, item.label)
        #if item.note != none { v(.25em); text(size: 7pt, fill: muted, item.note) }
      ])
    )
  ]
  let insight-grid(items) = grid(columns: (1fr, 1fr, 1fr), column-gutter: 4mm,
    row-gutter: 3mm, align: top,
    ..items.map(item => block(width: 100%, inset: (top: 2mm), stroke: (top: 1.5pt + navy))[
      #label(item.value, fill: muted, size: 7pt)
      #v(1mm)
      #text(size: 9pt, weight: "bold", fill: ink, item.label)
      #v(.7mm)
      #text(size: 8pt, fill: body-ink, item.body)
    ]))

  let table-cell(role, body) = if role == "heading" {
    text(weight: "bold", fill: navy, body)
  } else if role == "numeric" {
    text(weight: "semibold", number-width: "tabular", fill: ink, body)
  } else if role == "identifier" {
    text(font: mono, size: .94em, fill: teal, body)
  } else if role == "key" {
    text(weight: "medium", fill: ink, body)
  } else { body }
  let status-badge(value, body) = {
    let style = if value == "P0" or value == "需处置" {
      (fill: rgb("#FBEAE8"), ink: rgb("#B83A2D"))
    } else if value == "P1" or value == "关注" {
      (fill: rgb("#FEF3E2"), ink: rgb("#9A5B13"))
    } else {
      (fill: rgb("#E8F3EE"), ink: rgb("#1E6B52"))
    }
    box(inset: (x: 1.5mm, y: .45mm), radius: 2pt, fill: style.fill,
      text(size: 7.7pt, weight: "bold", fill: style.ink, body))
  }
  let exhibit-note(body) = block(width: 100%, above: 1mm, below: 3mm,
    text(size: 7pt, fill: muted, body))

  let data-table(widths, aligns, head, rows, foot, head-rows, row-count, bind, caption,
    number: "", stripe: false, profile: "reading", continued: false, status: none,
  ) = {
    block(width: 100%, above: 3mm, below: 3.5mm, breakable: true)[
      #if caption != none {
        block(width: 100%, above: 0mm, below: 2mm, sticky: true)[
          #exhibit-title(if number == "" { "表" } else { "表 " + number }, caption)
        ]
      }
      #set text(font: sans, size: if profile == "register" { 8.2pt } else { 8.5pt }, fill: body-ink,
        top-edge: .79em, bottom-edge: -.2em)
      #set par(justify: false, leading: .44em, spacing: .22em, linebreaks: "optimized")
      #table(columns: widths + if bind { (0pt,) } else { () },
        align: (x, _) => aligns.at(x, default: left) + top,
        inset: (_, y) => (x: 2.2mm, y: if y < head-rows { 1.8mm } else { 1.65mm }),
        fill: (x, y) => if x < widths.len() and y < head-rows { pale-blue }
          else if x < widths.len() and stripe and calc.odd(y - head-rows) { pale-teal },
        stroke: (x, y) => if x < widths.len() { (
          top: if y == 0 { 1.5pt + navy },
          bottom: if y == head-rows - 1 { 1pt + navy }
            else if y < row-count - 1 { .3pt + soft-rule },
        ) },
        ..(if head.len() == 0 { () } else { (table.header(..head, repeat: true),) }),
        ..rows,
        ..(if foot.len() == 0 { () } else { (table.footer(..foot, repeat: false),) }),
      )
    ]
  }

  let masthead = {
    block(width: 100%, above: 0mm, below: 5mm, breakable: false)[
      #grid(columns: (1fr, auto), align: bottom,
        label(series, fill: teal, size: 7.8pt, weight: "bold"),
        label(if report-id == none { "" } else { report-id }, fill: muted, size: 7.4pt),
      )
      #v(2.5mm)
      #line(length: 100%, stroke: 3.5pt + navy)
      #v(5mm)
      #align(left, fit-width(text(font: display-serif, size: 24pt, weight: "bold", fill: ink, if title == none { [] } else { title })))
      #if subtitle != none {
        v(2.1mm)
        text(size: 11.3pt, fill: muted, subtitle)
      }
      #v(2.6mm)
      #grid(columns: (auto, 1fr), column-gutter: 2.5mm,
        label(category, fill: orange, size: 7.1pt, weight: "bold"),
        text(size: 7.8pt, fill: muted, [#authors.join([ · ])#if organization != none [  ·  #organization]#if date != none [  ·  #date]]),
      )
      #if abstract != none {
        block(width: 100%, above: 4mm, below: 0mm,
          inset: (left: 4mm, right: 4mm, top: 3mm, bottom: 3mm), fill: pale-teal,
          stroke: (left: 2.2pt + navy), text(size: 9.3pt, fill: ink, abstract))
      }
      #if title-id != none { box(width: 0pt, height: 0pt)[#metadata(none)#label(title-id)] }
    ]
  }

  if title != none { masthead }
  render((decision: decision, finding: finding, kpi-strip: kpi-strip, insight-grid: insight-grid, status-badge: status-badge, exhibit-note: exhibit-note, table-cell: table-cell, data-table: data-table,
    url-display: url-display, fit-width: fit-width))
}
