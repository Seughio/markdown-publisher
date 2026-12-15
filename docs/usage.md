# 使用指南

## 普通转换和智能选型

安装 `markdown-publisher` Skill 并在宿主中打开文稿所在项目。可直接提出自然语言请求：

> 请把这个 Markdown 整理成适合学生复习的 PDF。

Skill 按任务目的、读者、文稿元数据和结构选择 Profile/Layout，调用确定性引擎完成排版。无可靠选型信号时使用 Academic Notes / Textbook。普通转换只读原稿，不创建中间稿，也不改写内容。

独立使用 CLI 时可运行：

```powershell
& .\.mdpub\Scripts\mdpub.exe convert "C:\docs\input.md" --format json
```

成功时 JSON 包含所选 Profile/Layout、PDF 绝对路径、页数、SHA-256 和质量信息。转换失败返回稳定错误代码。自动选型属于 Skill 的编辑判断，独立 CLI 默认使用 Academic Notes / Textbook。

## 明确指定布局

当用户指定出版类型或版式时，显式选择优先：

> 将 `report.md` 按 Technical Report / Engineering Review 排版。

对应 CLI：

```powershell
& .\.mdpub\Scripts\mdpub.exe convert "C:\docs\report.md" --profile technical-report --layout engineering-review --format json
```

完整名称见[十种布局样张](../samples/README.md)。共享 `review` 布局名时，需要用文档用途区分 Academic Notes Review 与 Research Paper Review。

## 授权语义增强

“出版”“格式化”“做成 PDF”允许选择布局，不自动授权添加出版组件、修改文字或修复论证。

可明确授权有限增强，例如：

> 在不改动文字、数据和引用的前提下，把解释“测量误差来源”的现有段落包装为合适的注释组件。保留原稿，验证内容后再交付 PDF。

Skill 会建立同目录 sidecar，展示变更差异，使用 allowlist 与语义保真 verifier 检查标题、表格关系、代码、公式、引用和资源目标，再将 PDF 渲染到候选文件。只有最终 verifier 与候选文件哈希一致时，才替换用户指定的目标 PDF。验证失败时保留原目标。事实、数据、公式、代码及引用修改需要单独明确授权。

## 异常处理

先依据 JSON `code` 诊断实际失败。输入格式问题修正输入，字体错误按 Profile 检查依赖，资源错误核对相对路径，BibTeX 错误补齐本地引用数据。不要伪造书目字段或将缺失数据推断为事实。

```powershell
& .\.mdpub\Scripts\mdpub.exe doctor --profile research-paper --layout journal --format json
& .\.mdpub\Scripts\mdpub.exe check "C:\docs\output.pdf" --format json
```

`doctor` 检查工具和 Profile 字体。`check` 检查现有 PDF 的可读文本、字体和链接。编译失败或质量检查失败时，引擎不会覆盖原有目标 PDF。
