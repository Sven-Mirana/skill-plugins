# 第三方与来源声明（litigation-visualization-native 1.0.0-rc.5）

## 1.0.0-rc.5 变更

- 修 rc.4 独立验收退回的四项：核定只认本草稿最新一张编号核定单，退回、收回退回后要重新出单；交付旧版本时文件清单只取那一版冻结件的案名，清单也查第三人名称；续版差异按读者能看到的文字比；另加律师作战板覆盖检查。改动都在 `host/execution/`、`references/execution/` 和 SKILL.md，本项目作者实现，按 GPL-3.0-only 提供；引擎、运行依赖与伴包不变。样例均为合成数据。

## 1.0.0-rc.4 变更

- 执行案件改走 r4 全流程：`host/execution/` 重写（run_exec、wsutil、textract、extra、demo），去掉 rc.3 的核对表与只出时间线的模块；引擎 `engine/lv4` 升到 0.3.0，来源提交记在 `engine/ENGINE-SOURCE.json`；新增模型用参考 `references/execution/`（含脱敏的执行主线 stages.json、已核法条原文、合成样例）。全部为本项目作者实现，按 GPL-3.0-only 提供；借鉴的第三方思路与 MIT 许可全文仍见 `skills/litigation-visualization-native/host/execution/THIRD-PARTY-NOTICES.md`。样例均为合成数据。

## 1.0.0-rc.3 新增

- 执行案件模块 `skills/litigation-visualization-native/host/execution/**`（含 `engine/lv4`、合成样例 `samples/`、合成测试夹具）：本项目作者实现，作为同一插件组成部分按 GPL-3.0-only 提供；其借鉴的第三方思路与 MIT 许可全文见 `skills/litigation-visualization-native/host/execution/THIRD-PARTY-NOTICES.md`。样例与夹具均为合成数据。
- 运行依赖与离线依赖伴包、`DEPS-LOCK.macos-arm64.json` 与 rc.2 相同，未新增依赖。

## 本插件程序

- 领域引擎 `skills/litigation-visualization-native/package/**`、`references/**`：来自 `2026.10.12-r3-real-case-gpl3`（生产面 24 文件逐字节，surface `080414a68816f7600e69161091300c339864696fc515ea072be52a8fa038eb24`），GPL-3.0-only，权利人声明见 `package/AUTHOR.json`、`package/LICENSE-PROVENANCE.json`、`package/NOTICE`；历史 MIT 通知见 `LICENSES/MIT.txt`。
- 新增宿主层（`host/litviz_host.py`、`vis_bridge.py`、`vis_check.py`、`r8_precheck.py`、锁/钉值 JSON、SKILL.md、WB/DSH 外壳）：本项目作者实现，作为同一插件组成部分按 GPL-3.0-only 提供。
- WB 头像 `avatars/expert.png`：沿用同作者普通直租插件 rc.10 的同一图片（字节相同），随插件使用。
- 对外分发的逐实体权利证明仍为 HOLD（见 LICENSE-PROVENANCE）；上述记录按历史版本保留。本次公开候选包仅供软件使用与复核，未包含真实案卷。

## macOS 离线依赖包（各依赖保留原许可）

| 包 | 版本 | wheel | 元数据许可 | 许可原件（伴包 licenses/ 下） |
| --- | --- | --- | --- | --- |
| python-pptx | 1.0.2 | python_pptx-1.0.2-py3-none-any.whl | License: MIT; Classifier: License :: OSI Approved :: MIT License | 1 件 |
| Pillow | 12.2.0 | pillow-12.2.0-cp312-cp312-macosx_11_0_arm64.whl | License-Expression: MIT-CMU | 1 件 |
| lxml | 6.1.1 | lxml-6.1.1-cp312-cp312-macosx_10_13_universal2.whl | License: BSD-3-Clause | 2 件 |
| XlsxWriter | 3.2.9 | xlsxwriter-3.2.9-py3-none-any.whl | License: BSD-2-Clause; Classifier: License :: OSI Approved :: BSD License | 1 件 |
| typing-extensions | 4.15.0 | typing_extensions-4.15.0-py3-none-any.whl | License-Expression: PSF-2.0 | 1 件 |
| jsonschema | 4.26.0 | jsonschema-4.26.0-py3-none-any.whl | License-Expression: MIT | 1 件 |
| attrs | 26.1.0 | attrs-26.1.0-py3-none-any.whl | License-Expression: MIT | 1 件 |
| jsonschema-specifications | 2025.9.1 | jsonschema_specifications-2025.9.1-py3-none-any.whl | License-Expression: MIT | 1 件 |
| referencing | 0.37.0 | referencing-0.37.0-py3-none-any.whl | License-Expression: MIT | 1 件 |
| rpds-py | 0.30.0 | rpds_py-0.30.0-cp312-cp312-macosx_11_0_arm64.whl | License-Expression: MIT | 1 件 |
| playwright | 1.59.0 | playwright-1.59.0-py3-none-macosx_11_0_arm64.whl | License-Expression: Apache-2.0 | 5 件 |
| pyee | 13.0.1 | pyee-13.0.1-py3-none-any.whl | License: MIT; Classifier: License :: OSI Approved :: MIT License | 1 件 |
| greenlet | 3.5.1 | greenlet-3.5.1-cp312-cp312-macosx_11_0_universal2.whl | License-Expression: MIT AND PSF-2.0 | 2 件 |

- Pillow、lxml wheel 内含原生库，其各自通知以伴包 licenses/ 下的原件为准；playwright wheel 内含 Node 驱动及 ThirdPartyNotices。
- Chrome/Chromium 为宿主自带软件，本插件不分发、不自动下载。
- 字体不内嵌；PPTX 写入字体名，渲染由打开它的软件决定。

## 历史 MIT 发行归属

母包 T4 构建器来自本项目 v2026.07.28 MIT 发行，原版权为 Copyright (c) 2026 李时瑀律师。原 MIT 许可全文见 `skills/litigation-visualization-native/package/LICENSES/MIT.txt`。当前发行中的修改与合并版本按 GPL-3.0-only 分发。
