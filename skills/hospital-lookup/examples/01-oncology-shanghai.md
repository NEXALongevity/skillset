# 按城市和专科查询 · Route by city and specialty

> 虚构病例 / Fictional case · 模拟目录数据 / Synthetic directory data

## 输入 · Input

上海有哪些肿瘤学目录记录？Which Shanghai hospitals are listed under oncology?

旧字段 / Legacy inputs · `direction=oncology`, `city=上海`, `language=zh`

模拟 `tools/list` 支持 Med123，用户已授权。Mock schema supports the catalog and the user has authorized it.

## 输出 · Output

转交 `specialty-search`，最多三条。模拟结果一条。Routed to `specialty-search` with a cap of three. One mock match.

示例云桥医院，上海，肿瘤学。Example Cloud Bridge Hospital, Shanghai, oncology.

模拟 Med123 / Mock Med123 · https://example.org/mock/cloud-bridge
核实 / Verified 2026-11-18 · 有效至 / Valid until 2027-01-18 · 截至 / As of 2026-12-30 · confidence=medium · freshness=current

仅为待核实线索。需查档案时，请先确认目标机构。
Unverified directory lead. Confirm the intended institution before any profile request.
