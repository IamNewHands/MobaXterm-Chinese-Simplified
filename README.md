<p align="center">
  <img src="assets/mxt_badge.svg" height="26">
  <img src="assets/chs_badge.svg" height="26">
</p>

<h1 align="center">MobaXterm 简体中文版</h1>

<p align="center">MobaXterm Home Edition (Portable) 的简体中文汉化，只改界面资源，不改程序逻辑。</p>

<p align="center">
  <a href="https://github.com/IamNewHands/MobaXterm-Chinese-Simplified/releases"><img src="https://img.shields.io/github/downloads/IamNewHands/MobaXterm-Chinese-Simplified/total"></a>
  <a href="https://github.com/IamNewHands/MobaXterm-Chinese-Simplified/stargazers"><img src="https://img.shields.io/github/stars/IamNewHands/MobaXterm-Chinese-Simplified"></a>
  <a href="https://github.com/IamNewHands/MobaXterm-Chinese-Simplified/issues"><img src="https://img.shields.io/github/issues/IamNewHands/MobaXterm-Chinese-Simplified"></a>
</p>

## 下载

按版本取目录里的 `MobaXterm_Personal_<版本>.exe`，直接替换官方原版同名文件即可。

| 版本 | 目录 | 状态 |
|---|---|---|
| 26.6 | [MobaXterm_Portable_v26.6](MobaXterm_Portable_v26.6) | 最新 |
| 26.6 完整版 | [MobaXterm_Portable_v26.6_full](MobaXterm_Portable_v26.6_full) | 含终端菜单与 MoTTY 设置窗口 |
| 24.3 | [MobaXterm_Portable_v24.3](MobaXterm_Portable_v24.3) | 可用 |
| 24.2 | [MobaXterm_Portable_v24.2](MobaXterm_Portable_v24.2) | 可用 |
| 23.0 | [MobaXterm_Portable_v23.0](MobaXterm_Portable_v23.0) | 可用 |
| 22.1 | [MobaXterm_Portable_v22.1](MobaXterm_Portable_v22.1) | 可用 |

官方原版从 [mobaxterm.mobatek.net](https://mobaxterm.mobatek.net/download-home-edition.html) 下载。插件（`CygUtils.plugin` 等）保持官方原样，无需替换。

需要终端窗口右键菜单和「更改当前终端设置」窗口也是中文，用上面的 **26.6 完整版**（见下文「26.6 完整版」）。其他目录只汉化了主程序。

单文件下载走 [Releases](https://github.com/IamNewHands/MobaXterm-Chinese-Simplified/releases/latest)，说明里附了文件大小与 SHA-256 供核对。汉化版**没有 Authenticode 签名**（改动资源段后 Mobatek 的签名失效，无私钥无法重签），首次运行会触发 SmartScreen 提示，属正常现象，见[常见问题](#常见问题)。

## 汉化范围

改的是 PE 资源段（`.rsrc`）、`EXEFILE` 内嵌条目，以及少量代码段里的 Delphi 字符串常量。

- 已汉化：主窗口、会话管理器、设置/定制器、各类会话编辑器、SSH/X11/端口转发/服务配置、提示与对话框。
- 已汉化（26.6 新增）：`EXEFILE` 里的更新日志（`CHANGELOG`）、会话参数表（`SEPARAMS`）、帮助文本（`TXTRES`）；「设置终端字体」里「字体字符集」下拉的 19 个字符集名（`ANSI (英语)`、`GB2312 (简体中文)` 等，属于代码段常量，不在资源里）。
- 未汉化：`EXEFILE` 里的 `LI` 授权文本与 EULA（法律文本，保持原文）、服务器下发的检查更新弹窗、首页少量运行时常量；终端内 MoTTY 输出见下文「26.6 完整版」。

26.6 现状：64 个窗体、3,625 个显示属性中 2,410 个为中文；剩余 1,215 条里 919 条含拉丁字母，绝大多数是品牌名、算法名、键名、占位符，少数是刻意保留英文的标识（如 `MobaTextEditor`、`WSL (native)`，理由见 [VALIDATION.md](VALIDATION.md)）。

### 26.6 完整版（终端菜单 + MoTTY 设置窗口 + 办公工具）

[MobaXterm_Portable_v26.6_full](MobaXterm_Portable_v26.6_full) 在 26.6 汉化的基础上，补上了程序运行时才生成的文字：

| 区域 | 条数 | 做法 |
| --- | ---: | --- |
| 终端窗口右键菜单（复制、复制全部、复制带格式文本 (RTF)、粘贴、查找、字体设置、终端显示、事件日志、更改当前终端设置…） | 36 条 | 钩子启动器 `MobaXterm_zh-CN.exe` 在菜单弹出时用 `SetMenuItemInfo` 替换显示文字，不改菜单 ID 与命令 |
| 「更改当前终端设置」的 MoTTY 配置窗口 | 490 条 `.rdata` 字符串 + 27 条对话框资源字符串 | 把解包出来的 `MoTTY.exe` 换成 `MoTTY_zh.exe`（等长原位替换，GBK / UTF-16） |
| 办公工具 MobaTextEditor / MobaDiff / MobaFind / MobaPictureViewer（`MobaRTE.exe`） | 495 条窗体显示属性 + 44 条 AnsiString + 24 条 PChar 常量 | 把解包出来的 `MobaRTE.exe` 换成 `MobaRTE_zh.exe`（DFM 资源编辑 + 等长 AnsiString 替换） |
| 主程序增量（相对上面 26.6 目录） | 94 条 | 会话树 / 共享会话树右键、SSH 隧道右键、宏树右键、资源管理器右键、Detach/Reattach 标签菜单、「设置 → 工具栏」的 36 个按钮名 |
| 启动脚本 | — | `启动 MobaXterm.bat`：关旧实例 → 启动钩子与主程序 → 每秒比较并替换被解包的原版 MoTTY 与 MobaRTE，两个都一致后自动退出（最多 120 秒） |

用法：双击 `启动 MobaXterm.bat`。**不要直接双击主 exe**，那样终端右键菜单仍是英文（钩子没有启动）。

仍未汉化：MoTTY 的调试日志、协议 / 算法 / 键位名（`AES-256-CTR`、`ChaCha20`、`SOCKS 5`、`Control-H`、`rxvt`、`Linux`、`VT400`、`ClearType`、`IPv4`…）等保留英文；终端菜单 36 条以外由程序动态拼接的文字不译。其他独立工具（`MobaKeyGen.exe`、`MobaBox.exe`，以及 Vim / ascii / Mathomatic / NEdit 等 Cygwin 第三方工具）未汉化，理由见 [MobaXterm_Portable_v26.6_full/README.md](MobaXterm_Portable_v26.6_full/README.md)。

## 使用提示

- 与官方原版**不要共用** `MobaXterm.ini`，混用会出现配置错乱。
- 译文严格保持 `%s`/`%d` 的顺序与个数；界面里出现半角标点是原样保留。
- 汉化版与官方版可以并存，放在不同目录即可。

## 汉化技能

[skills/mobaxterm-localize-zh](skills/mobaxterm-localize-zh) 是本仓库使用的可复用技能：只读盘点窗体文字 → 对照原版/译版生成待审阅计划 → 在哈希匹配的副本上构建并逐资源校验。

```powershell
$s = '.\skills\mobaxterm-localize-zh\scripts'
python "$s\audit.py" --exe '.\MobaXterm_Portable_v26.6\MobaXterm_Personal_26.6.exe' --out '.\audit.json'
python "$s\propose_resources.py" --target '.\26.6原版.exe' --reference-original '.\24.3原版.exe' --reference-translated '.\24.3汉化.exe' --out '.\draft.json'
```

技能不内置译文、不自动安装：计划必须人工复核并置 `reviewed: true` 才能构建。流程细节见 [SKILL.md](skills/mobaxterm-localize-zh/SKILL.md)。

### EXEFILE 与代码段常量

`.rsrc` 之外的两类文字由三个独立脚本处理：

```bash
# 1. 列出 / 取出 / 回填 EXEFILE 条目（LZMA 或明文，保持原始压缩参数）
python skills/mobaxterm-localize-zh/scripts/exefile_entries.py list    MobaXterm_Personal_26.6.exe
python skills/mobaxterm-localize-zh/scripts/exefile_entries.py extract MobaXterm_Personal_26.6.exe CHANGELOG changelog.txt
python skills/mobaxterm-localize-zh/scripts/exefile_entries.py pack    MobaXterm_Personal_26.6.exe CHANGELOG changelog.txt changelog.bin

# 2. 用 UpdateResourceW 重建资源目录，未列出的条目逐字节不变
python skills/mobaxterm-localize-zh/scripts/apply_exefile.py src.exe out.exe CHANGELOG=changelog.bin

# 3. 改写代码段里的 Delphi AnsiString 常量（新串不得长于原串）
python skills/mobaxterm-localize-zh/scripts/patch_code_strings.py out.exe
```

`patch_code_strings.py` 内置 26.6 的字符集标签表，也可传 `pairs.json`（`[{"old": "...", "new": "..."}]`）改其他常量。三个脚本都会重算 PE 校验和。

## 验证

构建与校验记录见 [VALIDATION.md](VALIDATION.md)：非资源节字节不变、资源 key 集合一致、每条改动都落在计划内、同一计划可复现同一哈希。25 项单元测试：

```bash
python -m unittest discover -s tests
```

## 常见问题

### 运行时 Windows SmartScreen 提示"Windows 已保护你的电脑"

正常现象，不是文件被篡改。汉化改动了 PE 资源段和少量代码段字节，Mobatek 的 Authenticode 签名摘要因此失效，汉化版是**未签名**的；没有 Mobatek 私钥无法重新签名。SmartScreen 对"未签名 + 新文件 + 下载来源"就会拦。

处理方式（按代价排序）：

1. 点「更多信息」→「仍要运行」，只需一次。
2. 下载后自行核对 SHA-256（见各 Release 说明），一致即可确认文件完整。
3. 不建议自签证书：签名状态会变成有效，但发布者仍显示"未知"，SmartScreen 大概率照样提示。

### 提示 "Your CygUtils64 plugin seems to be altered"

这是 MobaXterm 自身的插件完整性校验，与汉化无关。

原版 exe 内嵌一张 **19 条 SHA-256 白名单**（文件偏移 `0x6acf74`，每条 64 位十六进制 + 12 字节头），命中即判定为正品；对不上就弹窗问是否下载官方插件。汉化没有改动这张表——三个 exe（原版 / 汉化 / 发布件）在 `0x6ad220` 与 `0x6ad4cc` 处的两条记录完全一致。

官方插件哈希（26.6 对应版本）：

| 文件 | 大小 | SHA-256 |
|---|---|---|
| `CygUtils.plugin`（32 位，3.92） | 19,529,086 | `65c17f095ecbbab4c8015e24aa02bc7de1c098704aec3d8b4b7ec81b28a56602` |
| `CygUtils64.plugin`（64 位，2.44） | 13,234,881 | `4750dc32ba3372fa7f4b8ca38583f98d9d0477d9b0686966fee40aa181bff915` |

弹窗说明当前目录里的插件不是这两个版本（多为旧版残留，或程序自行下载覆盖过）。核对：

```bash
sha256sum CygUtils64.plugin
sha256sum CygUtils.plugin
```

对不上就用官方插件替换。确实不想看到提示，可在快捷方式目标后加启动参数 `-nocygutilscheck`。

## 声明

1. 只修改界面文字资源，不修改软件功能，不提供注册或破解。
2. 本项目非盈利，仅供汉化技术研究；侵权请联系删除。
3. MobaXterm 版权归 [Mobatek](https://mobaxterm.mobatek.net/) 所有；译文部分的技术路线参考了 [RipplePiam/MobaXterm-Chinese-Simplified](https://github.com/RipplePiam/MobaXterm-Chinese-Simplified)。
4. 脚本与文档以 MIT 发布，第三方软件与译文权利不在授权范围内，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
