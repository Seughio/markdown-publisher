# 十种样稿的来源与授权

表中的名称同时对应 `samples/source/<名称>.md`、`samples/<名称>.pdf`、`samples/preview/<名称>.png` 和 `skill/markdown-publisher/references/examples/fixtures/<名称>.md`。逐份核对正文、数学表达式、数据、引文和图片。十份公开 Markdown 无外部图片、参考文献文件或出版物引文。样稿正文及项目生成的页面预览按 MIT 提供，PDF 内嵌字体保留各自条款。

| 名称 | 正文、引文与数据来源 | 处理 |
| --- | --- | --- |
| `academic-annotated` | 项目撰写的频率响应概念和检查提示，使用通用记号。 | 保留。 |
| `academic-review` | 项目撰写的复习卡片和练习。 | 保留。 |
| `academic-textbook` | 项目撰写的振子习题，自设质量、刚度和阻尼。 | 保留。 |
| `consulting-report` | 项目自拟零售扩张情景、指数和经营门槛，未使用企业记录。 | 正文和 fixture 补充虚构标识，重渲染。 |
| `developer-docs` | 项目自身的 CLI 命令和示意输出。 | 保留。 |
| `editorial-essay` | 项目原创短文。引文块是样稿作者自撰的句子。 | 保留正文。PDF 与预览改用模板已有的开放字体回退。 |
| `research-journal` | 项目示意模型、通用阻抗定义与示例参数。 | 保留。 |
| `research-review` | 项目自拟的方法比较表，使用通用控制概念。 | 明示比较为假设场景，重渲染。 |
| `technical-engineering-review` | 历史夹具中的 4.9 US gal/min、温度及捕热率可追溯至 LBNL-6641E 表 F-1。 | 公开正文和 fixture 局部替换为明确标识的虚构工况和数据，重渲染。未将原数据表纳入公开稿。 |
| `technical-publication` | 项目撰写的通用双回路说明，无厂商资料、额定数据或外部图件。 | 保留。 |

PDF 与 Markdown 的 SHA-256、页数以及 PDF 字体列表见 [samples.json](samples.json)。编辑样稿时使用 Typst 现有的 Noto Serif SC 回退，发行 PDF 中排除了旧验收文件的 FangSong 子集。其余子集来自项目随附字体、Typst 内置字体和 Noto SC。 [Typst 字体与许可证](https://github.com/typst/typst-assets/tree/main/files/fonts) · [Noto CJK](https://github.com/notofonts/noto-cjk) · [第三方声明](../THIRD-PARTY-NOTICES.md)
