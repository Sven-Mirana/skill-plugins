# 诉讼可视化插件 · Mac 试跑版 1.0.0-rc.5

这是原插件 `litigation-visualization-native` 的同名更新。直租冻结 07 的出图和核验原样保留，逐字节不变。执行案件改走 r4 全流程：

1. 助手读你的材料，写成逐字核对的事实表。
2. 你核定关键项后冻结版本。
3. 按法官版、客户版、律师作战板三个受众选图出图。图上每个字都来自冻结的事实表。
4. 有新进展时出新版，列出与上一版的差异。

## 怎么试

想先看效果，就说「用诉讼可视化插件演示一遍执行案件」。助手会运行 `execution demo`，内置合成案走完全流程：两个版本、十二种图、三个受众、客户交付包和版本差异。

自选案件：指定案件目录，说一句「开始」。不用另签授权、不用先做脱敏副本、不用先跑演示，也不用把材料一份份交给助手。

1. 助手在案件目录旁另建工作区（不改案件目录里的文件），拟一个对外案名（印在每页页眉上，你可以改），在本机逐个登记、抽取材料：
   - DOCX、TXT、MD 自动抽文字；
   - PDF 和扫描件由助手在本机读出文字、整理成文字稿再登记。
2. 助手写好事实表、核对通过后，生成带编号的 `核定单.md`，只把确需你拿主意的记录集中列出。你确认哪些、退回哪些，直接说；助手只在你明确确认后才记账。
3. 冻结后，助手选图、出图、复核。按受众打交付包，例如“把客户版打包”。
4. 有新材料时说“有新进展”。助手会另起草稿、出新版，并告诉你每个受众看到的内容哪里变了。

## 注意

- 材料会经你所用宿主的模型服务处理；插件的命令本身不联网，文件只写在本机工作区里。
- 插件不联网，也不替你发送文件。
- 工作区里有原件副本和内部记录，不得整包外发。律师作战板只限内部使用。
- 所有产物都是审阅稿，外发前须律师审阅。

## Local plugin

The same skill runs inside each host. This folder carries the native Claude Code and Codex manifests; there are no hooks or background services. Requirements: Python 3.12 on Apple Silicon, plus the isolated environment created from the matching offline wheel archive (`setup --wheels …`) before the first run. PDF/PNG export needs a local Google Chrome. The bundled samples are fictional.
