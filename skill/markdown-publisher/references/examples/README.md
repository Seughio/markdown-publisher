# Verified publishing examples

These examples demonstrate the components and structures supported by Markdown Publisher. The fixture Markdown files were compiled with the v0.1.0 engine, Pandoc 3.9, Typst 0.14.2, and the shipped profile assets. All fixture content demonstrates layout and syntax. Technical, consulting, and research values are illustrative and are not findings for reuse. The sample library contains ten PDFs and previews. Its `samples/samples.json` records source and PDF SHA-256 values.

Use a fixture to understand component relationships and visual intent. Transfer only the relevant structure to a user’s sidecar, preserve the user’s words and data, and run the semantic verifier. Examples are not a content template.

## Academic Notes

### Textbook: introduce, solve, then name the boundary

The worked-example block below is excerpted from the frozen spring-mass sample. A problem statement introduces a task. The solution remains in sequence. A note stays beside the step whose assumption it qualifies.

```markdown
::: {.example label="题干"}
已知 $m=2.00\,\mathrm{kg}$、$k=200\,\mathrm{N/m}$、$c=4.00\,\mathrm{N\,s/m}$，施加 $F(t)=10\cos(8t)\,\mathrm N$。求稳态位移。
:::

::: {.step label="第一步"}
无量纲化。$\omega_n=10.00\,\mathrm{rad/s}$、$\zeta=0.100$，因此 $r=0.800$。
:::

::: {.note}
先确认输出量，再选择相应的频率响应函数。
:::
```

**Use when** the note is a short qualification of the immediately preceding step. **Counterexample** placing a note that explains the whole chapter after one local step. That breaks the proximity cue. Move chapter-level explanation into ordinary prose.

### Annotated: keep the anchor and note adjacent

The `annotated` layout uses adjacent short paragraphs and `.note` blocks as a local pair. A long note or one containing a figure falls back into the main reading flow.

```markdown
阻尼比决定共振峰的尖锐程度。

::: {.note}
本节的扫频条件保持质量与刚度不变。
:::
```

**Use when** the note explains the sentence directly above it. **Counterexample** collecting several unrelated notes at the end of a section. The filter cannot recover their intended anchors.

### Review: parallel recall cues

The card structure below demonstrates the review section format.

```markdown
::::: {.cards}
::: {.card label="条件　先确认输出量"}
外力到位移用位移传递函数。若改为加速度输出，需在频域重新判断峰值。
:::

::: {.card label="检索　先找相位参照"}
先在 $r=1$ 处检查相位，再比较幅值峰的位置。
:::
:::::
```

**Use when** each card is short, independent, and answers the same revision prompt. **Counterexample** placing a multi-paragraph derivation or a single long card in `.cards`. It loses the side-by-side value and becomes ordinary sequential content.

## Technical Report

### Engineering Review: method, evidence, interpretation

`.analysis` is a three-block sequence. This example follows the actual filter contract. Compare it with `fixtures/technical-publication.md` and the matching PDF in the release sample library.

````markdown
::: {.analysis}
在设施侧流量约 4.9 US gal/min 时，按三个负载工况调节供水温度并记录液侧捕热率。

| 工况 | 20 °C | 30.1 °C |
| :--- | ---: | ---: |
| 满载 | 67.5% | 59.0% |

满载捕热率下降 8.5 个百分点。该结果只代表所述样机和测量窗口。
:::
````

The blocks must be children of one `.analysis` wrapper in the compiled fixture. **Use when** method, evidence object, and interpretation form one compact unit. **Counterexample** using the third block for a recommendation with no interpretation of the displayed evidence. Put the recommendation after the analysis.

### Technical Publication: local paired comparison

The publication layout supports deliberate local columns. Long derivations and continuous evidence explanations remain in the normal measure.

````markdown
::: {.pair}
::: {.column}
**设施侧**

供水温度和流量决定一次侧输入条件。
:::

::: {.column}
**设备侧**

供液流量和压差决定冷板回路工作点。
:::
:::
````

**Use when** both columns describe the same system boundary or comparison dimension. **Counterexample** placing a multi-step method in one column and a short conclusion in the other. The unequal content obscures sequence and balance. Use headings and paragraphs instead.

## Editorial Essay

This profile has no semantic component catalogue. Its compiled fixture is ordinary Markdown, showing how headings, quotation, and paragraphs carry the argument without added callouts.

## Consulting Report

### Findings before decision implications

The three `.insights` cards below retain short body text. Compare this with `fixtures/consulting-report.md` and its accepted sample PDF.

```markdown
::: {.insights}
::: {.card value="01" label="增长结构改变"}
订单增量转向高频复购。
:::
::: {.card value="02" label="供给质量成为分水岭"}
履约与售后稳定性关联留存。
:::
::: {.card value="03" label="区域扩张需要门槛"}
先验证服务半径和单位经济性。
:::
:::
```

The fixture also compiles the sample’s `.kpis` row. **Use `.insights` when** the three supported conclusions are scannable and the evidence follows nearby. **Use `.kpis` when** exactly three comparable values are already in the source. **Counterexample** putting explanatory prose inside a `.kpis` card. The template discards that body. Keep the explanation in nearby prose or use `.insights` only when it is a finding.

## Developer Docs

### Pair a real command with its output

Code kind changes presentation, not program behavior. The structure is represented in `fixtures/developer-docs.md` and its accepted sample PDF.

````markdown
```{.powershell kind="command" title="检查已安装布局"}
mdpub profiles --format json
```

```{.json kind="output" title="Example response field"}
{"id":"academic-notes","default_layout":"textbook"}
```
````

**Use when** command and output are literal and belong together. **Counterexample** labelling explanatory prose as `output`, or marking an unverified command as runnable. Keep explanation in a paragraph and preserve command text as supplied.

## Research Paper

### Journal: support a local result claim

This equation and table structure is based on the frozen `adaptive-control-paper.md`. The surrounding result sentence names the scientific relation; the display structure supplies a target for reference.

````markdown
小信号模型给出输出阻抗矩阵：

::: {#eq-impedance .equation}
$$
Z_{\mathrm{out}}(s)=\frac{\Delta V(s)}{\Delta I(s)}
$$
:::

| 参数 | 数值 | 单位 |
| :--- | ---: | :--- |
| $D$ | 1.0 | s |
| $k_p$ | 0.2 | — |
````

**Use when** the equation is a standalone display equation and the adjacent prose explains its role. Use a research-table wrapper only when a table has a meaningful caption, source note, or full-width need. **Counterexample** putting a short equation in a callout without any in-text interpretation, or wrapping prose in `.research-table` without a Markdown table as the first child.

### Review: compare literature along stable dimensions

The component choices below are adapted from the accepted Research Paper Review fixture. A topic note defines one term. The matrix compares studies on consistent dimensions. The text still interprets the pattern.

````markdown
::: {.term-note title="虚拟惯量（Virtual Inertia）"}
通过控制算法模拟同步机转子惯性方程，使扰动后的频率变化率更平缓。
:::

::: {.comparison-matrix}
| 研究对象 | 方法 | 结论 | 局限 |
| :--- | :--- | :--- | :--- |
| 单机变流器 | 阻抗分析 | 识别主导耦合模态 | 尚未覆盖多机通信延迟 |
| 微网储能 | 下垂控制 | 可实现自主功率分担 | 参数依赖线路阻抗 |
:::
````

**Use when** each row is comparable against the same research dimensions and the note is local to its term. **Counterexample** treating each paper as an incomparable free-text row or moving the synthesis into the matrix alone. Write the synthesis in prose so the literature relationship remains explicit.
