[Home](../../README.md) · [中文首页](../../README.zh-CN.md) · [Layout guide](layouts.md) · [版式导览](layouts.zh-CN.md)

# Design notes · 设计札记

[Read the 13-page PDF · 翻阅样册](design-notes.pdf) · [Page comparison · 整页对照](press/folio.png) · [Brand board · 品牌总览](board.png)

Ten articles explore the drawings, typography and production of Markdown Publisher. They were written for this project and typeset locally with the ten registered layouts of `mdpub` 0.1.0. The title of each article links to its PDF. The collected edition adds an illustrated cover, a linked contents page and a colophon. Articles retain their original page sizes.

合订本的第 3 至 12 页是引擎实际生成的十篇稿件。封面、可点击目录和版权页为样册单独设计。点击英文篇名可打开 PDF，右栏分别提供源稿、页面预览和插图。另有[十份短样稿](../../samples/README.md)，适合查阅语义标记的最简用法。

[![All ten illustrated pages in registry order](press/folio.png)](press/folio.png)

| Article · 篇名 | Profile / Layout · 文件 |
| --- | --- |
| **01**　[Measuring the Book](press/measure.pdf)<br>书标的比例与留白 | `academic-notes`<br>`textbook`<br>[MD](press/measure.md) · [PNG](press/pages/measure.png) · [Art](press/clear-space.png) |
| **02**　[Reading an Engraving](press/margins.pdf)<br>读懂一幅版画 | `academic-notes`<br>`annotated`<br>[MD](press/margins.md) · [PNG](press/pages/margins.png) · [Art](press/portico.png) |
| **03**　[Proofreading the Mark](press/proofreader.pdf)<br>校样复习与自测 | `academic-notes`<br>`review`<br>[MD](press/proofreader.md) · [PNG](press/pages/proofreader.png) |
| **04**　[Colour Contrast on Paper](press/colour.pdf)<br>纸白底色上的色彩对比 | `technical-report`<br>`engineering-review`<br>[MD](press/colour.md) · [PNG](press/pages/colour.png) · [Art](press/contrast.png) |
| **05**　[Line and Tone in a Printed Landscape](press/line-and-tone.pdf)<br>风景版画中的线条与明暗 | `technical-report`<br>`technical-publication`<br>[MD](press/line-and-tone.md) · [PNG](press/pages/line-and-tone.png) · [Art](press/far-shore.png) |
| **06**　[A Library Made of Lines](press/the-library.pdf)<br>线条筑成的图书馆 | `editorial-essay`<br>`literary`<br>[MD](press/the-library.md) · [PNG](press/pages/the-library.png) · [Art](press/library.png) |
| **07**　[Choosing a Cover for Each Reader](press/covers.pdf)<br>为不同读者选择封面 | `consulting-report`<br>`executive-analysis`<br>[MD](press/covers.md) · [PNG](press/pages/covers.png) · [Art](press/editions.png) |
| **08**　[Inspect the Layout Registry](press/field-guide.pdf)<br>检查布局注册表 | `developer-docs`<br>`field-guide`<br>[MD](press/field-guide.md) · [PNG](press/pages/field-guide.png) |
| **09**　[Image Reduction and the Survival of Fine Detail in a Printed Landscape](press/reduction.pdf)<br>图像缩小后，风景版画的细节保留了多少 | `research-paper`<br>`journal`<br>[MD](press/reduction.md) · [PNG](press/pages/reduction.png) · [Art](press/far-shore.png) |
| **10**　[The Open Book at Three Scales](press/variants.pdf)<br>三种尺度的书标 | `research-paper`<br>`review`<br>[MD](press/variants.md) · [PNG](press/pages/variants.png) · [Art](press/variants.png) |

## Inside the banner

[![The book mark, library engraving and five page proofs](hero.png)](hero.png)

From front to back, the five sheets are **09, 04, 01, 06 and 08**. The perspective, side lighting, cast shadows and paper edges belong to the composition. The content on each printed face comes from its PDF. The dome and the trees are part of an original illustration of a fictional library.

封面从前到后依次为缩图研究、色彩对比度报告、书标比例讲义、图书馆随笔和命令指南。五张页面取自本页对应的 PDF。合成时仅处理透视、光影、纸边与裁切，保留引擎实际输出的文字、图片和版式。

## Measurements and sources

- **04** uses opaque sRGB values from the brand palette. The chart follows the W3C definitions of [relative luminance](https://www.w3.org/WAI/WCAG22/Understanding/relative-luminance.html) and [contrast ratio](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).
- **07** compares the geometry of three cover formats. Its dimensions describe the artwork.
- **08** reports the local `mdpub profiles --format json` registry, queried with the PowerShell expressions in the article.
- **09** averages equal square blocks of the original [landscape](press/far-shore.png). Its grey-level error uses stored colour codes. The contrast calculation in **04** uses linearized channels. The source checkout includes the computations in `brand/source/studies.py` and `brand/source/proofs.py`.
- **01–03, 05–06 and 10** use the original drawings, lettering and writing of this project, including the quotation in the essay. The widths in the three-mark comparison are editorial recommendations for this identity.

[File hashes and embedded fonts](press/proofs.json) · [Original sample credits](../../samples/ATTRIBUTION.md) · [Project license](../../LICENSE) · [Third-party terms](../../THIRD-PARTY-NOTICES.md)

## Reproduce a page

With `mdpub` on your path, run these commands from the project root. The new PDFs have separate names so the reference pages stay intact.

```powershell
$press = "docs/brand/press"
mdpub convert `
  "$press/reduction.md" `
  --profile research-paper `
  --layout journal `
  -o reduction-proof.pdf

mdpub convert `
  "$press/colour.md" `
  --profile technical-report `
  --layout engineering-review `
  -o colour-proof.pdf
```

Use the profile and layout in the table to reproduce any other page. The [records](press/proofs.json) include the SHA-256 digest of every manuscript, figure and PDF. Reproducing the exact bytes requires matching tools, resources and fonts.

原创文字、样例数据、插图与版面合成按[项目 MIT 许可证](../../LICENSE)提供。PDF 中嵌入的字体子集保留各自条款，包括 [Noto SC](https://github.com/notofonts/noto-cjk)、[Typst 内置字体](https://github.com/typst/typst-assets/tree/main/files/fonts)、[JetBrains Mono 和 Libertinus Math](../../THIRD-PARTY-NOTICES.md)。对照短样稿请查阅[归属记录](../../samples/ATTRIBUTION.md)。

## Brand files · 品牌图版

[![Logo, palette, typography and the publication series](board.png)](board.png)

[Identity board](board.png) · [Logo and icons](standards.png) · [Applications](applications.png) · [Social preview](social-preview.png) · [Mobile banner](hero-mobile.png) · [中文版横幅](hero-zh.png)

Use the full open book from 64 px, the simplified mark at smaller sizes and the separate avatar for square placements. Reserve one eighth of the book width on every side. Use the reversed signature on Ink. Keep the printed pages on their own paper colour in both themes.

The source checkout includes `BRAND.md`, editable artwork, attribution records and build instructions under `brand/`. The images and PDFs live under `docs/` so they can travel with the offline documentation.

完整品牌规范位于源码根目录的 `BRAND.md`。`brand/` 中提供 SVG 母版、设计源文件和许可记录，阅读所需的插图与 PDF 均随 `docs/` 目录分发。

*Editorial elegance. Engineering precision.*
