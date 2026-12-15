---
title: "Image Reduction and the Survival of Fine Detail in a Printed Landscape"
short-title: Image Reduction
article-type: Research Note
author: Markdown Publisher
abstract-en: "A landscape may keep its light and shade even as individual lines disappear. We use an original illustration to measure this change at six resolutions, replacing each square block of pixels with its mean. When the width falls from 2400 to 240 pixels the mean tone is unchanged. The root mean square deviation from the source reaches 11.16 grey levels on an eight-bit scale. The two measures distinguish overall tone from local variation."
keywords-en: [illustration, sampling, tone]
lang: en
---

# Study image

A thin strip of light runs between the two dark banks in *The Far Shore*. The artist used much finer strokes to describe the mountain. We ask how much of the original variation remains when a single value replaces each square group of pixels.

::: {.figure .wide}
![The Far Shore. Original artwork for this study, 2400 by 750 pixels.](far-shore.png)
:::

# Method

For each pixel we form a grey value $g$ from the stored red, green and blue codes. We use $g=0.299R+0.587G+0.114B$ without rounding. This is a measure of the image codes, not a measurement of emitted light.

Let $b$ be the side of a square block in pixels. Assign its mean to every position inside it. Write $m_i$ for the assigned value at pixel $i$ and $N$ for the original number of pixels. We report the following error in grey levels.

::: {#eq-error .equation}
$$
E_b=\sqrt{\frac{1}{N}\sum_{i=1}^{N}(g_i-m_i)^2}
$$
:::

For each value of $b$, all blocks contain the same number of samples. The weighted sum of their means therefore recovers the sum of the original codes. We calculate the statistics before rounding.

# Results

| Side $b$ | Width | Mean | $E_b$ |
| ---: | ---: | ---: | ---: |
| 1 | 2400 | 160.47 | 0.00 |
| 2 | 1200 | 160.47 | 4.87 |
| 5 | 480 | 160.47 | 8.68 |
| 10 | 240 | 160.47 | 11.16 |
| 25 | 96 | 160.47 | 14.79 |
| 50 | 48 | 160.47 | 18.52 |

Width is the number of blocks across the image. The mean is stable at all six widths. The standard deviation across block means falls from 61.88 to 59.04 levels between the original and the smallest reproduction.

# Interpretation

The broad separation of sky and foreground accounts for much of the variation in this image. The mean alone tells an editor little about the survival of small marks. Inspect a local crop alongside the whole page before choosing a size.

The values describe one illustration under square averaging. They do not establish a visibility threshold or predict the filter used by a particular browser.
