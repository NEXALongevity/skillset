# 同名院区的档案响应未通过核验 · Unverified campus response

> 虚构病例 / Fictional case · 模拟目录数据 / Synthetic directory data · 2026-12-30

## 输入 · Input

已从同名机构中选定一个公开 ID。模拟 `tools/list` 和用户授权均允许查档案。
One public ID was selected from similarly named campuses. The mock schema and user permit profile lookup.

```json
{"catalog":"med123","hospital_id":"demo-E01","locale":"zh"}
```

测试条件为上游返回重复 ID，工具拒绝整次响应，未交付原始记录。
Test condition only. Duplicate upstream IDs cause the tool to reject the response without returning records.

## 输出 · Output

Med123 暂不可用或响应无法核实，本次无法生成档案。没有返回可引用的记录或核实日期。
Med123 is unavailable or the response could not be verified. No profile, source records or dates were returned.
