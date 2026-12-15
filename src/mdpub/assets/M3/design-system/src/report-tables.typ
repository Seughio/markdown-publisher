#import "common.typ": sans-face, mono-faces, table-edges
#import "publication.typ" as pub

// Typography and row geometry follow the reading task. Evidence describes provenance separately.
#let available-space = layout

#let profiles = (
  reading:       (size: 9pt,   x: 1.55mm, y: 1.65mm, head: 1.64mm, leading: .46em, row-rules: false),
  specification: (size: 8.8pt, x: 1.65mm, y: 1.70mm, head: 1.85mm, leading: .45em, row-rules: true),
  register:      (size: 8.6pt, x: 1.62mm, y: 2.12mm, head: 1.82mm, leading: .52em, row-rules: true),
  checklist:     (size: 8.6pt, x: 1.45mm, y: 1.48mm, head: 1.68mm, leading: .45em, row-rules: true),
)

#let cell-content(kind, role, body) = {
  let s = pub.scheme(kind)
  if role == "heading" { text(weight: "bold", fill: s.ink, body) }
  else if role == "numeric" { text(weight: "semibold", number-width: "tabular", fill: s.ink, body) }
  else if role == "identifier" {
    text(font: mono-faces, size: .96em, weight: "medium", fill: s.accent-dark, body)
  } else if role == "key" { text(weight: "medium", fill: s.ink, body) }
  else { body }
}

#let render(kind, widths, aligns, head, body, foot, head-rows, rows, bind, title,
  number: "", stripe: false, status: none, continued: false, profile: "reading",
) = {
  let engineering = kind == "A"
  let style = pub.scheme(kind)
  let spec = profiles.at(profile, default: none)
  if spec == none { panic("未知表格阅读样式 " + profile) }
  let ruled = spec.row-rules or stripe
  let cols = widths.len()
  let fixed = widths.filter(width => type(width) == length).fold(0pt, (total, width) => total + width)
  let flexible = widths.filter(width => type(width) == fraction).len()
  // The containing column may be much narrower than the page.
  place(available-space(size => {
    let minimum = (2 * spec.x + spec.size) * flexible
    if fixed + minimum > size.width or widths.any(width => type(width) == length and width <= 2 * spec.x) {
      panic("表格列宽超过可用版心，或固定列窄于单元格边距。请调整 columns 或使用通栏。")
    }
  }))
  let code = "表 " + number
  let start = label("dds-table-start-" + number)
  let end = label("dds-table-end-" + number)
  let head = if continued {
    (table.cell(x: 0, y: 0, colspan: cols + if bind { 1 } else { 0 }, inset: 0pt,
      stroke: none, fill: none, context {
        let entries = query(start)
        if entries.len() > 0 and here().page() > entries.first().location().page() {
          block(width: 100%, inset: (bottom: 1.2mm))[
            #text(font: sans-face, size: 8pt, weight: "bold", fill: style.accent-dark)[#code（续）]
            #if title != none [#h(2mm)#text(font: sans-face, size: 8pt, fill: style.muted, title)]
          ]
        }
      }),) + head
  } else { head }
  let (header, footer) = table-edges(head, foot)
  let continuation-footer = if continued and foot.len() == 0 {
    (table.footer(repeat: true,
      table.cell(colspan: cols + if bind { 1 } else { 0 }, fill: none, inset: 0pt,
        stroke: (top: .65pt + style.ink, bottom: none), align: right + top, context {
          let entries = query(end)
          if entries.len() > 0 and here().page() < entries.first().location().page() {
            block(width: 100%, inset: (top: .85mm, right: .4mm),
              align(right, pub.small([#code 接下页 →], fill: style.accent-dark, size: 7.4pt)))
          }
        })),)
  } else { footer }
  block(width: 100%, above: 3.6mm, below: 3.4mm, breakable: true)[
    #if continued [#place(hide[#metadata((code: code, title: if title == none { [] } else { title }, end-id: "dds-table-end-" + number)) <tr-table-start>#metadata(none)#start])]
    #pub.table-banner(kind, none, code, if title == none { [] } else { title }, status: status, above: 0mm)
    #set text(font: sans-face, size: spec.size, spacing: 100%,
      top-edge: .79em, bottom-edge: -.20em, fill: style.body-ink)
    #set par(justify: false, leading: spec.leading, spacing: .25em, linebreaks: "optimized")
    #let offset = if continued { 1 } else { 0 }
    #table(columns: widths + if bind { (0pt,) } else { () },
      align: (x, _) => aligns.at(x, default: left) + top,
      inset: (_, y) => (x: spec.x, y: if y < head-rows { spec.head } else { spec.y }),
      fill: (x, y) => if x < cols {
        if y >= offset and y < head-rows and engineering { style.tint }
        else if y >= head-rows and y < rows and stripe and engineering and calc.odd(y - head-rows) { style.tint.lighten(61%) }
      },
      stroke: (x, y) => if x < cols { (
        top: if y == offset { .78pt + style.ink },
        bottom: if y == rows - 1 { .72pt + style.ink }
          else if y == head-rows - 1 { .48pt + style.ink }
          else if y >= head-rows and y < rows - 1 and ruled { .32pt + style.rule.lighten(10%) },
      ) },
      ..header, ..body, ..continuation-footer)
    #if continued [#place(hide[#metadata(none)#end])]
  ]
}
