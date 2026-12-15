# Markdown Publisher v0.1.0

Markdown Publisher 将可信的本地 Markdown 排版为经过检查的 PDF，提供六种文稿类型和十种布局。可单独使用 CLI，也可安装 Agent Skill，根据读者和用途辅助选型。语义增强须经明确授权。

## 安装

准备 Python 3.11+、Pandoc 3.8 或 3.9、Typst 0.14.2、Poppler，以及静态版 Noto Sans SC、Noto Serif SC。将本发行包解压到项目目录并核验。

```powershell
python install/verify_release.py
python install/manage_engine.py install --project-root .
python install/manage_engine.py doctor --project-root .
$mdpub = ".\.mdpub\Scripts\mdpub.exe"
& $mdpub profiles
& $mdpub convert .\samples\source\research-journal.md --profile research-paper --layout journal -o paper.pdf
```

Codex 项目级 Skill 可用 `python install/manage_skill.py install --host codex --scope project --project-root .` 安装。安装后新开 Codex 会话。

## 内容

- `engine/` 包含从源码构建的引擎 wheel 和 pypdf 依赖 wheel。
- `install/` 包含离线安装、完整性验证及链接保护工具。
- `samples/` 包含十种布局的源稿、PDF、预览及归属记录。
- `docs/` 包含架构、安装、使用、维护、宿主兼容性和限制说明。

可编辑标志、原创插画、双语版式导览和设计札记完整样册见源码仓库。它们不重复装入离线安装包。

## 验证范围

GitHub Actions 已在 Windows 与 Ubuntu、Python 3.11/3.12 上完成源码测试、wheel 构建、隔离离线安装和十布局转换，运行 Pandoc 3.8、Typst 0.14.2 与 Poppler。Windows 11 本机另测 Pandoc 3.9.0.2。macOS 尚未验证；其他 Agent 宿主尚未完成实际调用测试。

使用可信文稿、本地资源和可信工具。本地文稿可引用当前账户有权读取的文件。本工具用于本地出版，不是处理任意外部上传内容的在线服务。[安全说明](SECURITY.md)

项目原创文件采用 MIT。字体及依赖遵循各自上游许可，见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
