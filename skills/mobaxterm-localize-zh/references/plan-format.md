# 审阅计划格式（schema 1）

`apply_plan.py` 仅构建独立副本。它不会安装，也不会结束程序。`reviewed: true` 表示调用方已核对业务含义，不代表权限、许可证或安全审计结论。

```json
{
  "schema": 1,
  "reviewed": false,
  "target_sha256": "0000000000000000000000000000000000000000000000000000000000000000",
  "ansi_encoding": "cp936",
  "resource_edits": [],
  "literal_edits": [],
  "pointer_edits": []
}
```

零哈希只是格式示例，不能用于构建。使用真实目标的完整 SHA-256；目标和输出必须不同，输出默认不得已存在。

## 资源编辑

Delphi 字段按资源和路径匹配；资源语言号不可猜成中文语言号，应保持原资源的身份。

```json
{
  "type": 10,
  "name": "TFORMPARAMS",
  "language": 0,
  "path": ["FormParams", "PC36", "Example", "BoundLabel.Caption"],
  "old": "Available buttons:",
  "new": "可用按钮："
}
```

路径是说明示例，需从本机审计结果取得真实路径。`type=6` 的字符串表使用块内 `index`（0–15）代替 `path`。不支持通过此入口修改事件/标识类型、任意二进制资源或控件布局。

## 已审查的运行时 AnsiString

```json
{
  "offset": "0x612ba4",
  "old": "Start local terminal",
  "new": "启动本地终端",
  "encoding": "cp936",
  "references": [{"offset": "0x612487", "kind": "immediate"}]
}
```

该例来自参考案例的特定原版，只有它的完整哈希匹配后才有意义。`offset` 为源文件 raw offset，`references.offset` 指向原文件中的四字节 VA 操作数或数据指针。经过人工反汇编确认后才能将审计输出的 `candidate-immediate` 改为计划的 `immediate`。

脚本验证旧 AnsiString 的 `-1` 引用计数、字节长度、内容、结束符、引用值与编码长度。新字节不能超过原槽位；不接受重叠改动。此检查仍不证明某个常量没有其他业务用途，需要审阅全部引用。

## 描述表指针和只读资源池

```json
{
  "slot_offset": "0x7e3ba0",
  "old_pointer": "0x90fc44",
  "old": "Session",
  "new": "会话",
  "following_hex": "4400000000000000"
}
```

`slot_offset` 为源文件描述表中指针字段的 raw offset，`old_pointer` 是预期 VA。`following_hex` 可用于检查其后的图标/默认索引等元数据。工具将中文 AnsiString 写入新增 RCDATA `CODEX_ZH_TEXT`，再更新指定数据指针，允许译文比旧槽位长。

图标、按钮编号、默认顺序和相邻字段不在计划中就不得变化。已有同名资源时拒绝覆盖。资源池地址按最终 PE 资源 RVA 计算，不硬编码猜测地址。

## 验证结果

成功报告包含源/输出哈希、各类编辑数，以及 `installed=false`、`launched=false`。验证会比较每个未改资源和非资源节字节，只放行明确计划内的字符串/长度/指针。PE 的证书、校验和等头部字段可能被 Windows 资源更新 API 调整；签名需另行检查。

计划和报告可能包含第三方译文或产品文字，默认放在 `private/`、`reports/`，不要随技能公开提交。
