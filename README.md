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
| 24.3 | [MobaXterm_Portable_v24.3](MobaXterm_Portable_v24.3) | 可用 |
| 24.2 | [MobaXterm_Portable_v24.2](MobaXterm_Portable_v24.2) | 可用 |
| 23.0 | [MobaXterm_Portable_v23.0](MobaXterm_Portable_v23.0) | 可用 |
| 22.1 | [MobaXterm_Portable_v22.1](MobaXterm_Portable_v22.1) | 可用 |

官方原版从 [mobaxterm.mobatek.net](https://mobaxterm.mobatek.net/download-home-edition.html) 下载。插件（`CygUtils.plugin` 等）保持官方原样，无需替换。

## 汉化范围

改的是 PE 资源段（`.rsrc`）、`EXEFILE` 内嵌条目，以及少量代码段里的 Delphi 字符串常量。

- 已汉化：主窗口、会话管理器、设置/定制器、各类会话编辑器、SSH/X11/端口转发/服务配置、提示与对话框。
- 已汉化（26.6 新增）：`EXEFILE` 里的更新日志（`CHANGELOG`）、会话参数表（`SEPARAMS`）、帮助文本（`TXTRES`）；「设置终端字体」里「字体字符集」下拉的 19 个字符集名（`ANSI (英语)`、`GB2312 (简体中文)` 等，属于代码段常量，不在资源里）。
- 未汉化：`EXEFILE` 里的 `LI` 授权文本与 EULA（法律文本，保持原文）、终端内 MoTTY 输出、服务器下发的检查更新弹窗、首页少量运行时常量。

26.6 现状：64 个窗体、3,625 个显示属性中 2,410 个为中文；剩余 1,215 条里 919 条含拉丁字母，绝大多数是品牌名、算法名、键名、占位符，少数是刻意保留英文的标识（如 `MobaTextEditor`、`WSL (native)`，理由见 [VALIDATION.md](VALIDATION.md)）。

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

## 声明

1. 只修改界面文字资源，不修改软件功能，不提供注册或破解。
2. 本项目非盈利，仅供汉化技术研究；侵权请联系删除。
3. MobaXterm 版权归 [Mobatek](https://mobaxterm.mobatek.net/) 所有；译文部分的技术路线参考了 [RipplePiam/MobaXterm-Chinese-Simplified](https://github.com/RipplePiam/MobaXterm-Chinese-Simplified)。
4. 脚本与文档以 MIT 发布，第三方软件与译文权利不在授权范围内，详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
