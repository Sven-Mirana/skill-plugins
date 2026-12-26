# Sublation 6.0 · Claude Code 插件

本包把技能治理和项目群聊放在同一个显式入口。插件版本为 `6.0.0-claude-code.1`，随包方法与脚本来自 [Sublation v6.0.0](https://github.com/Sven-Mirana/sublation/releases/tag/v6.0.0)，采用 MIT 许可。使用插件无需另装同名 Skill。

## 安装与更新

在支持插件市场的 Claude Code 环境中执行以下命令。运行脚本需要 Python 3.10 或更高版本，建议使用 3.12。

```bash
claude plugin marketplace add Sven-Mirana/skill-plugins
claude plugin install sublation@sven-mirana-skill-plugins
```

从该市场安装过旧版的用户可直接更新。

```bash
claude plugin marketplace update sven-mirana-skill-plugins
claude plugin update sublation@sven-mirana-skill-plugins
claude plugin details sublation@sven-mirana-skill-plugins
```

如果下载的是插件源码 ZIP，请解压并将其中的 `sublation` 目录作为独立本地市场安装。两种安装方式选一种，避免重复注册。采用本地市场时请保留解压目录。

```bash
claude plugin marketplace add "/path/to/sublation"
claude plugin install sublation@sublation
```

安装后新开会话，或执行 `/reload-plugins`。安装或更新不会自动启动群聊，也不会改写已有项目的群数据。

## 使用

在 Claude Code 会话中输入以下命令，按需替换路径和说明。

| 命令 | 用途 |
| --- | --- |
| `/sublation:sublation status` | 查看用法，不扫描技能目录 |
| `/sublation:sublation selfcheck` | 核对随包文件 |
| `/sublation:sublation chat 查看指定项目的群聊状态` | 选择项目，查看原群 |
| `/sublation:sublation chat 为指定项目新建四方群，成员为用户、Codex、Claude、反重力` | 建立项目群，先确认权责分工 |
| `/sublation:sublation chat 恢复指定项目的原群` | 保留既有分工，检查新版首页和本群上下文 |
| `/sublation:sublation observe <技能目录> <现象>` | 记录证据 |
| `/sublation:sublation candidate <技能目录>` | 生成隔离候选 |
| `/sublation:sublation review <候选目录>` | 核查范围、证据与风险 |
| `/sublation:sublation brief <候选目录>` | 汇总复核意见供用户决定 |

群聊流程详见[项目群聊指南](references/four-party-chat.md)。群数据保存在项目的 `.four-party-chat/`。已有的 `.sublation-panel/` 仍可单独使用，两处不会自动同步。更新旧群前先检查项目、备份和定制文件，保留原始记录。不要在别人提供的未经核对的项目中直接启动服务。

群记录、席位名称和消息里的批准码均不能授权晋升。新建群或重新分工时，先请用户在宿主对话确认职责。咨询只在用户明确选中席位并提交时启动，相关客户端需要单独安装和登录。启用「附本群上下文」会把近期本群公开发言交给所选服务，发送前检查预览并确认，涉及敏感材料时取消勾选。不要发送案件隐私、凭据或未经授权的内容。

项目群聊适用于 macOS 和具有相应 POSIX 能力的 Linux 环境。完整批处理依赖 macOS 的 `sandbox-exec`。不支持原生 Windows 群聊。插件不会自动注册钩子、后台任务或实时路由。维护者使用的发布脚本不属于插件操作流程，请勿从插件内运行。

## 本地验证

在解压后的插件根目录中运行以下命令。前三条用于检查安装清单和内置源码。插件测试在临时目录使用合成输入，最后一条查看群聊命令帮助。

```bash
claude plugin validate . --strict
shasum -a 256 --check GITHUB-SHA256SUMS.txt
shasum -a 256 --check CLAUDE-CODE-PLUGIN-SHA256SUMS.txt
python3 -B -m unittest discover -s tests/claude_code_plugin -p 'test_*.py'
python3 -B scripts/fourchat.py --help
```

运行完整方法测试所需的额外依赖及平台限制见 [README](README.md)。若需卸载，请按安装来源执行 `claude plugin uninstall sublation@sven-mirana-skill-plugins` 或 `claude plugin uninstall sublation@sublation`。卸载插件后项目内群数据仍保留。
