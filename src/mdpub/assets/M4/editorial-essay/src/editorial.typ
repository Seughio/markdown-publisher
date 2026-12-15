#import "common.typ": serif-faces as serif, sans-face as sans, mono-faces as mono, math-face, fit-width, url-display

#let ink = rgb("#292723")
#let muted = rgb("#706A62")
#let accent = rgb("#864234")
#let rule = rgb("#D4CCC1")
#let paper = rgb("#FCFAF6")
#let display-serif = ("Noto Serif SC", "Source Han Serif SC", "Libertinus Serif")
#let note-serif = ("FangSong", "Noto Serif SC", "Source Han Serif SC")

#let essay(title: none, title-id: none, short-title: none, essay-type: "ESSAY", subtitle: none, authors: (), date: none,
  abstract: none, language: "zh-CN", body) = {
  set page(
    paper: "jis-b5",
    margin: (top: 22mm, bottom: 19mm, left: 30mm, right: 30mm),
    fill: paper,
    numbering: "1",
    header-ascent: 50%,
    header: context {
      if counter(page).get().first() > 1 {
        text(font: note-serif, size: 7.5pt, fill: rgb("#AAA49B"),
          if short-title != none { short-title } else { title })
      }
    },
    footer: context {
      align(center, text(font: serif, size: 8.2pt, fill: muted, counter(page).display("1")))
    },
  )
  set text(font: serif, size: 10.7pt, fill: ink,
    lang: if language.starts-with("zh") { "zh" } else { language },
    region: if language.starts-with("zh-") { language.slice(3) } else { none },
    cjk-latin-spacing: auto, ligatures: true, kerning: true,
    costs: (widow: 300%, orphan: 300%, runt: 180%))
  set par(
    justify: true,
    leading: .78em,
    first-line-indent: (amount: 2em, all: true),
    spacing: 1.03em,
    justification-limits: (tracking: (min: -0.01em, max: 0.02em)),
  )
  show link: set text(fill: accent)
  show raw: set text(font: mono, size: 8.4pt)
  show raw.where(block: true): it => block(width: 100%, breakable: true, above: .7em, below: .8em,
    inset: (left: 3mm), stroke: (left: .45pt + rule))[#it]
  show math.equation: set text(font: math-face)
  show math.equation.where(block: true): it => block(above: .8em, below: .8em, breakable: false)[#align(center, fit-width(it))]
  set footnote.entry(separator: line(length: 28%, stroke: .3pt + rule), clearance: .75em, gap: .4em, indent: 0pt)
  show footnote.entry: it => {
    let location = it.note.location()
    let values = counter(footnote).at(location)
    let number = numbering(it.note.numbering, ..values)
    let gap = .3em
    let marker-width = measure(number).width + gap
    set text(size: 8.3pt, font: sans, fill: muted)
    par(justify: true, first-line-indent: 0pt, hanging-indent: marker-width,
      leading: .46em, spacing: .15em)[
        #link(location, text(size: 7.7pt, fill: accent, number))#h(gap)#it.note.body
      ]
  }
  show super: set text(font: sans, size: .72em, fill: accent)
  show heading: it => {
    if it.level == 1 {
      block(above: 1.8em, below: .7em, breakable: false, sticky: true)[
        #text(font: display-serif, size: 15pt, weight: "bold", fill: ink, it.body)
        #v(.32em)
        #line(length: 12mm, stroke: .55pt + accent)
      ]
    } else if it.level == 2 {
      block(above: 1.8em, below: .7em, breakable: false, sticky: true)[
        #text(font: display-serif, size: 12pt, weight: "bold", fill: ink, it.body)
      ]
    } else {
      block(above: 1.25em, below: .9em, breakable: false, sticky: true)[
        #text(font: display-serif, size: 10.7pt, weight: "bold", fill: rgb("#55463E"), it.body)
      ]
    }
  }
  show quote.where(block: true): it => block(above: 1.1em, below: 1.1em, inset: (left: .8em, right: 2mm),
    stroke: (left: .45pt + rule), breakable: true)[
      #set text(font: note-serif, size: 10.5pt, fill: rgb("#514B45"))
      #set par(first-line-indent: 0pt, leading: .78em, spacing: .3em, justify: true)
      #it.body
    ]
  show emph: it => text(font: display-serif, fill: accent, it)
  show strong: it => text(font: display-serif, weight: "bold", it)
  show figure.caption: set text(font: sans, size: 8pt, fill: muted)
  show figure: set block(breakable: false, above: 1em, below: 1.2em)
  if title != none {
    let byline = if authors.len() > 0 and date != none { [#authors.join([ · ]) · #date] }
      else if authors.len() > 0 { authors.join([ · ]) }
      else if date != none { date }
      else { none }
    block(above: 5mm, below: 4.5mm, breakable: false)[
      #if title-id != none { box(width: 0pt, height: 0pt)[#metadata(none)#label(title-id)] }
      #set par(justify: false, first-line-indent: 0em)
      #text(font: mono, size: 7.2pt, weight: "bold", fill: accent, tracking: .1em, essay-type)
      #v(1.6mm)
      #text(font: display-serif, size: 21.5pt, weight: "bold", fill: ink, title)
      #if subtitle != none { v(1.7mm); text(font: note-serif, size: 10.5pt, fill: muted, subtitle) }
      #if byline != none {
        v(2.8mm)
        text(font: sans, size: 7.8pt, fill: muted, byline)
      }
      #v(3mm)
      #line(length: 10mm, stroke: .7pt + accent)
    ]
  }
  if abstract != none {
    block(above: .2em, below: 1.25em, inset: (left: 3mm, top: 1mm, bottom: 1mm),
      stroke: (left: .55pt + rule),
      text(font: note-serif, size: 9.8pt, fill: muted, abstract))
  }
  body
}
