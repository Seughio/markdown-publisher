#import "common.typ": sans-face as sans, serif-faces as serif, mono-faces as mono, math-face, fit-width

#let provenance-spec(status) = if status == "measured" {
  (sym: "●", label: "实测数据", fg: rgb("#1D5682"))
} else if status == "vendor" {
  (sym: "■", label: "厂商声明", fg: rgb("#3B586B"))
} else if status == "schematic" {
  (sym: "○", label: "通用示意", fg: rgb("#5A656B"))
} else {
  (sym: "△", label: "待验证", fg: rgb("#945414"))
}

// ---------------------------------------------------------------------------
// Document Visual Themes (Typography, Paper, Structural Chrome ONLY)
// ---------------------------------------------------------------------------
#let scheme(kind) = if kind == "A" {
  (
    kind: "A",
    name: "工程审查",
    en: "ENGINEERING REVIEW",
    paper: white,
    ink: rgb("#162127"),
    body-ink: rgb("#1F2C33"),
    muted: rgb("#57666F"),
    accent: rgb("#0B5B5E"),
    accent-dark: rgb("#083E40"),
    tint: rgb("#F4F7F8"),
    tint-alt: rgb("#EDF3F4"),
    zone-a: rgb("#F6F7F8"),
    zone-b: rgb("#EDF4F5"),
    rule: rgb("#C5D0D5"),
    rule-light: rgb("#DFE6EA"),
    body: sans,
    head: sans,
    size: 9.2pt,
    leading: .63em,
    par-gap: .46em,
    rail: 35mm,
    rail-gap: 5mm,
  )
} else {
  (
    kind: "B",
    name: "技术刊物",
    en: "TECHNICAL PUBLICATION",
    paper: rgb("#FCFBF8"),
    ink: rgb("#211C19"),
    body-ink: rgb("#2C2623"),
    muted: rgb("#665C55"),
    accent: rgb("#8E341D"),
    accent-dark: rgb("#622010"),
    tint: rgb("#F6F1EA"),
    tint-alt: rgb("#F2EAE0"),
    zone-a: rgb("#F7F4EF"),
    zone-b: rgb("#F1EAE1"),
    rule: rgb("#D4CBC1"),
    rule-light: rgb("#E6DFD6"),
    body: serif,
    head: serif,
    size: 9.4pt,
    leading: .67em,
    par-gap: .46em,
    rail: 0mm,
    rail-gap: 0mm,
  )
}

#let small(body, fill: rgb("#57666F"), size: 8pt) = {
  set par(justify: false, leading: .5em)
  text(font: sans, size: size, spacing: 100%, fill: fill, body)
}

#let identifier(body, paint: rgb("#57666F"), size: 7.6pt, weight: "regular") = text(
  font: mono, size: size, weight: weight, spacing: 100%, fill: paint, body
)

#let rule(paint: rgb("#C5D0D5"), weight: .4pt) = line(length: 100%, stroke: weight + paint)

// Pure typographic evidence provenance label — decoupled from theme accent, zero borders/pills
#let badge(kind, status) = {
  let spec = provenance-spec(status)
  text(font: sans, size: 7.3pt, weight: "medium", spacing: 100%, fill: spec.fg)[#spec.sym#h(0.24em)#spec.label]
}

#let provenance-legend(kind) = {
  let s = scheme(kind)
  set par(justify: false)
  text(font: sans, size: 7.4pt, fill: s.muted)[
    #text(weight: "bold", fill: s.muted)[证据分级]#h(3mm)
    #badge(kind, "measured")#h(3.5mm)#badge(kind, "vendor")#h(3.5mm)#badge(kind, "schematic")#h(3.5mm)#badge(kind, "draft")
  ]
}

// Plain typographic cross-reference (marginal/rail jump with subtle arrow vs natural inline prose ref)
#let jump-chip(kind, id, title, prefix: "→") = {
  let s = scheme(kind)
  link(label(id), text(font: sans, size: 7.7pt, weight: "medium", spacing: 100%, fill: s.accent)[#if prefix != "" [#prefix ]#title])
}

// Clean bibliographic source citation (unified size & theme-aware muted ink, zero underline noise)
#let source-ref(kind, tag, url, body, size: 8pt) = {
  let s = scheme(kind)
  link(url, text(font: sans, size: size, spacing: 100%, fill: s.muted)[
    #text(font: sans, size: size - .2pt, weight: "bold", fill: s.accent)[#tag]#h(1.5mm)#body
  ])
}

#let table-note(kind, body) = {
  let s = scheme(kind)
  set par(justify: false, leading: .52em)
  text(font: sans, size: 8pt, spacing: 100%, fill: s.muted, body)
}

// Page chrome: strict 0–1 hairline budget
// - Theme A (NIST): 1 quiet hairline under running header on Pages 2+, 0 footer rule
// - Theme B (Nature/World Bank): 0 header rule, 1 quiet hairline above footer
#let setup(kind, doc-id: "", doc-title: "", paper: "tinted", lang: "zh-CN", edition: none, doc) = {
  let s = scheme(kind)
  let locale = lang.split("-")
  set document(title: if doc-title != "" { doc-title } else { none })
  set page(
    "a4",
    fill: if paper == "white" { white } else { s.paper },
    margin: (x: 15mm, top: 19mm, bottom: 17mm),
    header-ascent: 38%,
    footer-descent: 32%,
    header: context {
      let folio = here().page()
      if folio > 1 {
        let tbl-starts = query(<tr-table-start>).filter(m => m.location().page() < folio)
        let cont-tbl = none
        for st in tbl-starts {
          let info = st.value
          let ends = query(label(info.end-id))
          if ends.len() > 0 and ends.first().location().page() >= folio {
            cont-tbl = info
          }
        }
        let chaps = query(<tr-chapter>).filter(m => {
          let pos = m.location().position()
          pos.page < folio or (pos.page == folio and pos.y < 52mm)
        })
        let chap = if chaps.len() > 0 { chaps.last().value } else { "" }
        let right-label = if cont-tbl != none {
          [#cont-tbl.code（续）· #cont-tbl.title]
        } else if chap != "" {
          chap
        } else {
          [#doc-title · #s.name]
        }
        block(width: 100%)[
          #grid(
            columns: (auto, 1fr, auto),
            column-gutter: 3mm,
            align: bottom,
            identifier(doc-id, paint: if kind == "A" { s.accent } else { s.muted }, size: 7.5pt, weight: "bold"),
            small([#doc-title], fill: s.muted, size: 7.6pt),
            small(right-label, fill: s.ink, size: 7.6pt),
          )
          #if kind == "A" {
            v(1.6mm)
            rule(paint: s.rule-light, weight: .4pt)
          }
        ]
      }
    },
    footer: context {
      let folio = here().page()
      let total = counter(page).final().first()
      let pad(n) = if n < 10 { "0" + str(n) } else { str(n) }
      block(width: 100%)[
        #if kind == "B" {
          rule(paint: s.rule-light, weight: .4pt)
          v(1.6mm)
        }
        #grid(
          columns: (1fr, auto),
          align: horizon,
          small([#if doc-title != "" [#doc-title · ]#s.name#if edition != none [ · #edition]], fill: s.muted, size: 7.5pt),
          [#text(font: sans, size: 7.7pt, weight: "medium", fill: s.ink, number-width: "tabular")[#pad(folio)#text(fill: s.muted)[ \/ #pad(total)]]],
        )
      ]
    },
  )

  set text(
    font: s.body,
    lang: lower(locale.first()),
    region: locale.slice(1).find(it => it.len() == 2),
    size: s.size,
    fill: s.body-ink,
    top-edge: .82em,
    bottom-edge: -.24em,
    spacing: 88%,
  )
  set smartquote(enabled: true)
  set par(
    leading: s.leading,
    spacing: s.par-gap,
    justify: true,
    linebreaks: "optimized",
    justification-limits: (
      spacing: (min: 86%, max: 108%),
      tracking: (min: -.008em, max: .012em),
    ),
  )
  set enum(spacing: .32em, indent: 0pt, body-indent: .45em)
  set list(spacing: .32em, indent: 0pt, body-indent: .45em)

  // Micro-typography rules:
  // 1. Tight, weight-balanced Latin middot inside physical units like kJ/(kg·K)
  show regex("([A-Za-z0-9])·([A-Za-z0-9])"): it => {
    let parts = it.text.split("·")
    let dot = if kind == "A" { text(font: "Libertinus Serif", weight: "bold", "·") } else { text(font: "Libertinus Serif", "·") }
    parts.at(0) + dot + parts.at(1)
  }
  // 2. Crisp non-breaking ISO thin space before °C (balanced at both body & chart-callout sizes)
  show regex("[\u{00A0} ]°C"): [#sym.wj#h(0.20em)#sym.wj°C]
  // 3. Breathing room after compound Latin/CJK units (e.g., W/台三种 -> W/台 三种)
  show regex("([A-Za-z]+/[\p{Han}])([\p{Han}])"): it => {
    let chars = it.text.clusters()
    [#chars.slice(0, chars.len() - 1).join()#h(0.16em)#chars.last()]
  }
  // 4. Bind percentage + following 2-char CJK compound (e.g., 50% 负载) so neither 50% nor 负载 splits
  show regex("(\d+(?:\.\d+)?%) ([\p{Han}]{2})"): it => {
    let parts = it.text.split(" ")
    let cs = parts.at(1).clusters()
    [#parts.at(0)#sym.wj#h(0.18em)#sym.wj#cs.at(0)#sym.wj#cs.at(1)]
  }

  // Relative inline math size (1.0em) so narrow/caption math never balloons above local font size
  show math.equation: set text(font: math-face, spacing: 100%)
  show math.equation.where(block: true): set text(size: 9.9pt)
  show math.equation.where(block: true): it => fit-width(it)
  show math.equation.where(block: false): set text(size: 1.0em)
  show link: set text(fill: s.accent)

  doc
}

// Page-1 Document Masthead (1 structural anchor rule, zero boxed metadata)
#let masthead(kind, doc-id, revision, category, title, subtitle, meta: (), evidence: false, aux: none, authors: [], date: none) = {
  let s = scheme(kind)
  set par(justify: false)
  let details = (doc-id, revision).filter(it => it != none and it != "").join(" · ")
  let byline = (authors, date).filter(it => it != none and it != []).join([ · ])
  let deck(size) = {
    if aux != none and aux != "" { v(.6mm); small(aux, fill: s.muted, size: size) }
    if subtitle != none { v(1.4mm); small(subtitle, fill: s.muted, size: size) }
    if byline != [] { v(1mm); small(byline, fill: s.muted, size: 8pt) }
  }
  if kind == "A" {
    block(width: 100%, breakable: false)[
      #rule(paint: s.accent, weight: 1.6pt)
      #v(2.0mm)
      #grid(
        columns: (auto, 1fr, auto),
        column-gutter: 3mm,
        align: horizon,
        text(font: mono, size: 7.9pt, weight: "bold", fill: s.accent, details),
        text(font: sans, size: 7.7pt, fill: s.muted)[#category · #s.name],
        text(font: mono, size: 7.2pt, fill: s.muted)[#s.en],
      )
      #v(2.4mm)
      #grid(
        columns: if meta.len() > 0 { (1fr, 62mm) } else { (1fr,) },
        column-gutter: 6mm,
        align: top,
        [
          #text(font: sans, size: 19.5pt, weight: "bold", fill: s.ink, spacing: 100%, title)
          #deck(9.2pt)
        ],
        ..if meta.len() > 0 {
          (block(width: 100%, inset: (top: .5mm))[
            #set par(leading: .42em, spacing: .22em)
            #grid(
              columns: (14mm, 1fr),
              row-gutter: 1.2mm,
              column-gutter: 2mm,
              ..meta.map(((k, v)) => (
                text(font: sans, size: 7.3pt, weight: "bold", fill: s.muted, k),
                text(font: sans, size: 7.4pt, fill: s.ink, v),
              )).flatten()
            )
          ],)
        } else { () }
      )
      #if evidence { v(2.4mm); provenance-legend(kind) }
    ]
  } else {
    block(width: 100%, breakable: false)[
      #grid(
        columns: (1fr, auto),
        align: horizon,
        text(font: sans, size: 7.6pt, weight: "bold", tracking: .07em, fill: s.accent)[#s.en · #category],
        identifier(details, paint: s.muted, size: 7.5pt, weight: "bold"),
      )
      #v(2.4mm)
      #grid(
        columns: if meta.len() > 0 { (1fr, 52mm) } else { (1fr,) },
        column-gutter: 8mm,
        align: bottom,
        [
          #text(font: serif, size: 22pt, weight: "bold", fill: s.ink, spacing: 100%, title)
          #deck(9.4pt)
        ],
        ..if meta.len() > 0 {
          (block(inset: (bottom: .3mm))[
            #set par(leading: .42em, spacing: .22em)
            #grid(
              columns: (14mm, 1fr),
              row-gutter: 1.2mm,
              column-gutter: 2mm,
              ..meta.map(((k, v)) => (
                text(font: sans, size: 7.3pt, weight: "bold", fill: s.muted, k),
                text(font: sans, size: 7.4pt, fill: s.ink, v),
              )).flatten()
            )
          ],)
        } else { () }
      )
      #if evidence { v(2.8mm); provenance-legend(kind) }
      #v(2.2mm)
      #rule(paint: s.rule, weight: .45pt)
    ]
  }
  v(if kind == "A" { 2.6mm } else { 3.6mm })
}

// Stacked Editorial Chapter Opener — eliminates horizontal title+subtitle crowding
// - Theme A: 1 crisp accent top bar -> kicker row -> standalone 13pt title -> deck subtitle
// - Theme B: pure editorial typography (0 rules) -> tracked kicker -> standalone 14pt serif title -> deck subtitle
#let chapter(kind, num, en, title, subtitle) = {
  let s = scheme(kind)
  block(width: 100%, above: if kind == "A" { 6.2mm } else { 7.2mm }, below: 3.4mm, breakable: false, sticky: true)[
    #place(hide[#metadata([#num #title]) <tr-chapter>])
    #set par(justify: false)
    #if kind == "A" {
      rule(paint: s.accent, weight: .85pt)
      v(1.8mm)
      text(font: mono, size: 7.3pt, weight: "bold", fill: s.accent)[#num]
      h(2mm)
      text(font: mono, size: 7.1pt, tracking: .04em, fill: s.muted)[#en]
      v(1.1mm)
      text(font: sans, size: 12.8pt, weight: "bold", fill: s.ink, spacing: 100%, title)
      if subtitle != none { v(.9mm); small(subtitle, fill: s.muted, size: 8.2pt) }
    } else {
      text(font: sans, size: 7.3pt, weight: "bold", tracking: .07em, fill: s.accent)[#num#if en != "" [ · #en]]
      v(1.1mm)
      text(font: serif, size: 13.8pt, weight: "bold", fill: s.ink, spacing: 100%, title)
      if subtitle != none { v(.9mm); small(subtitle, fill: s.muted, size: 8.3pt) }
    }
  ]
}

#let subhead(s, title) = text(font: sans, size: 9.2pt, weight: "bold", fill: s.ink, spacing: 100%, title)

// 1) Continuous Analytical Prose Section — full-width measure in BOTH A and B
// Eliminates Theme A's mechanical 35mm empty rail on continuous narrative prose!
#let prose-section(kind, code, title, body, sticky: false, above: 3mm, below: 1.8mm) = {
  let s = scheme(kind)
  block(width: 100%, breakable: true, sticky: sticky, above: above, below: below)[
    #block(sticky: true, below: 1.2mm)[
      #set par(justify: false)
      #identifier(code, paint: s.accent, size: 7.6pt, weight: "bold")
      #if code != "" { h(2mm) }#subhead(s, title)
    ]
    #body
  ]
}

// 2) Discrete Technical Audit / Review Clause — purposefully uses the 35mm left audit rail in Theme A
// Reserve the audit rail for indexed findings and discrete verification clauses.
#let audit-clause(kind, code, title, body, ref: none, above: 3.2mm, below: 1.6mm) = {
  let s = scheme(kind)
  block(width: 100%, breakable: true, above: above, below: below)[
    #if kind == "A" {
      grid(
        columns: (s.rail, 1fr),
        column-gutter: s.rail-gap,
        align: (left + top, left + top),
        {
          set par(justify: false, leading: .42em)
          identifier(code, paint: s.accent, size: 7.5pt, weight: "bold")
          v(.6mm)
          text(font: sans, size: 8.8pt, weight: "bold", fill: s.ink, spacing: 100%, title)
          if ref != none {
            v(1.1mm)
            jump-chip(kind, ref.at(0), ref.at(1))
          }
        },
        body,
      )
    } else {
      block(sticky: true, below: 1.2mm)[
        #set par(justify: false)
        #grid(
          columns: (1fr, auto),
          align: horizon,
          [#identifier(code, paint: s.accent, size: 7.6pt, weight: "bold")#h(1.8mm)#subhead(s, title)],
          if ref != none { jump-chip(kind, ref.at(0), ref.at(1)) },
        )
      ]
      body
    }
  ]
}

// Print Publication Key-Figures Ledger (ZERO grey KPI cards, ZERO web-dashboard boxes!)
// Set directly on pure page paper framed by quiet hairlines (Economist / World Bank / FT style)
#let key-figures(kind, items) = {
  let s = scheme(kind)
  block(
    width: 100%,
    above: 2.6mm,
    below: 3.2mm,
    breakable: false,
    stroke: (top: .5pt + s.rule, bottom: .5pt + s.rule),
    inset: (y: 2.3mm),
  )[
    #grid(
      columns: (1fr,) * items.len(),
      column-gutter: if kind == "A" { 0mm } else { 7mm },
      ..items.enumerate().map(((i, item)) => {
        let cell-stroke = if kind == "A" and i > 0 { (left: .35pt + s.rule-light) } else { none }
        let cell-inset = if kind == "A" {
          (left: if i > 0 { 4mm } else { 0mm }, right: if i < items.len() - 1 { 4mm } else { 0mm })
        } else { 0mm }
        block(width: 100%, stroke: cell-stroke, inset: cell-inset)[
          #set par(justify: false)
          #grid(
            columns: (1fr, auto),
            align: horizon,
            badge(kind, item.status),
            jump-chip(kind, item.id, item.ref, prefix: ""),
          )
          #v(1.2mm)
          #link(label(item.id), text(
            font: if kind == "A" { sans } else { serif },
            size: if kind == "A" { 13.8pt } else { 14.8pt },
            weight: "bold",
            fill: s.ink,
            number-width: "tabular",
            spacing: 100%,
            item.value,
          ))
          #v(.8mm)
          #text(font: sans, size: 7.6pt, fill: s.muted, spacing: 100%, item.caption)
        ]
      })
    )
  ]
}

// Restrained Scope / Verification Note Strip (borderless whisper tint; compact label lead-in)
#let note-strip(kind, title, body) = {
  let s = scheme(kind)
  block(
    width: 100%,
    above: 2.4mm,
    below: 2.2mm,
    breakable: false,
    fill: s.tint,
    stroke: none,
    radius: 1pt,
    inset: (x: 3.2mm, y: 2.1mm),
  )[
    #set text(size: 8.5pt, fill: s.body-ink)
    #set par(leading: .55em)
    #text(font: sans, size: 8.2pt, weight: "bold", fill: s.accent, title)
    #h(2.5mm)#body
  ]
}

// Pure Open Display Equation (MIT / Nature model: zero rules, zero fill, balanced centering)
#let equation(kind, id, number, math-body) = {
  let s = scheme(kind)
  [#block(width: 100%, above: 4.4mm, below: 3.8mm, inset: (y: 1.0mm), breakable: false)[
    #let num = text(font: serif, size: 9pt, weight: "semibold", fill: s.accent, spacing: 100%, number)
    #grid(
      columns: (13mm, 1fr, 13mm),
      align: horizon,
      [],
      align(center, fit-width(math-body)),
      align(right, num),
    )
  ]#if id != none { label(id) }]
}

// Open-Float Figure Exhibit (zero wrapper rules, cohesive caption below)
#let exhibit(kind, id, code, title, content, note, status: "schematic") = {
  let s = scheme(kind)
  [#block(width: 100%, above: 2.4mm, below: 3.4mm, breakable: false)[
    #block(width: 100%, inset: (y: .5mm))[#content]
    #v(1.4mm)
    #block(width: 100%)[
      #set par(justify: false, leading: .48em)
      #text(font: sans, size: 8.3pt, weight: "bold", fill: s.accent, spacing: 100%, code)
      #h(2.2mm)
      #text(font: sans, size: 8.3pt, weight: "bold", fill: s.ink, spacing: 100%, title)
      #if status != none { h(2.6mm); badge(kind, status) }
      #if note != none and note != [] { v(.8mm); small(note, fill: s.muted, size: 7.8pt) }
    ]
  ]#if id != none { label(id) }]
}

#let table-banner(kind, id, code, title, status: none, above: 3.4mm) = {
  let s = scheme(kind)
  [#block(width: 100%, above: above, below: 1.7mm, breakable: false, sticky: true)[
    #set par(justify: false)
    #text(font: sans, size: 8.7pt, weight: "bold", fill: s.accent, spacing: 100%, code)
    #h(2.2mm)
    #text(font: sans, size: 8.7pt, weight: "bold", fill: s.ink, spacing: 100%, title)
    #if status != none [#h(2.6mm)#badge(kind, status)]
  ]#if id != none { label(id) }]
}

