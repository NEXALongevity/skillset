# 按院名和城市检索 · Search by name and city

> 虚构病例 / Fictional case · 模拟目录数据 / Synthetic directory data · 2026-12-30

## 输入 · Input

查示例市的示例甲院。Find Example A Hospital in Example City.

模拟 `tools/list` 支持 Med123，用户已授权。The mock catalog supports this authorized `hospital_search`.

```json
{"catalog":"med123","query":"示例甲院","city":"示例市","locale":"zh","limit":3}
```

## 输出 · Output

模拟 Med123 · `as_of=2026-12-30` · `truncated=false` · 1 条 / One match

示例甲院，示例市，目录标签为骨科。Example A Hospital, Example City, tagged `orthopedics`.

- 公开 ID / Public ID · `demo-A01`
- 来源 / Source · https://example.org/mock/A01
- 核实 / Verified 2026-11-20 · 有效至 / Valid until 2027-02-20
- 数据可信度 / Confidence `medium` · 时效 / Freshness `current`

如需查档案，请先确认目标机构。Confirm the institution before requesting a profile.

受控目录，仅供本次查询，不得批量使用或再分发。以官方与执业医生意见为准。
Controlled directory. No bulk use or redistribution. Information only. Verify with the official source.
