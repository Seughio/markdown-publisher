# 安装维护、升级与卸载

## 安装安全

`manage_skill.py install` 只创建目标目录，不覆盖现有同名 Skill。目标已存在时命令失败并保留现有内容。安装器写入 `.mdpub-release.json` 标记，只管理由本发行包创建的副本。

引擎 `manage_engine.py install` 只创建项目 `.mdpub`，发现已有目录会拒绝继续。引擎和 Python wheel 通过随包文件离线安装。失败时会清理本次创建的部分环境，不触碰既有环境。

安装和更新不会改用户全局配置、PATH、宿主 settings 文件或公开仓库。

## 升级

解压新版本到新目录，先检查其 `SHA256SUMS.json`，再在原项目路径运行相应 `upgrade` 命令。升级仅作用于带本发行版标记的目录。升级前的 Skill 或引擎会移动到同一父目录 `.mdpub-backups/` 留存。

虚拟环境含有绝对解释器路径，安装器在固定 `.mdpub` 位置重建升级版，不把一个已创建的虚拟环境移动到另一路径。若新版本安装失败，旧环境会恢复。

```powershell
python .\install\manage_engine.py upgrade --project-root .
python .\install\manage_skill.py upgrade --host codex --scope project --project-root .
```

若同名目录不是本发行版安装器创建，升级会拒绝并报告路径。先人工检查来源和备份，再决定是否移除冲突。

## 卸载与恢复

卸载把被管理的目录移动到 `.mdpub-backups/`，不会递归删除数据：

```powershell
python .\install\manage_skill.py uninstall --host codex --scope project --project-root .
python .\install\manage_engine.py uninstall --project-root .
```

用户范围将 `--scope` 改成 `user`。恢复时先确保目标路径不存在，再将备份移回宿主对应目录。WorkBuddy 通过 UI 安装时，应在 WorkBuddy 技能管理界面卸载。

## 故障诊断

```powershell
python .\install\manage_engine.py doctor --project-root .
```

若报 `TOOL_MISSING`，安装缺失的独立工具并重新打开终端，使进程获得正确 PATH。若报 `TOOL_VERSION_UNSUPPORTED`，使用 Windows 验证范围内的 Pandoc 3.8/3.9 与 Typst 0.14.2。`FONT_MISSING` 说明当前 Profile 需要的系统字体不存在，可用 mdpub doctor 输出确认具体 Profile 和字体名。若报 `BIBLIOGRAPHY_INVALID`，检查本地 `.bib` 路径和 citation key，不要补造引用数据。

更新或卸载后保留 `.mdpub-backups` 直至新安装及产出验证完成。

安装器会拒绝受管路径下的符号链接和 Windows Junction。若进程异常退出并遗留 `.mdpub-engine.lock` 或 `.mdpub-skill.lock`，先确认无安装进程运行并检查现有环境与备份，再移除空锁目录。
