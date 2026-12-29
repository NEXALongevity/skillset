# 本次查询无匹配 · No matches for this search

> 虚构病例 / Fictional case · 模拟目录数据 / Synthetic directory data

## 输入 · Input

查示例市中医方向的医院。Find TCM directory listings for Example City.

旧字段 / Legacy inputs · `direction=tcm`, `city=示例市`, `language=en`

模拟 Med123 查询已获授权，工具支持该方向。The authorized mock catalog supports this direction.

## 输出 · Output

转交 `specialty-search`。模拟 Med123 本次返回零条，未提供记录来源、核实日期或有效期。
Routed to `specialty-search`. No matches in this mock Med123 response. No record source or dates available.

仅表示本次条件未命中。请确认城市名称，或提供具体院名改用 `hospital-search`。
This says nothing about local service availability. Confirm the city or supply a name for `hospital-search`.
