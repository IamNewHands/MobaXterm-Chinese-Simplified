# 验证记录

环境：Windows、Python 3.13、pefile 2024.8.26、Capstone 5.0.9。

## 2026-12 追加：办公工具 MobaRTE（MobaTextEditor / MobaDiff 等）

目标文件是 MobaXterm 启动后解压到 `%TEMP%\Mxt266\mx86_64b\bin\MobaRTE.exe` 的独立程序（6,429,176 字节，x86 Delphi PE，21 个窗体、601 个显示属性，SHA-256 `528f7a53d5e963a361d1aaf1fffdd4e070d44e438a3c7196f944b6eabbfd95b5`），由「工具 → 办公工具」的 MobaTextEditor / MobaDiff、右键菜单 MobaFind、图片查看器 MobaPictureViewer、文件夹比较 MobaCompareFolders 共用。`MobaKeyGen.exe` 是 PuTTYgen 系 Win32 对话框程序（无 DFM），未汉化；`MobaBox.exe` 只含 Delphi 库字符串、无界面；Vim / ascii / Mathomatic / NEdit 属 Cygwin 第三方工具，不译。

- 清点：`audit.py` 读出 21 个窗体、601 个显示属性、0 个解析错误；`audit.py --runtime` 给出 3,469 条运行时 AnsiString 候选。
- 审阅计划：`resource_edits` 495 条 + `literal_edits` 44 条 + `pchar_edits` 24 条（`pointer_edits` 0 条，目标哈希绑定原版 MobaRTE.exe）。未译 106 条显示属性：分隔符 `-` 与空白、`Form1` / `FormBrowser` / `FormMobaRDP` 等设计期默认标题与控件名（`sBitBtn1`、`PanelALaConregregre`、`pnlCommands` 等）、`MobaDiff` / `MobaTextEditor` / `MobaPictureViewer` 产品名、`ANSI` / `UTF-16 LE` 等编码名、格式名与数值、示例 URL。
- 运行时字符串分两类：带 `-1` 引用计数的 Delphi AnsiString（44 条，确认框、只读与修改保存提示、结果计数、`Switch to dark/bright theme`、查找替换占位等）与无头的 NUL 结尾 PChar 常量（24 条，MobaDiff 的 `Sorry, the files do not exist.`、文件夹比较右键项、换行格式与编码说明、`Folder selection` 等）。PChar 支持新增在 `pe_resources.pchar_slot`，只做等长原位替换、保留相邻字节，引用操作数校验与 AnsiString 相同。`Identical` / `Different` / `Left only` / `Right only` 等被 `CompareStr` 比较的分类串未翻译（反汇编上下文可见比较调用）。译文按 CP936 计长，全部不超过原槽位。
- 构建：`apply_plan.py` 生成 `MobaRTE_zh.exe`（6,418,432 字节，SHA-256 `a13c46f2d3a45f1eea30293bcdde81bc1a1e411eb245b2d24fba941d539c52fd`），报告 `resource_edits=495, literal_edits=44, pchar_edits=24, pointer_edits=0`，校验“变化全部在计划内，其余非资源节字节与节布局一致”。
- 复核：对产物重跑 `audit.py`，601 个显示属性中 491 个含中文（`parse_errors=0`），剩余 110 条均为分隔符、空白、产品名、编码名、数值或示例 URL。27 项单元测试通过（新增 `pchar_slot` 两条）。
- 下发：`启动 MobaXterm.bat` 守护循环改为同时比较并替换 `MoTTY.exe` 与 `MobaRTE.exe`；两个目标一致并连续确认 3 次后自动退出，最长 120 秒。原版备份 `backup/MobaRTE_原版.exe` 的 SHA-256 与原版一致。批处理逻辑在隔离目录验证过“不同→复制→一致→退出”。
- 未做：逐窗口人工点击验收（本环境无法操控 GUI）。`MobaDiff` 的 `Left only` / `Right only` / `Identical` 等分类串与 `Dos` / `Unix` / `Mac` 下拉值按风险保留英文（可能参与比较或持久化）；MobaRTE 中无引用、无指针的证据不足常量未改。

## 2026-12 复现验证（26.6 迁移）

- `python -m unittest discover -s tests -v`：25 项测试通过，含新增的 `ProposeGuardTests`（纯数值/符号/算法名不可值匹配、句子与短词仍可译、模板识别、HelpKeyword 路径识别）与占位符误判用例（英文 `a literal % sign` 不再被当成 `%s` 占位符）。
- 用 24.3 原版 + 24.3 参考译版重建 24.3 汉化（`build/self243_final.exe`，2,539 条编辑，逐资源/非资源节校验通过），与真实译版逐属性比对：差异 11 处，其中 7 处是参考译版自身把数值改错（`12→15`、`96→115`、`144→75`、`16→20`、`32→17`），本次保留原值；其余为 4038 字符串表 1 处、作者署名 2 处、含 `%host` 模板的 Hint 1 处（按规则跳过）。修正前该差异为 34 处。
- 26.6 构建（`MobaXterm_Personal_26.6.exe`，SHA-256 `f1b14dcef1f207ad2ca722ff684ae74475cd4b3f02df7dbc979a38923469f2b1`，16,589,312 字节）：2,770 条资源编辑（2,681 条迁移 + 89 条补齐）；`apply_plan.py` 报告“All changes match the reviewed resource/string/pointer plan”；独立脚本复核 7 个非资源节字节不变、221 个资源 key 一致、113 个资源变化全部在计划内。
- 与 [wzsx150/MobaXterm_CN](https://github.com/wzsx150/MobaXterm_CN) 26.4 成品逐属性比对：其已译而我方未译的显示属性从 93 条降到 7 条；这 7 条按风险刻意保留英文——`MobaTextEditor`（2 处，托盘/菜单标题与启动器名匹配）、`MobaSSHTunnel`（窗口标题即产品名）、`WSL (native)/(localhost)`（主题标签，改名会破坏皮肤选择）、`<Filter packages>`、`<MobaTextEditor>`（占位符）。补齐的 89 条中 67 条与 wzsx 译文完全一致，22 条措辞不同但语义相同。
- 计划重跑可复现同一哈希；同一计划两次构建的差异只在含译文改动的 `TFORMSESSIONEDIT` 资源。
- 副本在独立目录启动 12 秒存活并正常退出；原版与汉化版的窗口枚举结果完全一致（主窗口不可见、`EnumChildWindows` 返回 0），说明该环境无法做窗口级验收，属环境限制。

## 2026-12 追加：EXEFILE 内嵌条目与代码段常量

在资源段汉化（`MobaXterm_Personal_26.6_zh.exe`）之上再构建一版 `MobaXterm_Personal_26.6_zh_exefile.exe`（16,587,776 字节，SHA-256 `839bc1c588400effee377f3ee2f6ec48e23cf5c31b977effdd1e131c9a96ceb9`）：

| 条目 | 改动 | 结果 |
| --- | --- | --- |
| `CHANGELOG` | 1,799 → 1,026 字节明文 | 26.6 更新日志全中文 |
| `SEPARAMS` | 26,151 → 25,126 字节明文 | 会话参数与子页标题全中文 |
| `TXTRES` | 65,737 → 50,020 字节（zip 内 `HtmlHelp1/2.txt`） | 帮助文本全中文 |
| 代码段常量 | 19 条字符集标签 | 「字体字符集」下拉全中文 |

构建方式：`exefile_entries.py` 按原始 LZMA 参数重打包 → `apply_exefile.py` 用 `UpdateResourceW` 重建资源目录 → `patch_code_strings.py` 原地改写代码段 AnsiString（refcount + 长度字段 + 内容，新串不得长于原串，尾部补 `\0`）→ 重算 PE 校验和。未列出的 EXEFILE 条目逐字节不变。

代码段证据（偏移基于 `MobaXterm_Personal_26.6_zh.exe`）：字符集标签表在文件偏移 `0x7e3744`，19 项、每项 8 字节 = `(字符串指针, 代码页号)`，代码页号依次 `0x00/0x01/0x02/0x80/0x81/0x86/0x88/0xff/0x82/0xb1/0xb2/0xa1/0xa2/0xa3/0xde/0xee/0xcc/0x4d/0xba`；字符串本体在 CODE 段 VA `0x8b9e38`（文件偏移 `0x4b9238`）。偏移只对该哈希有依据。

**实机验收**：用户在 Windows 上打开「设置 → 终端 → 默认终端字体设置」，截图确认「字体字符集」下拉 19 项显示为「ANSI (英语)」「DEFAULT (系统)」「GB2312 (简体中文)」「CHINESEBIG5 (繁体中文)」等；同一对话框的「终端字符集」下拉（`UTF-8 (Unicode)`）本就是中文。主界面、会话设置对话框、CygUtils 警告框、`MobaXterm 配置` 七个页签亦已逐页截图确认中文。

未改：`EXEFILE` 的 `LI` 条目（13 个授权文件与 EULA，法律文本保持原文）；二进制条目（`XW`、`MOBASE`、图标、皮肤、字体）不含界面文字。

## 已完成（2026-11 首次）

- Codex `skill-creator` 的 `quick_validate.py`：技能结构有效。
- 只读审计：64 个窗体、3,625 个候选显示属性、0 个 DFM 解析错误；运行时扫描识别到 18,120 个 ASCII AnsiString 槽位。
- Windows 真实 PE 副本集成检查：同时修改嵌套标题、字符串表项、已核对固定槽位和描述指针，构建与逐资源/非资源节核对通过；负例（错误原文、错误描述表元数据、错误引用）均在生成输出前被拒绝。

## 测试含义

纯测试使用合成 DFM、临时配置和临时路径，覆盖：嵌套标题/子页、事件保护、旧值检查、重复编辑、截断输入、固定槽位边界、哈希/输入输出保护、默认预览、节级备份、UTF-8/CP936/UTF-16 往返、配置注入/链式映射拒绝、重复执行和用户会话条目保留。

PE 集成输入与生成的程序、完整审计结果、译文计划只存在本机工作目录，不随仓库分发。

## 未完成或不代表

- 逐窗口 UI 验收由用户在本机完成并截图确认（主界面、会话设置、CygUtils 警告框、配置七个页签、终端字体对话框及其字符集下拉），未做自动化遍历；静态相等性检查仍不等于全界面汉化证明。
- 没有 SSH/RDP/SFTP 网络功能验收或第三方二进制安全审计。
- 未验证其他 MobaXterm 构建或架构。Python 3.10+ 是代码语法/依赖目标，本次实际运行的是 3.13。
