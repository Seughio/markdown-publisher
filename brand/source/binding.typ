// Only the cover, contents and colophon of the brand specimen volume.
// The ten engine pages are inserted unchanged by volume.py.
#set document(title: "Design Notes", author: "Markdown Publisher")
#let paper = rgb("#F8F7F4")
#let ink = rgb("#243D48")
#let teal = rgb("#527F80")
#let slate = rgb("#7A9199")
#let copper = rgb("#A85540")
#let rule = rgb("#BFCBCB")
#let soft = rgb("#49636B")
#let serif = "MP Serif"
#let display = "MP Display"
#let sans = "MP Sans"
#set page(width: 210mm, height: 297mm, margin: 0mm, fill: paper)
#set text(font: serif, fill: ink, size: 11pt, lang: "en")
#set par(leading: .48em)
#let at(x,y,body) = place(top+left, dx: x*1mm, dy: y*1mm, body)
#let label(title) = text(font:sans, size:8pt, tracking:.135em, fill:soft, upper(title))
#let heading(body) = text(font:display, size:29pt, tracking:-.015em, body)
#let small(body) = text(font:sans, size:8.7pt, fill:soft, body)
#let stroke(x,y,w,col:rule,thick:.5pt) = at(x,y,line(length:w*1mm,stroke:thick+col))
#let frame(name,chart) = {
  at(19,16,image("../identity/mark.svg",width:13.2mm))
  at(37,19,label("Markdown Publisher"))
  at(123,19,block(width:68mm,align(right,label(name))))
  stroke(19,30,172)
  stroke(19,30,24,col:teal,thick:.95pt)
  stroke(19,270,172)
  at(19,276,small("Open Source Publishing"))
  at(126,276,block(width:65mm,align(right,small(chart))))
}
#let notes = json("../../docs/brand/press/proofs.json").cases
#frame("The specimen series","First edition    /    0.1.0")
#at(18,48,text(font:display,size:67pt,tracking:-.025em,"Design Notes"))
#at(20,80,text(size:20pt,style:"italic","Six document profiles. Ten layouts."))
#at(19,104,line(length:10.5mm,angle:90deg,stroke:1.6pt+copper))
#at(24,104.6,block(width:136mm,text(size:11.5pt,
  "The identity of Markdown Publisher in ten original articles, from a geometry lesson to a study of image reduction.")))
#at(0,130,image("../../verification-output/brand-cache/volume-cover.jpg",width:210mm))
#at(19,247,text(font:serif,size:13pt,style:"italic","Editorial elegance. Engineering precision."))
#pagebreak()
#frame("Design Notes","Contents")
#at(18.6,41,heading("Contents"))
#at(19,62,small("Select a title to open its page. The PDF bookmarks follow the same order."))
#let titlecase(s) = s.split("-").map(w => upper(w.first()) + w.slice(1)).join(" ")
#for (n,note) in notes.enumerate() {
  let y=78+n*18.2
  stroke(19,y,172)
  at(19,y+4,text(font:sans,size:10pt,fill:copper,if n < 9 { "0" + str(n+1) } else {str(n+1)}))
  at(34,y+3.2,block(width:157mm,text(size:12.2pt,note.title)))
  at(34,y+10.1,small(titlecase(note.profile)+"    /    "+titlecase(note.layout)))
}
#pagebreak()
#frame("Design Notes","Colophon")
#at(18.6,41,heading("Colophon"))
#at(19,68,block(width:165mm,[
  #label("The ten pages")
  #v(2.8mm)
  The manuscripts were written for this collection. Markdown Publisher 0.1.0
  rendered each article locally with Pandoc 3.9.0.2 and Typst 0.14.2.
  Each leaf retains its original dimensions, headers, footers and type.
  The changes of scale and numbering between articles belong to their
  individual layouts.

  #v(8mm)
  #label("Lettering and illustration")
  #v(2.8mm)
  The open book and its central letter were drawn for Markdown Publisher.
  The Reading Room depicts an imaginary library. The landscape in articles
  05 and 09 is an original illustration titled #emph[The Far Shore].
  Playfair Display, Source Serif 4 and Inter set the three binding pages.

  #v(8mm)
  #label("Rights and sources")
  #v(2.8mm)
  Copyright © 2026 The Markdown Publisher maintainer. Original writing
  and artwork are available under the MIT License. The embedded font
  subsets retain their upstream terms. See the project license and the font credits in
  #text(font:sans,size:9.5pt)[brand/SOURCES.md]. Manuscripts, illustrations and
  PDF checksums are in #text(font:sans,size:9.5pt)[docs/brand/press].

  #v(4mm)
  #small("Noto Sans SC, Noto Serif SC, Libertinus Serif, Libertinus Math, JetBrains Mono, New Computer Modern Math and DejaVu Sans Mono appear in the article pages.")
]))
#at(19,205,image("../../docs/brand/press/far-shore.png",width:172mm))
