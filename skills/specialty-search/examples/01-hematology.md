# 血液学目录过期记录 · Expired hematology entry

> 虚构病例 / Fictional case · 模拟目录数据 / Synthetic directory data · 2026-12-30

## 输入 · Input

示例市有哪些血液学目录记录？Which Example City hospitals are listed for hematology?

模拟 `tools/list` 支持该目录和方向，用户已授权。The mock schema and user authorization allow this search.

```json
{"catalog":"med123","direction":"hematology","city":"示例市","locale":"zh","limit":3}
```

## 输出 · Output

模拟 Med123 · `as_of=2026-12-30` · `truncated=false` · 1 条历史线索 / One historical lead

示例松林医院，示例市，原目录标签为血液学。Example Pine Hospital, Example City, previously tagged `hematology`.

- 公开 ID / Public ID · `demo-P01`
- 来源 / Source · https://example.org/mock/P01
- 核实 / Verified 2026-01-01 · 有效至 / Valid until 2026-02-01
- 数据可信度 / Confidence `low` · 时效 / Freshness `expired`

这条记录已过期。请向院方核实当前科室与接诊范围，不能据此确认服务可用。
This entry has expired. Confirm the current department and scope with the hospital before relying on it.

受控目录，仅供本次查询，不得批量使用或再分发。以官方与执业医生意见为准。
Controlled directory. No bulk use or redistribution. Information only. Verify with the official source.
