#import "common.typ": *
#import "publication.typ" as pub
#import "report-tables.typ" as tables
#let available-space = layout

#let publish(layout: "engineering-review", paper: "tinted", title: none, title-id: none,
  title-text: "", short-title: none, report-id: none, revision: none, title-aux: none, subtitle: none,
  authors: (), date: none, abstract: none, lang: "zh-CN", category: [技术报告],
  report-meta: (), evidence-legend: false, edition: none, render,
) = {
  let engineering = layout == "engineering-review"
  let kind = if engineering { "A" } else { "B" }
  let style = pub.scheme(kind)
  let running = if short-title != none { short-title } else {
    let letters = title-text.clusters()
    if letters.len() > 30 { letters.slice(0, 30).join() + "…" } else { title-text }
  }
  show: doc => pub.setup(kind, doc-id: if report-id != none { report-id } else { "" },
    doc-title: running, paper: paper, lang: lang, edition: edition, doc)
  let aux-title(body) = [#linebreak()#pub.small(body, fill: style.muted, size: 7.8pt)]
  show heading: it => if it.level == 1 {
    counter("dds-chapter").step()
    context pub.chapter(kind, counter("dds-chapter").display("01"), "", it.body, none)
  } else {
    block(width: 100%, sticky: true, breakable: false,
      above: if it.level == 2 { 3mm } else { 2.3mm }, below: 1.1mm,
      pub.subhead(style, it.body))
  }
  show image: set image(fit: "contain")
  set raw(tab-size: 4)
  show raw: set text(font: mono-faces)
  show raw.where(block: true): it => block(width: 100%, breakable: true,
    above: 8pt, below: 8pt, inset: 6pt, fill: style.tint)[
    #set text(size: 8.8pt)
    #set par(justify: false, leading: .39em)
    #for line in it.lines {
      if line.text == "" { v(1em) }
      else {
        let parts = line.text.clusters().chunks(18).map(part => part.join())
        [#parts.map(part => raw(part)).join(sym.zws)#linebreak()]
      }
    }
  ]


  let exhibit(number, title, status, note, body) = {
    show image: it => available-space(size => context {
      let natural = measure(box(width: size.width, it)).height
      if natural > 198mm {
        align(center, scale(198mm / natural * 100%, reflow: true, it))
      } else { it }
    })
    pub.exhibit(kind, none, "图 " + number, if title == none { [] } else { title }, body, note, status: status)
  }
  let source(body) = block(width: 100%, above: 1.6mm, below: 2mm, pub.table-note(kind, body))
  let source-ref(tag, url, body) = pub.source-ref(kind, tag, url, body)
  let formula(number, body) = pub.equation(kind, none, "(" + number + ")", body)

  let evidence(kind, category, title, body) = block(width: 100%, breakable: true, above: 6pt, below: 6pt)[
    #block(sticky: true, below: 3pt)[#pub.badge(if engineering { "A" } else { "B" }, kind)
      #if title != none [#h(3mm)#pub.subhead(style, title)]]
    #body
  ]
  let column-flow(body) = if engineering { body } else { columns(2, gutter: 6.5mm, body) }
  let pair(left, right) = if engineering { left; right } else {
    block(width: 100%, breakable: true, above: 1.2mm, below: 2mm, two-up(6.5mm, 0pt, (left, right)))
  }
  let inset-pair(main, aside) = block(width: 100%, above: 2.5mm, below: 3.8mm,
    breakable: true, grid(columns: (2fr, 1fr), column-gutter: 5.5mm, align: top, main, aside))
  let clause(code, title, target, ref, body) = pub.audit-clause(kind, code, title, body,
    ref: if target == none { none } else { (target, ref) })
  let prose(code, title, sticky, summary, body) = if summary and not engineering {
    block(width: 100%, above: 1.2mm, below: 2.6mm)[
      #place(hide(title))
      #text(font: sans-face, size: 9.2pt, body)
    ]
  } else { pub.prose-section(kind, code, title, body, sticky: sticky, above: if summary or sticky { 1.8mm } else { 3mm }) }
  let chapter(number, aux, title, deck) = pub.chapter(kind, number, aux, title, deck)
  let ledger(items) = for group in items.chunks(3) { pub.key-figures(kind, group) }
  let metric(value, caption, target, ref, status) = (value: value, caption: caption, id: target, ref: ref, status: status)
  let analysis(method, figure, reading) = if engineering { method; figure; reading } else { figure; pair(method, reading) }
  let strip(title, body) = pub.note-strip(kind, title, body)
  let figure-lead(body) = block(sticky: true, above: 5pt, below: 3pt, body)
  let figure-group(body) = available-space(size => context {
    let height = measure(block(width: size.width, body)).height
    block(width: 100%, breakable: height > 222mm, body)
  })
  let keep(body) = block(width: 100%, breakable: false, body)
  let note(body) = pub.note-strip(kind, [], body)
  let opener(body) = block(width: 100%, sticky: true, above: 8pt, below: 8pt, inset: 8pt,
    fill: style.tint, body)
  if title != none or subtitle != none or authors.len() > 0 or date != none {
    [#pub.masthead(kind, report-id, revision, category, if title == none { [] } else { title }, subtitle,
      meta: report-meta, evidence: evidence-legend, aux: title-aux, authors: authors.join([ · ]), date: date)
    #if title-id != none { label(title-id) }]
  }
  if abstract != none {
    if engineering { pub.prose-section(kind, "", [摘要], abstract, above: 1.5mm) }
    else { block(above: 1.2mm, below: 2.6mm, text(font: sans-face, size: 9.2pt, abstract)) }
  }
  render((exhibit: exhibit, source: source, source-ref: source-ref, formula: formula,
    data-table: tables.render.with(kind), table-cell: tables.cell-content.with(kind), clause: clause, prose: prose, chapter: chapter, ledger: ledger, metric: metric,
    analysis: analysis, strip: strip, aux-title: aux-title, figure-lead: figure-lead, figure-group: figure-group,
    evidence: evidence, column-flow: column-flow, pair: pair, inset-pair: inset-pair, keep: keep, note: note, opener: opener))
}
