#import "common.typ": sans-face as sans, url-display

// Developer Docs 正式配色与排印系统
#let paper = rgb("#FDFEFD")
#let ink = rgb("#18364A")
#let body-ink = rgb("#263746")
#let title-ink = rgb("#345D75")
#let muted = rgb("#627482")
#let lineno-ink = rgb("#788A98")

#let code-bg = rgb("#F1F5F8")
#let code-header-bg = rgb("#E5EDF3")
#let border-rule = rgb("#D8E2EC")
#let table-bottom-rule = rgb("#A5B8C5")
#let inline-bg = rgb("#EEF3F7")
#let output-bg = rgb("#F4F6F8")
#let output-accent = rgb("#94A6B4")

#let code-fonts = ("JetBrains Mono", "Sarasa Mono SC", "Noto Sans SC")
#let tree-fonts = ("Sarasa Mono SC", "JetBrains Mono", "Noto Sans SC")

#let code-panel(
  language,
  title,
  source,
  kind: "listing",
  numbers: false,
  show-header: false,
) = {
  let clean-source = source.replace("\r\n", "\n")
  let lines-count = clean-source.split("\n").len()
  let can-break = lines-count > 14
  let is-tree = kind == "tree"
  let is-command = kind == "command"
  let is-output = kind == "output"
  let active-fonts = if is-tree { tree-fonts } else { code-fonts }
  let body-bg = if is-output { output-bg } else { code-bg }
  let body-inset = if is-command { (x: 9pt, y: 5.5pt) } else { (x: 9pt, y: 7pt) }
  let lang-label = if language == none or language == "" { "TEXT" } else { upper(language) }

  let code-body = {
    show raw: set text(
      font: active-fonts,
      size: 9pt,
      weight: "regular",
      fill: body-ink,
      ligatures: false,
      discretionary-ligatures: false,
      historical-ligatures: false,
      features: (calt: 0, liga: 0, dlig: 0),
    )
    set text(
      font: active-fonts,
      size: 9pt,
      weight: "regular",
      fill: body-ink,
      lang: "en",
      ligatures: false,
      discretionary-ligatures: false,
      historical-ligatures: false,
      features: (calt: 0, liga: 0, dlig: 0),
      top-edge: if is-tree { "ascender" } else { .8em },
      bottom-edge: if is-tree { "descender" } else { -.2em },
    )
    set par(
      justify: false,
      leading: if is-tree { -0.6pt } else if numbers { 1.2pt } else { 3pt },
      spacing: 0pt,
    )
    if numbers {
      let digits = calc.max(2, str(lines-count).len())
      let num-width = digits * 0.62em + 0.35em
      show raw.line: line => box(
        width: 100%,
        grid(
          columns: (num-width, 1fr),
          column-gutter: 8pt,
          align: (right + top, left + top),
          text(
            font: code-fonts,
            size: 7pt,
            fill: lineno-ink,
            ligatures: false,
            str(line.number),
          ),
          line.body,
        ),
      )
      raw(clean-source, block: true, lang: language, theme: "developer-code.tmTheme", tab-size: 2)
    } else {
      raw(clean-source, block: true, lang: language, theme: "developer-code.tmTheme", tab-size: 2)
    }
  }

  let body-stroke = if is-output {
    (
      left: 1.5pt + output-accent,
      right: 0.5pt + border-rule,
      bottom: 0.5pt + border-rule,
      top: if show-header { 0.5pt + border-rule } else { 0.5pt + border-rule },
    )
  } else {
    0.5pt + border-rule
  }

  block(width: 100%, above: 6pt, below: 7pt, breakable: can-break)[
    #context {
      let first-page = here().page()
      let header-cells = if show-header {
        (
          table.header(
            repeat: true,
            table.cell(
              fill: code-header-bg,
              inset: (x: 9pt, y: 5.5pt),
              stroke: 0.5pt + border-rule,
              grid(
                columns: (1fr, auto),
                column-gutter: 8pt,
                align: (left + horizon, right + horizon),
                context {
                  let continued = here().page() > first-page
                  text(font: sans, size: 9pt, weight: "semibold", fill: title-ink)[
                    #if title != none { title } else { lang-label }
                    #if continued {
                      h(5pt)
                      text(size: 8pt, weight: "regular", fill: muted)[（续）]
                    }
                  ]
                },
                text(font: code-fonts, size: 8pt, fill: muted, lang-label),
              ),
            ),
          ),
        )
      } else { () }

      table(
        columns: (1fr,),
        inset: 0pt,
        gutter: 0pt,
        stroke: none,
        ..header-cells,
        table.cell(
          fill: body-bg,
          inset: body-inset,
          stroke: body-stroke,
          breakable: can-break,
          code-body,
        ),
      )
    }
  ]
}

#let callout(kind, title: none, body) = {
  let palette = if kind == "warning" {
    (accent: rgb("#B65D4D"), fill: rgb("#FAEFED"), title-color: rgb("#A13E32"), label: "警告")
  } else if kind == "caution" {
    (accent: rgb("#C48542"), fill: rgb("#FBF5EC"), title-color: rgb("#A34A12"), label: "注意")
  } else if kind == "tip" {
    (accent: rgb("#528469"), fill: rgb("#EFF5F1"), title-color: rgb("#356849"), label: "建议")
  } else {
    (accent: rgb("#467A9B"), fill: rgb("#F1F5F8"), title-color: rgb("#345D75"), label: "说明")
  }
  let heading-text = if title != none and title != "" { title } else { palette.label }
  block(
    width: 100%,
    above: 6pt,
    below: 7pt,
    inset: (x: 9pt, y: 7pt),
    radius: 0pt,
    fill: palette.fill,
    stroke: (left: 1.5pt + palette.accent),
    breakable: true,
  )[
    #text(font: sans, size: 9pt, weight: "bold", fill: palette.title-color, heading-text)
    #v(2.5pt)
    #set text(font: sans, size: 10pt, fill: body-ink)
    #set par(justify: false, leading: 5pt, spacing: 5pt)
    #body
  ]
}

#let publish(
  title: none,
  subtitle: none,
  authors: (),
  date: none,
  short-title: none,
  document-kind: "TECHNICAL DOCUMENTATION",
  render,
) = {
  let running-title = if short-title != none { short-title } else if title != none { title } else { "Technical Documentation" }
  show: doc => {
    set document(title: if title == none { none } else { title }, author: ())
    set page(
      "a4",
      fill: paper,
      margin: (x: 18mm, top: 19mm, bottom: 16mm),
      header-ascent: 30%,
      footer-descent: 30%,
      header: context {
        if counter(page).get().first() > 1 {
          block(width: 100%, inset: (bottom: 4pt), stroke: (bottom: 0.4pt + border-rule))[
            #grid(
              columns: (1fr, auto),
              column-gutter: 8pt,
              align: (left + bottom, right + bottom),
              text(font: sans, size: 8pt, fill: muted, running-title),
              text(font: code-fonts, size: 8pt, fill: title-ink, upper(document-kind)),
            )
          ]
        }
      },
      footer: context grid(
        columns: (1fr, auto),
        align: (left + bottom, right + bottom),
        text(
          font: sans,
          size: 8pt,
          fill: muted,
          if authors.len() > 0 { authors.join("  ·  ") } else { "" },
        ),
        text(
          font: code-fonts,
          size: 8pt,
          weight: "medium",
          fill: ink,
          counter(page).display("1 / 1", both: true),
        ),
      ),
    )
    doc
  }

  // 全局正文排印：10pt 字号，15pt 基线间距
  set text(
    font: sans,
    size: 10pt,
    fill: body-ink,
    lang: "zh",
    region: "CN",
    cjk-latin-spacing: auto,
    ligatures: true,
    kerning: true,
    number-width: "tabular",
    top-edge: .8em,
    bottom-edge: -.2em,
  )
  set par(
    justify: true,
    leading: 5pt,
    spacing: 7pt,
    linebreaks: "optimized",
    justification-limits: (tracking: (min: -.01em, max: .02em)),
  )
  show link: set text(fill: title-ink)

  // 全局禁用 raw 的 0.8em 默认缩放与编程连字
  show raw: set text(
    font: code-fonts,
    size: 1em,
    ligatures: false,
    discretionary-ligatures: false,
    historical-ligatures: false,
    features: (calt: 0, liga: 0, dlig: 0),
  )

  // 正文行内代码使用极浅冷灰蓝底色；表格内取消独立背景色并继承列字重
  let in-table = state("developer-in-table", false)
  show raw.where(block: false): it => context {
    if in-table.get() {
      text(
        font: code-fonts,
        size: 8.6pt,
        ligatures: false,
        features: (calt: 0, liga: 0, dlig: 0),
        it,
      )
    } else {
      box(
        inset: (x: 2pt, y: 0pt),
        outset: (y: 1.4pt),
        radius: 0pt,
        fill: inline-bg,
        text(
          font: code-fonts,
          size: 8.8pt,
          fill: title-ink,
          ligatures: false,
          features: (calt: 0, liga: 0, dlig: 0),
          it,
        ),
      )
    }
  }

  // 引用块：克制的左细线说明样式
  show quote.where(block: true): it => block(
    width: 100%,
    above: 6pt,
    below: 7pt,
    inset: (x: 9pt, y: 7pt),
    radius: 0pt,
    fill: code-bg,
    stroke: (left: 1.5pt + rgb("#467A9B")),
    breakable: true,
  )[
    #set text(font: sans, size: 10pt, fill: body-ink)
    #set par(justify: false, leading: 5pt, spacing: 5pt)
    #it.body
  ]

  show image: set image(fit: "contain", width: 100%, height: 95mm)
  show figure: set block(above: 6pt, below: 7pt, breakable: false)
  show figure.caption: set text(size: 8.5pt, fill: muted)
  set footnote.entry(
    separator: line(length: 25%, stroke: 0.4pt + border-rule),
    clearance: 6pt,
    gap: 3pt,
    indent: 0pt,
  )
  show footnote.entry: set text(size: 8pt, fill: muted)

  // 章节标题体系
  set heading(numbering: none)
  show heading: it => if it.level == 1 {
    counter("developer-section").step()
    context {
      let multi = query(heading.where(level: 1)).len() > 1
      block(
        width: 100%,
        above: 16pt,
        below: 7pt,
        inset: (bottom: 4pt),
        stroke: (bottom: 0.5pt + border-rule),
        sticky: true,
        breakable: false,
      )[
        #if multi {
          grid(
            columns: (auto, 1fr),
            column-gutter: 8pt,
            align: (left + bottom, left + bottom),
            text(
              font: code-fonts,
              size: 11pt,
              weight: "semibold",
              fill: title-ink,
              counter("developer-section").display("01"),
            ),
            text(font: sans, size: 16pt, weight: "bold", fill: ink, it.body),
          )
        } else {
          text(font: sans, size: 16pt, weight: "bold", fill: ink, it.body)
        }
      ]
    }
  } else if it.level == 2 {
    block(
      width: 100%,
      above: 11pt,
      below: 5pt,
      sticky: true,
      breakable: false,
    )[
      #grid(
        columns: (2pt, 1fr),
        column-gutter: 6pt,
        align: (left + horizon, left + horizon),
        rect(width: 2pt, height: 11pt, fill: title-ink),
        text(font: sans, size: 11.5pt, weight: "bold", fill: ink, it.body),
      )
    ]
  } else {
    block(
      width: 100%,
      above: 8pt,
      below: 4pt,
      sticky: true,
      breakable: false,
    )[
      #text(font: sans, size: 10pt, weight: "semibold", fill: title-ink, it.body)
    ]
  }

  // 基础表格默认样式（Markdown 表格均由 data-table 渲染）
  set table(
    inset: (x: 5pt, y: 4pt),
    stroke: (x: none, y: 0.4pt + border-rule),
    align: (x, y) => if y == 0 { left + bottom } else { left + top },
  )
  show list: set list(indent: 1.2em, body-indent: .4em, spacing: 4pt)
  show enum: set enum(indent: 1.2em, body-indent: .4em, spacing: 4pt)

  // 语义化数据表格
  let data-table(
    widths,
    aligns,
    head,
    rows,
    foot,
    head-rows,
    row-count,
    bind,
    caption,
    number: "",
    stripe: false,
    profile: "reading",
    continued: false,
    status: none,
  ) = block(width: 100%, above: 6pt, below: 7pt, breakable: true)[
    #in-table.update(true)
    #set text(
      font: sans,
      size: 9pt,
      fill: body-ink,
      top-edge: .8em,
      bottom-edge: -.2em,
    )
    #set par(justify: false, leading: 4pt, spacing: 2pt, linebreaks: "optimized")
    #show table: set block(above: 0pt, below: 0pt)
    #show table.cell: it => {
      if it.y < head-rows {
        set text(size: 9pt, weight: "medium", fill: title-ink)
        it
      } else if it.x == 0 {
        set text(weight: "medium", fill: ink)
        it
      } else {
        it
      }
    }
    #table(
      columns: widths + if bind { (0pt,) } else { () },
      align: (x, _) => aligns.at(x, default: left) + top,
      inset: (x, y) => if x < widths.len() { (x: 5pt, y: 4pt) } else { 0pt },
      fill: (x, y) => if x < widths.len() and y < head-rows { code-header-bg },
      stroke: (x, y) => if x < widths.len() {
        (
          left: none,
          right: none,
          top: if y == 0 { 0.8pt + title-ink },
          bottom: if y == head-rows - 1 { 0.5pt + table-bottom-rule }
            else if y == row-count - 1 { 0.5pt + table-bottom-rule }
            else { 0.4pt + border-rule },
        )
      },
      ..(if head.len() == 0 { () } else { (table.header(..head, repeat: true),) }),
      ..rows,
      ..(if foot.len() == 0 { () } else { (table.footer(..foot, repeat: false),) }),
    )
    #in-table.update(false)
    #if caption != none {
      v(2.5pt)
      text(size: 8pt, fill: muted, caption)
    }
  ]

  let table-cell(role, body) = if role == "heading" {
    text(weight: "semibold", fill: title-ink, body)
  } else if role == "numeric" {
    text(font: code-fonts, weight: "medium", number-width: "tabular", fill: ink, body)
  } else if role == "identifier" {
    text(font: code-fonts, size: 8.6pt, fill: title-ink, body)
  } else if role == "key" {
    text(weight: "medium", fill: ink, body)
  } else { body }

  // 精简 5 层首页题头
  let masthead = block(width: 100%, above: 0pt, below: 10pt)[
    #grid(
      columns: (1fr, auto),
      align: (left + bottom, right + bottom),
      text(font: code-fonts, size: 8.5pt, weight: "semibold", tracking: .06em, fill: title-ink, upper(document-kind)),
      if date != none {
        text(font: code-fonts, size: 8pt, fill: muted, date)
      },
    )
    #v(3pt)
    #line(length: 100%, stroke: 1.2pt + title-ink)
    #v(7pt)
    #if title != none {
      text(font: sans, size: 22pt, weight: "bold", fill: ink, title)
    }
    #if subtitle != none {
      v(3pt)
      text(font: sans, size: 11pt, fill: muted, subtitle)
    }
    #if authors.len() > 0 {
      v(3.5pt)
      text(font: sans, size: 8.5pt, fill: muted, authors.join("  ·  "))
    }
  ]

  if title != none { masthead }
  render((
    code-panel: code-panel,
    callout: callout,
    data-table: data-table,
    table-cell: table-cell,
    url-display: url-display,
  ))
}
