# 来源与第三方内容

本仓库包含本次整理编写的技能说明、审查辅助脚本和合成测试。MIT 许可仅适用于这些内容，不授予第三方软件及译文的权利。

## MobaXterm / Mobatek

- [官方网站](https://mobaxterm.mobatek.net/)
- [官方文档](https://mobaxterm.mobatek.net/documentation.html)
- [官方插件说明](https://mobaxterm.mobatek.net/plugins.html)

MobaXterm 是第三方软件，许可、授权限制和商标权由其权利人决定。本仓库不包含它的可执行文件、插件、安装包、许可证或运行时目录，不提供注册或授权绕过。

## 参考汉化项目

- [RipplePiam/MobaXterm-Chinese-Simplified](https://github.com/RipplePiam/MobaXterm-Chinese-Simplified)
- 本次参考快照：`c06eda2e1afe25a99c9d38d807b64701c4f0fc74`

该项目为本次技术路线提供参考。其成品程序和完整提取译文未包含在本仓库中。本次参考快照未提供可据以认定本仓库获得再分发权的明确开源许可，因此没有将其内容视作 MIT 或其他许可内容直接打包。使用者自行取得参考文件后生成的计划，也应另行核对授权，不应因为工具可以提取就公开上传。

## 终端菜单钩子启动器

- [451909626/mobaxterm-zh-cn](https://github.com/451909626/mobaxterm-zh-cn)（MIT）
- `MobaXterm_Portable_v26.6_full/MobaXterm_zh-CN.exe` 是该项目的 v26.6 启动器原样文件（未改动）。它在终端菜单弹出时用 `SetMenuItemInfo` 替换 36 条显示文字（对应 `launcher/MenuLauncher.cs` 的 `Labels` 表），不改菜单 ID、状态与命令。

## Python 依赖

- [pefile](https://github.com/erocarrera/pefile)：MIT，见其项目许可。
- [Capstone](https://github.com/capstone-engine/capstone)：见其项目许可与通知。

依赖通过 `requirements.txt` 安装，不随仓库复制第三方代码或已安装依赖目录。它们的许可由各自项目维护。
