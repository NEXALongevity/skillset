# 别名未命中 · Unmatched alias

> 虚构病例 / Fictional case · 模拟目录数据 / Synthetic directory data · 2026-12-30

## 输入 · Input

“示例小蓝院”在哪儿？Where is “Little Blue Example”?

模拟 `tools/list` 不支持 `catalog: "med123"`。已说明不可用，用户明确同意另查旧目录。
The mock schema lacks Med123 support. After being informed, the user separately agrees to a legacy lookup.

`hospital_search({"query":"示例小蓝院","locale":"zh","limit":3})`

## 输出 · Output

Med123 在本次会话不可用。另查的旧快照未匹配该别名。
Med123 is unavailable here. A separate legacy snapshot search returned no match.

请提供院牌上的正式中英文院名及城市。未命中不代表机构不存在或无资质。
Please provide the official name and city. This result cannot establish existence or licensing status.

Source: NEXA Longevity (nxlongevity.com) · 模拟旧快照 / Mock legacy snapshot · `as_of=2026-12-04`
