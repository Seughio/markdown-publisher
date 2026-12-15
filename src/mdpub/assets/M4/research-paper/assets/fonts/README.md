# Research Paper 字体资产与许可证

本目录存放 `research-paper` 正式模板使用的开源数学字体，由 `M3/design-system/converter.py` 在 `--type research-paper` 构建时自动传入 `--font-path`。

| 字体家族 | 版本 | 文件 | 许可证 | 官方来源 |
| --- | --- | --- | --- | --- |
| Libertinus Math | v7.051 | `LibertinusMath-Regular.otf` | SIL Open Font License 1.1 (`OFL.txt`) | `https://github.com/alerque/libertinus/releases/tag/v7.051` |

说明：

- `Libertinus Math` 与 `Libertinus Serif`（Typst 内置）属同一字族体系，实测在分式、积分、矩阵、花体、黑板粗体及希腊字母上覆盖完整，无缺字与系统回退，且字重与 `Noto Serif SC` + `Libertinus Serif` 正文高度协调。
- 代码与目录树等宽字体直接复用 [Developer Docs 字体资产](../../../M4/developer-docs/assets/fonts/README.md) 中的 `JetBrains Mono` 与 `Sarasa Mono SC`，不在本目录重复拷贝。
