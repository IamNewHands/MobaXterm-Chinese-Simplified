# MobaXterm 26.6 完整汉化版（终端菜单 + MoTTY 设置窗口 + 办公工具 MobaTextEditor/MobaDiff）

在 [MobaXterm_Portable_v26.6](../MobaXterm_Portable_v26.6) 主汉化的基础上，补上终端窗口里由程序运行时生成的文字，以及「工具 → 办公工具」里 MobaTextEditor / MobaDiff 等（同一个 `MobaRTE.exe`）的界面。

## 目录里的文件

| 文件 | 大小 | SHA-256 | 说明 |
| --- | ---: | --- | --- |
| `启动 MobaXterm.bat` | 3,792 | `418074139abbeaff3915796a1b09cd1f0a5dc97334c8da68d00ef5554e6c6246` | 唯一入口，双击启动 |
| `MobaXterm_Personal_26.6_zh_exefile.exe` | 16,587,776 | `d2e0d335a52ad631ee0ebb0dcd0026bb49f9e5a860490572f8d020b1aa5885ff` | 汉化主程序（比主目录 26.6 多 94 条终端相关文字） |
| `MoTTY_zh.exe` | 3,381,752 | `3fe9ab95823d0880d001ce02e389294990ced1bd5719d4bf1f451580942e2d21` | 汉化的 MoTTY（「更改当前终端设置」的配置窗口） |
| `MobaRTE_zh.exe` | 6,418,432 | `a13c46f2d3a45f1eea30293bcdde81bc1a1e411eb245b2d24fba941d539c52fd` | 汉化的 MobaRTE（MobaTextEditor / MobaDiff / MobaFind / MobaPictureViewer） |
| `MobaXterm_zh-CN.exe` | 51,200 | `d64ba74fc5b338edc74e5e45ef3b2b401706ece22acf02157350120e52c42246` | 终端右键菜单钩子启动器（上游原样） |

插件 `CygUtils.plugin` / `CygUtils64.plugin` 用官方原版即可：从 [MobaXterm_Portable_v26.6](../MobaXterm_Portable_v26.6) 复制，或到官网下载。

## 用法

1. 双击 `启动 MobaXterm.bat`。
2. 脚本依次做：关闭正在运行的 MobaXterm → 用 `MobaXterm_zh-CN.exe` 钩子启动主程序 → 等 MobaXterm 把原版 MoTTY / MobaRTE 解压到 `%TEMP%\Mxt266\mx86_64b\bin\` 之后分别替换成 `MoTTY_zh.exe` / `MobaRTE_zh.exe`（每秒比较一次，两个文件都一致并确认 3 次后自动关闭，最多等 120 秒）。
3. 以后都从这个 bat 启动。直接双击主 exe 也能用，但终端右键菜单会是英文。

## 汉化范围（相对 MobaXterm_Portable_v26.6 多出来的部分）

| 区域 | 条数 | 做法 |
| --- | ---: | --- |
| 终端窗口右键菜单（复制、复制全部、复制带格式文本 (RTF)、粘贴、查找、字体设置、终端显示、事件日志、更改当前终端设置… ） | 36 条 | `MobaXterm_zh-CN.exe` 在菜单弹出时用 `SetMenuItemInfo(MIIM_STRING)` 只换显示文字 |
| 「更改当前终端设置」的 MoTTY 配置窗口 | 490 条 `.rdata` 字符串 + 27 条对话框资源字符串 | `MoTTY_zh.exe`（等长原位替换：GBK / UTF-16，空格补齐） |
| 办公工具 MobaTextEditor / MobaDiff / MobaFind / MobaPictureViewer（`MobaRTE.exe`） | 495 条窗体显示属性（21 个窗体，601 个候选中实译 495）+ 44 条 AnsiString + 24 条 PChar 常量 | `MobaRTE_zh.exe`（DFM 资源编辑 + 等长代码段字符串，见 VALIDATION.md） |
| 主程序：会话树、共享会话树右键菜单 | 33 条 | 代码段字符串（GBK，等长） |
| 主程序：SSH 隧道右键 | 5 条 | 同上 |
| 主程序：宏树右键 | 8 条 | 同上 |
| 主程序：资源管理器右键（在此打开 MobaXterm 终端 等） | 4 条 | 同上 |
| 主程序：持久化 slash 文件夹右键 | 4 条 | 同上 |
| 主程序：Detach / Reattach 等终端标签菜单 | 4 条 | 同上 |
| 主程序：「设置 → 工具栏」的按钮名（两个列表） | 36 条 | 同上 |
| **主程序合计** | **94 条** | |

主目录里原有的 26.6 汉化（窗体资源 2,410 / 3,625 个显示属性、`EXEFILE` 的 CHANGELOG / SEPARAMS / TXTRES、字体字符集 19 条）同样包含在这份主程序里。

## 仍未汉化（保留原文）

- MoTTY 的调试日志、协议 / 算法 / 键位名：`AES-256-CTR`、`ChaCha20`、`SOCKS 5`、`HTTP CONNECT`、`Control-H`、`rxvt`、`Linux`、`Xterm R6`、`VT400`、`VT100+`、`SCO`、`NetHack`、`ClearType`、`IPv4` / `IPv6`、`ITS`、`WAITS` 等。
- 终端右键菜单 36 条以外、由程序动态拼接的字符串（会话名、路径等）。
- 与主 README 一致：`EXEFILE` 里的 `LI` 授权文本与 EULA（法律文本）、服务器下发的检查更新弹窗、首页少量运行时常量保持原文。
- 其他独立工具未汉化：`MobaKeyGen.exe`（PuTTYgen 系，Win32 对话框资源，非 Delphi DFM）、`MobaBox.exe`（只含 Delphi 库字符串，无界面）、以及 Vim / ascii / Mathomatic / NEdit 等 Cygwin 第三方工具。`MobaRTE_zh.exe` 里 `MobaDiff`、`MobaTextEditor` 等产品名与 `ANSI` / `UTF-16 LE` 之类编码名保留英文。

## 校验

- 主程序：16,587,776 字节，与仓库 26.6 主程序同大小；只做等长字符串替换（GBK），PE 头不变。
- MoTTY：3,381,752 字节，与官方原版同大小；只替换 `.rdata` 字符串与对话框资源里的 UTF-16 字符串（空格补齐到原长度，不改模板结构），PE 头不变。
- MobaRTE：6,418,432 字节（原版 6,429,176，缩小来自 DFM 字符串变短）；原版 SHA-256 `528f7a53d5e963a361d1aaf1fffdd4e070d44e438a3c7196f944b6eabbfd95b5`（用户本机 `%TEMP%\Mxt266\mx86_64b\bin\MobaRTE.exe`）。`apply_plan.py` 校验：仅计划内 495 条资源属性 + 44 条 AnsiString 变化，其余非资源节字节与节布局一致。
- 菜单钩子：51,200 字节，上游原样文件（未改动）。
- 启动脚本：纯文本 bat，只调用 `taskkill` / `copy` / `fc` / `reg` / `tasklist` / `ping`。

## 声明

只改界面文字，不修改程序功能、授权或校验逻辑。MoTTY 基于 PuTTY 0.85（MIT）；MobaXterm 版权归 Mobatek 所有；终端菜单钩子来自 [451909626/mobaxterm-zh-cn](https://github.com/451909626/mobaxterm-zh-cn)（MIT），见仓库 [THIRD_PARTY_NOTICES.md](../THIRD_PARTY_NOTICES.md)。
