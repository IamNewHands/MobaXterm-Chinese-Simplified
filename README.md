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

改的是 PE 资源段（`.rsrc`）：Delphi/VCL 窗体属性（`Caption`、`Hint`、`Text`、列表项）与字符串表。

- 已汉化：主窗口、会话管理器、设置/定制器、各类会话编辑器、SSH/X11/端口转发/服务配置、提示与对话框。
- 未汉化：程序运行时拼接的字面量、`EXEFILE` 内嵌的更新日志与帮助文档、终端内 MoTTY 输出、服务器下发的检查更新弹窗。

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
