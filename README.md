# Skill 插件仓库

本仓库公开六个 Skill 与插件项目。源码与安装包可从 Releases 下载，适用许可见各包内的 LICENSE 和来源声明。

[四款办案插件更新](https://github.com/Sven-Mirana/skill-plugins/releases/tag/legal-plugins-2026.12.25) · [诉讼可视化更新](https://github.com/Sven-Mirana/skill-plugins/releases/tag/litigation-visualization-2026.12.14) · [版本与下载清单](PACKAGES.json) · [SHA-256 校验](SHA256SUMS.txt) · [往期合集](https://github.com/Sven-Mirana/skill-plugins/releases/tag/skill-bundle-2026.11.10)

| 项目 | 版本与下载 | 形态 |
| --- | --- | --- |
| Sublation | [6.0.0-claude-code.1](https://github.com/Sven-Mirana/skill-plugins/releases/download/sublation-v6.0.0-claude-code.1/sublation-6.0.0-claude-code.1-github-source.zip) | Claude Code 插件源码 |
| 皋陶 | [1.0.0-rc.16.2](https://github.com/Sven-Mirana/skill-plugins/releases/download/legal-plugins-2026.12.25/gaotao-native-github-full-1.0.0-rc.16.2.zip) | 插件完整源码包 |
| 买卖合同纠纷 | [1.0.0-rc.13.2](https://github.com/Sven-Mirana/skill-plugins/releases/download/legal-plugins-2026.12.25/sales-contract-native-github-full-1.0.0-rc.13.2.zip) | 插件完整源码包 |
| 追偿权纠纷 | [3.1.3-wb-r7.2](https://github.com/Sven-Mirana/skill-plugins/releases/download/legal-plugins-2026.12.25/dsh-recovery-right-wbr7-3.1.3-wb-r7.2.tgz) | DeepSeek Harness 原生安装包 |
| 融资租赁普通直租纠纷 | [1.0.0-rc.10.2](https://github.com/Sven-Mirana/skill-plugins/releases/download/legal-plugins-2026.12.25/financial-lease-direct-native-github-full-1.0.0-rc.10.2.zip) | 普通直租插件完整源码包 |
| 诉讼可视化 | [Mac rc.5 和 Windows rc.6](#诉讼可视化) | 原生插件源码和安装包 |

## 皋陶、买卖合同、追偿权与普通直租

四个包更新了文书中的字母检查。带有 MA 的统一社会信用代码、合同编号、设备型号和 1#楼等可以按原件填写。皋陶、买卖、直租改用标准输入传递核对所需的来源信息，出件目录不再附带来源号码与邮箱清单。直租修复了旧版完整包安装和自检时的文件校验错误。

**付款归属风险**　买卖和直租中，同一笔付款写有多个合同号、只写尾号或涉及补充协议时，程序可能把别的合同款计入本案，低估欠款。即使检查通过，也请逐笔核对合同和回单，归属不清的款项列为待核。

**编号核对**　追偿权只核对编号写法，抄错一位也可能出件。其他三包登记来源后可核对部分编号，纯数字、单字母和不规则编号仍需人工核对。

文书、回执和日志可能包含案情、文件名和路径。请使用不含个人信息的目录名、文件名和案件标识。出件后核对退出码和回执，只对外提供人工复核过的文书。

皋陶、买卖、直租请下载完整 ZIP，按包内 README 和 SKILL.md 安装。追偿权请下载 DeepSeek Harness 原生 TGZ。直租请使用 rc.10.2，旧版 b21 完整包存在安装问题。

## 诉讼可视化

本次增加执行案件可视化。指定案卷目录后，助手在独立工作区整理材料和出处，集中列出需要核定的事项。核定后可按法官、客户和律师团队分别出图。补充材料后，可比较不同版本对各受众的影响。原有普通直租冻结 07 入口继续可用。

| 平台 | 原生插件源码 | WorkBuddy | Claude Code / Codex |
| --- | --- | --- | --- |
| Mac · Apple 芯片 · rc.5 | [源码 ZIP](https://github.com/Sven-Mirana/skill-plugins/releases/download/litigation-visualization-2026.12.14/litigation-visualization-native-1.0.0-rc.5-github-source.zip) | [安装 ZIP](https://github.com/Sven-Mirana/skill-plugins/releases/download/litigation-visualization-2026.12.14/litigation-visualization-native-workbuddy-1.0.0-rc.5-macos-arm64.zip) | [本机插件 ZIP](https://github.com/Sven-Mirana/skill-plugins/releases/download/litigation-visualization-2026.12.14/litigation-visualization-native-codex-claude-1.0.0-rc.5-macos-arm64.zip) |
| Windows x64 · rc.6 | [源码 ZIP](https://github.com/Sven-Mirana/skill-plugins/releases/download/litigation-visualization-2026.12.14/litigation-visualization-native-1.0.0-rc.6-github-source.zip) | [安装 ZIP](https://github.com/Sven-Mirana/skill-plugins/releases/download/litigation-visualization-2026.12.14/litigation-visualization-native-workbuddy-1.0.0-rc.6-windows-x64.zip) | — |

WorkBuddy 使用上表的安装 ZIP。Mac 上的 Claude Code 可使用下面的插件市场命令，或解压本机插件 ZIP。Codex 使用该 ZIP 内的本地市场清单。

```bash
claude plugin marketplace add Sven-Mirana/skill-plugins
claude plugin install litigation-visualization-native@sven-mirana-skill-plugins
```

[下载 DeepSeek Harness 插件](https://github.com/Sven-Mirana/deepseek-harness-plugins/releases/tag/dsh-litigation-visualization-2026.12.14) · [独立 Skill](https://github.com/Sven-Mirana/litigation-visualization-zh)

Mac 请使用 CPython 3.12，并下载[Mac 离线依赖 ZIP](https://github.com/Sven-Mirana/deepseek-harness-plugins/releases/download/dsh-litigation-visualization-2026.12.14/litigation-visualization-native-deps-macos-arm64-1.0.0-rc.1.zip)。在技能目录执行下面的命令，替换为实际依赖包路径。已有可用环境时可直接运行 doctor。

```bash
python3.12 -IB host/litviz_host.py setup --wheels "/path/to/litigation-visualization-native-deps-macos-arm64-1.0.0-rc.1.zip"
python3.12 -IB host/litviz_host.py doctor
```

Windows 10/11 x64 安装包自带 Python 和主依赖。执行案件出图可直接使用。只有把原有直租冻结 07 另存为 HTML 时才需要[Windows 直租 07 可选 HTML 依赖](https://github.com/Sven-Mirana/deepseek-harness-plugins/releases/download/dsh-litigation-visualization-2026.12.14/litigation-visualization-native-html-addon-1.0.0-rc.6-windows-x64.zip)。可在技能目录中用 PowerShell 执行以下命令。

```powershell
.\rt\python.exe -I -X utf8 -B .\host\litviz_host.py setup --with-html --wheels "D:\Downloads\litigation-visualization-native-html-addon-1.0.0-rc.6-windows-x64.zip"
```

执行案件的 PDF 或 PNG 导出需要本机浏览器。材料会由宿主按所选模型及设置处理。所有输出均供核对，律师作战板仅供团队内部使用。

两套插件在 macOS 上各通过 100 项执行案测试。Mac 安装包已用合成执行案复验初版和续版。Windows x64 包已在 Mac 上核对安装、注册和运行时文件，Windows 真机和 PowerPoint 显示待验证。

## Sublation 安装

Sublation 6.0 将技能治理和项目群聊放在同一入口。安装方法及平台要求见[插件说明](plugins/sublation/CLAUDE-CODE-PLUGIN.md)，方法与脚本见[独立 Skill](https://github.com/Sven-Mirana/sublation/releases/tag/v6.0.0)。

```bash
claude plugin marketplace add Sven-Mirana/skill-plugins
claude plugin install sublation@sven-mirana-skill-plugins
```

在 Claude Code 会话输入 `/sublation:sublation status` 查看用法，或用 `/sublation:sublation chat` 管理指定项目群聊。追偿权使用 DeepSeek Harness 原生安装包，其余项目的使用方式见各包说明。

融资租赁公开范围为普通直租纠纷。

## 许可证

本仓库自行编写的发布目录、仓库级清单和说明文档采用 [AGPL-3.0-only](LICENSE)。

`plugins/` 中的源码及 Releases 下载包各自适用随附的许可证和来源声明。六个项目的许可见 [版本清单](PACKAGES.json)，第三方依赖按各自随包许可分发。
