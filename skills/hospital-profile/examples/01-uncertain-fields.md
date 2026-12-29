# 档案缺少服务信息 · Missing service details

> 虚构病例 / Fictional case · 模拟目录数据 / Synthetic directory data · 2026-12-30

## 输入 · Input

已选择示例海湾医院，能否用英语接待？Does the selected Example Bay Hospital offer English intake?

模拟 `tools/list` 支持 Med123 和 `hospital_id`，用户已授权。选中结果的公开 ID 为 `demo-B01`。
The mock schema supports authorized profile lookup. The selected result supplied the fictional ID `demo-B01`.

```json
{"catalog":"med123","hospital_id":"demo-B01","locale":"en"}
```

## 输出 · Output

模拟 Med123 · `as_of=2026-12-30` · `truncated=false` · 1 条 / One match

示例海湾医院，示例市。Example Bay Hospital, Example City.

- 公开 ID / Public ID · `demo-B01`
- 专科标签 / Directions · `tcm` · 其他专长未列明 / No further strengths listed
- 来源 / Source · https://example.org/mock/B01
- 核实 / Verified 2026-11-18 · 有效至 / Valid until 2027-03-01
- 数据可信度 / Confidence `high` · 时效 / Freshness `current`

目录未提供接待语言。请向院方确认是否提供英语服务及是否需要自行安排口译。
The listing does not specify languages. Ask the hospital about English intake and interpreter arrangements.

受控目录，仅供本次查询，不得批量使用或再分发。以官方与执业医生意见为准。
Controlled directory. No bulk use or redistribution. Information only. Verify with the official source.
