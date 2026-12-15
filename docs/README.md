# Markdown Publisher v0.1.0 用户手册

Markdown Publisher 将普通 Markdown 转换为出版级 PDF。出版引擎负责稳定排版，Agent Skill 根据文稿用途选择六类文档中的十种布局。日常任务通常只需一句话。

## 快速开始

在 Windows 11 上准备 Python 3.11 或更高版本、Pandoc 3.8 或 3.9、Typst 0.14.2，以及 Poppler 25.02.0。PDF 质量检查需要 `pdftotext` 和 `pdffonts` 位于 PATH。Pandoc 与 Typst 独立于 Python wheel 安装，发布包不修改系统 PATH。

解压发布目录后，在项目根目录执行：

```powershell
python .\install\manage_engine.py install --project-root .
python .\install\manage_engine.py doctor --project-root .
```

引擎安装在项目本地 `.mdpub`。每个项目单独安装，无需激活虚拟环境。执行转换：

```powershell
& .\.mdpub\Scripts\mdpub.exe convert "C:\docs\notes.md" --format json
```

安装 Skill 后，也可通过其 launcher 调用同一项目引擎。

## Skill 安装

在发布目录中运行以下命令，将 Skill 安装到当前项目：

```powershell
python .\install\manage_skill.py install --host codex --scope project --project-root .
```

用户级安装可用 `--scope user`，目录为宿主的个人 Skills 目录。安装器拒绝覆盖任何已有同名目录。升级只处理带本工具标记的安装，并自动保留上一版备份。卸载将已管理目录移出发现路径并放入 `.mdpub-backups`，不会直接删除内容。

安装完成后启动新会话。在提示中可直接说“把这个 Markdown 转成适合课堂讲解的 PDF”，或显式指定布局“按 Research Paper / Journal 转换”。语义增强必须获得单独授权，原稿保持不变。

详见[宿主安装指南](hosts.md)及[升级、卸载与恢复](maintenance.md)。

## 常用任务

- 普通转换与自动选型：[自然语言转换](usage.md#普通转换和智能选型)
- 指定 Profile/Layout：[明确指定布局](usage.md#明确指定布局)
- 语义增强与原稿保护：[授权语义增强](usage.md#授权语义增强)
- 缺图、字体或书目错误：[异常诊断](usage.md#异常处理)
- 十种正式出版形式：[样张库](../samples/README.md)

## 支持范围

引擎已在 Windows 11 上验证。Pandoc 3.8、3.9.0.2、Typst 0.14.2 与 Poppler 25.02.0 已验证。十种布局样稿和当前 Skill 的19项测试均有独立记录。

Codex CLI 0.177.4 完成项目级 Skill 发现、明确触发及真实 PDF 转换验证。Claude Code 未在本轮实测，Gemini CLI 的模型调用受认证阻塞，WorkBuddy 的调用步骤未完成。三者按官方目录规范提供安装方法，但兼容性仍待各宿主实际运行验收。GitHub Actions 已在 Windows 和 Ubuntu 完成 Python 3.11/3.12 的发行流水线验证，macOS 尚未验证。
