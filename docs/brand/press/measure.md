---
title: Measuring the Book
eyebrow: Geometry for Editors
subtitle: Proportion and clear space
lang: en
---

# Scaling a drawing

The outline of an open book has a fixed shape. On a small page the drawing, the gap around it and the distance between leaves all change in the same proportion. Measure the drawing first, then reserve the empty paper.

::: {.definition label="Definition"}
Clear space is the minimum distance between the boundary of a mark and an unrelated object. For this mark the distance on each side equals one eighth of the width of the book.
:::

![The solid rectangle encloses the drawing. The dashed line marks the limit for neighbouring type.](clear-space.png)

## From units to pixels

The original book occupies a box 512 units wide and 332 units high. If the printed width is $w$, the scale factor is $s=w/512$. The height $h$ and the clear space $c$ follow directly.

::: {#eq-scale .equation}
$$
h=332s=\frac{83}{128}w,\qquad c=64s=\frac{w}{8}
$$
:::

::: {.example label="Worked example"}
A proof has a 240-pixel opening, including the two side margins. What width should the book occupy?
:::

The two margins add a quarter of the book width. Solve $w+2c=240$ to obtain $w=192$ pixels. Each margin is 24 pixels and the book is 124.5 pixels high before rasterisation.

## Check your result

If the available opening doubles, what happens to the width of the book? Explain why the ratio of the opening to the book stays fixed.
