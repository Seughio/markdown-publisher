# Developer Docs 字体依赖与许可证

本目录存放 Developer Docs 正式模板专用代码字体，由 `M3/design-system/converter.py` 在 `--type developer-docs` 构建时自动传入 `--font-path`。

| 字体家族 | 版本 | 包含字重 | 许可证 | 官方来源 |
| --- | --- | --- | --- | --- |
| JetBrains Mono | v2.304 | Regular, Medium, SemiBold, Bold, Italic, BoldItalic | SIL Open Font License 1.1 (`JetBrainsMono-OFL.txt`) | `https://github.com/JetBrains/JetBrainsMono/releases/tag/v2.304` |
| Sarasa Mono SC | v1.0.44 | Regular, SemiBold, Bold, Italic | SIL Open Font License 1.1 (`SarasaGothic-LICENSE.txt`) | `https://github.com/be5invis/Sarasa-Gothic/releases/tag/v1.0.44` |

说明：

- 西文代码主字体使用 `JetBrains Mono`，备选字体链为 `Cascadia Mono`、`IBM Plex Mono`。
- 中文代码与目录树回退字体使用 `Sarasa Mono SC`，确保中文字符在等宽网格中占据两个西文字符宽度，并与西文基线协调。
- 字体文件仅放置在 `M4/developer-docs/assets/fonts/`，不写入全局工具缓存，以保持既有文档类型的环境基线隔离。
