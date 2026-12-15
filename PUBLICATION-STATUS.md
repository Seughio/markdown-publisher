# Markdown Publisher v0.1.0 公开发行就绪记录

2026 年 12 月 15 日。候选源码采用 MIT。发行 wheel 同时含 OFL 字体，包元数据声明 `MIT AND OFL-1.1`。版权行用项目维护者称谓，未添加个人身份信息。字体、依赖、样稿与品牌资产分别保留来源记录。[许可证](LICENSE) · [第三方声明](THIRD-PARTY-NOTICES.md) · [401 项逐文件归属清单](ASSET-PROVENANCE.csv) · [样稿归属记录](samples/ATTRIBUTION.md) · [品牌来源与许可](brand/SOURCES.md)

品牌包内 260 个 repository 文件与最终候选目录逐项 SHA-256 一致。品牌构建器离线检查 259 个资产、20 对札记稿件/PDF、十布局注册表和本地文档链接全部通过。

从最终候选源码构建 sdist，再从 sdist 重建 wheel。发行装配器逐文件核对 wheel 与源码及许可证文本，并校验十组 Gallery 和 Skill 配套源码。最终离线 ZIP 解压后运行内置 92 项文件清单验证，在研发树以外的临时项目中安装引擎与 Codex 项目级 Skill，真实 CLI 完成十种布局转换及 PDF 检查，输入 Markdown 哈希保持一致。[十布局结果](validation/final-layout-results.json)

| 项目 | 验证结果 |
| --- | --- |
| 自动化测试 | 25 项全部通过，1 项 Windows symlink 特权测试跳过，包括既有 19 项和 6 项新增安装安全测试。 |
| 安装器生命周期 | 独立安装验证 4 项全部通过，覆盖引擎和 Skill 安装、冲突保护、升级、卸载、失败清理及升级回滚。 |
| 专用秘密扫描 | Gitleaks 8.30.1 对公开源码、发行归档、归档内的 wheel 和 Gallery PDF 提取文本执行扫描，零发现。 |
| 平台与 CI | Windows 11、Python 3.12.13、Pandoc 3.9.0.2、Typst 0.14.2 实测。GitHub Actions Run 49506405078 已通过 Windows/Linux runner、Python 3.11/3.12 产品矩阵和独立品牌检查。macOS 待运行。 |

本地发行产物位于 `dist/r1/`。其中 ZIP 供离线安装，wheel 供已有 Python 环境，`SHA256SUMS` 供解压或安装前核对。品牌读物与设计札记随离线包提供，完整可编辑源文件仅随源码仓库。Social Preview、描述和 Topics 见 [GitHub 发布资料](GITHUB-RELEASE.md)。工具的安全使用边界见 [SECURITY.md](SECURITY.md) 和 [安全验证记录](SECURITY-AUDIT.md)。

工作区里的 `Markdown Publisher品牌设计板.png` 留在本地，未列入公开源码清单、秘密扫描范围或发行包。

完整 M0–M5 档案留在原研发工作区，品牌 ZIP 和屏幕审阅图留在本机 `dist/brand-kit/`，二者均未被改动或纳入公开包。历史、冻结文件和备份建议见 [项目归档说明](PROJECT-HISTORY.md)。

仓库已创建为私有候选，Description 和 Topics 已设置。v0.1.0 Release 草稿已创建并附加最终 ZIP、wheel 和 SHA-256 清单，草稿目标为最终源码提交。Social Preview 仍需在 GitHub 设置页上传 `docs/brand/social-preview.png`，完成后由维护者继续进行最终公开前审阅。
