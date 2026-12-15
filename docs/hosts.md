# Agent 宿主安装指南

发布包中的 `skill/markdown-publisher` 是同一份 canonical Skill。可通过安装器安装到项目或用户目录，也可手动复制整个目录。下面的路径遵循宿主公开文档。实际兼容验证状态见各节。

## Codex

Codex 支持项目 `.agents/skills/` 和用户 `~/.agents/skills/`。项目安装命令：

```powershell
python .\install\manage_skill.py install --host codex --scope project --project-root .
```

用户范围改用 `--scope user`。本次正式发布验证沿用 Codex CLI 0.177.4 已实测的项目技能发现、Skill 显式触发与 PDF 转换链路。已安装技能可在新的会话中调用 `$markdown-publisher`。

## Claude Code

Claude Code 的项目路径为 `.claude/skills/markdown-publisher/SKILL.md`，用户路径为 `~/.claude/skills/markdown-publisher/SKILL.md`。安装命令：

```powershell
python .\install\manage_skill.py install --host claude --scope project --project-root .
```

用户范围使用 `--scope user`。启动新会话后可输入 `/markdown-publisher`。**发布包提供目录兼容方式，本阶段没有实际运行 Claude Code 验证触发和脚本执行。**

## Gemini CLI

Gemini CLI 的项目技能目录为 `.gemini/skills/`，个人技能目录为 `~/.gemini/skills/`。本地安装命令：

```powershell
python .\install\manage_skill.py install --host gemini --scope project --project-root .
```

用户范围使用 `--scope user`。交互会话中使用 `/skills list` 检查发现，必要时运行 `/skills reload`。**本机曾验证技能目录可准备，但模型任务因缺少认证未能执行。**

## WorkBuddy

WorkBuddy 的官方文档说明工作区技能位于 `.codebuddy/skills/`，并支持设置界面导入。可在目标项目使用：

```powershell
python .\install\manage_skill.py install --host workbuddy --scope project --project-root .
```

然后在 WorkBuddy 当前工作区技能管理界面确认项目技能已出现。部分版本或企业部署也支持通过界面导入技能目录或压缩包。本机没有完成发现和实际调用测试。安装器不猜测 WorkBuddy 用户目录。

## 各宿主共用的引擎安装

Agent Skill 提供编辑指引，实际 PDF 构建始终由 Python wheel 中的 mdpub 引擎执行。首次使用前在文稿项目根目录安装 `.mdpub`：

```powershell
python .\install\manage_engine.py install --project-root .
```

launcher 从绝对 Markdown/PDF 输入路径向上发现项目引擎，因此宿主的命令工作目录可以不同。引擎依赖 Pandoc、Typst、Poppler 及适合所选 Profile 的字体。程序不会改系统 PATH。

官方宿主说明：[Codex Skill 搜索路径](https://developers.openai.com/codex/skills/)、[Claude Code Skills](https://code.claude.com/docs/en/skills)、[Gemini CLI Skills](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/using-agent-skills.md)、[WorkBuddy Enterprise Skill 规范](https://staticintl.cloudcachetci.com/doc/pdf/product/pdf/1316_84384_en.pdf)。
