
#let sans-face = "Noto Sans SC"
#let serif-faces = ("Libertinus Serif", "Noto Serif SC")
#let mono-faces = ("DejaVu Sans Mono", sans-face)
#let math-face = "New Computer Modern Math"
#let a4-width = 210mm

#let fit-width(body) = layout(size => context {
  let natural = measure(box(body)).width
  if natural > size.width {
    align(center, scale(size.width / natural * 100%, reflow: true, body))
  } else { body }
})

#let table-edges(head, foot) = (
  if head.len() == 0 { () } else { (table.header(..head, repeat: true),) },
  if foot.len() == 0 { () } else { (table.footer(..foot, repeat: false),) },
)

#let two-up(gap, row-gap, items) = grid(columns: (1fr, 1fr),
  column-gutter: gap, row-gutter: row-gap, align: left + top, ..items)

#let url-display(address) = {
  let long-token = regex("[a-zA-Z0-9._%~+-]{29,}")
  if address.match(long-token) == none { link(address) }
  else {
    let shown = address.replace(long-token, match =>
      match.text.clusters().chunks(22).map(part => part.join()).join("\u{200b}"))
    link(address, shown)
  }
}
