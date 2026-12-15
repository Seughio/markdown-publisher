# 已知限制与支持边界

## 平台与外部依赖

- GitHub Actions 已在 `windows-latest` 和 `ubuntu-latest` 对 Python 3.11/3.12 完成源码测试、wheel 构建、独立离线安装、工具诊断及十布局转换。Windows 11 另有本机验证。macOS 尚未实测。
- Engine 正式验证版本为 Pandoc 3.8 和 3.9.0.2。Skill verifier 的19项行为测试另在 3.1.11.1、3.8 和 3.9.0.2 通过。verifier 解析兼容测试不扩大引擎支持范围，优先遵守 `mdpub doctor` 的版本诊断。
- Typst 验证版本为 0.14.2。Poppler 25.02.0 的 `pdftotext` 与 `pdffonts` 用于 PDF 质量检查。
- Pandoc、Typst、Poppler 及 Academic Notes、Technical Report、Editorial Essay、Consulting Report 所需的系统字体不随发行包独立安装。Developer Docs 与 Research Paper 所需 JetBrains Mono、Sarasa Mono SC、Libertinus Math 随 engine wheel 提供。
- 字体 fallback 会依操作系统字体环境而异。跨主机的像素级 PDF 一致性未承诺。

## 宿主

- Codex CLI 0.177.4 已完成项目技能发现、显式调用和真实转换验证。
- Claude Code 目录格式按官方 Skills 规范准备，本版未在 Claude Code 实测。
- Gemini CLI 官方路径已核对，先前运行环境缺少模型认证，未完成模型执行。
- WorkBuddy 官方工作区目录已核对，本机实际技能调用未完成。

## 排版边界

- Typst 的跨页浮动图件、密集图件顺序、参考文献末页栏平衡、特别宽表格及超长公式仍有已知边界。出版优先保持论证顺序、图件可读性和内容完整性，不承诺自动分页总能达到理想空间利用率。
- Academic Notes、Technical Report、Research Paper 的多个布局已在十布局样张中逐项编译检查，但样张不覆盖所有真实长文、字体、表格和图件组合。
- 复杂书目输入依赖本地 BibTeX/CSL 数据。引擎报告缺失或未知数据时不会自动补造。

## 授权、版权与分发

- 自动选型属于普通出版请求的授权范围。文本改写、事实修订和语义组件增强仍需要用户分别授权。
- 项目原创文件采用 MIT。字体和随附依赖遵循各自许可证。[第三方声明](../THIRD-PARTY-NOTICES.md)
- 字体授权文本保留在 wheel 并复制到 `licenses/third-party/`。Pandoc、Typst、Poppler 由用户各自获取，按上游许可使用。
