---
name: hospital-lookup
description: >-
  Route a legacy hospital lookup to hospital-search, specialty-search or hospital-profile.
  Use for public institution discovery and identity checks. Preserve the selected source and access limits.
metadata:
  version: 0.2.0
  stage: learn
  owner: NEXA Longevity
  reviewed_by: ""
  reviewed_on: ""
  languages: [zh, en]
  license: CC-BY-4.0
  author: NEXA Longevity
---

# 医院查询兼容入口 · Hospital Lookup Router

## 用途 · Purpose

将旧版医院查询请求转交给一个合适的 Skill，保留用户给出的查询条件与授权范围。

Route a legacy request to the appropriate hospital Skill without widening its scope or permissions.

## 何时使用 · When to use

旧工作流调用 `hospital-lookup` 时使用。新工作流可直接选用下面的专用 Skill。
Use this entry point for older workflows. New callers can select the appropriate Skill directly.

## 输入 · Inputs

| 已知条件 Known information | 转交给 Route to |
|---|---|
| 公开院名或城市 / Public name or city | `hospital-search` |
| 一个已明确的专科，可带城市 / One explicit specialty and optional city | `specialty-search` |
| 已选 Med123 结果的公开 `id` / Public ID from a selected Med123 result | `hospital-profile` |

旧字段 `keyword` 仅在明确为院名时转成 `query`。遇到省份、医院类型或无法映射的要求先澄清。
Map a legacy keyword to a query only for a public hospital name. Clarify unsupported filters before searching.

## 公开机构检索 · Public institution references

使用 `catalog: "med123-public"` 时只查询机构层面的公开资料。先检查 `tools/list` 是否支持。用户只需提供公开院名、城市或明确专科。档案只能使用本次搜索返回的临时 ID。禁止发送病历、联系人或个案文本。不得把院名关键词当作优势专科。

保留 `directory_url` 和 `evidence` 中的原始出处。政府名录的文件日期与专科索引的核对日分别显示。日期、有效期和可信度可能为未知，原样标注，不能补写。公开模式允许日期缺失，但必须有来源。不得确认具体院区、国际接诊或预约。下文的完整日期和可信度要求仅用于另行授权的受限目录。

For public references, use only `med123-public` when advertised. Return the institution link and cited evidence. Distinguish source dates from checks. Keep unknown dates, validity and confidence unknown. A source is required. Never infer campus, acceptance or availability. Full date and confidence checks below apply only to separately authorized restricted results.

## 步骤 · Steps

1. 按表选择一个入口。院名重名或院区不明时请用户选择后再查档案，不推测 ID。
   Select one route. Resolve namesakes and campuses before requesting a profile. Never construct an ID.
2. 仅通过所选 Skill 使用 Skillset MCP 的 `hospital_search`。先查 `tools/list` 并确认用户授权。
   Search via the selected Skill on Skillset MCP. Require schema support for the selected catalog and authorization.
3. 每次只查一个明确范围，最多三条。档案仅查一个已选 ID。空结果说明本次未命中，不推断原因。
   Limit a search to three results or one selected profile. Report an empty response without inferring why.
4. 工具、权限或来源不符时停止，说明不可用。旧目录须另获用户同意后单独查询，注明来源，不能混入 Med123。
   Stop on errors, missing access or source mismatch. A separate legacy search requires separate consent.
5. 保留来源、日期、可信度、时效和声明。无法核实的字段标为未知，过期或冲突项标为待核实。
   Preserve the source, dates, confidence, freshness and disclaimer. Flag missing, stale or conflicting fields.

## 输出格式 · Output format

```
转交入口 / Route · 已用条件 / Filters · 状态 / Status
院名 / Name | 城市 / City | 专科标签 / Tags | 来源 / source_url | 核实 / verified_on | 有效至 / valid_until
可信度 / confidence · 时效 / freshness · 待核实与下一步 / Open questions and next step
```

## 边界与禁止事项 · Boundaries

- 仅传公开条件。不涉及患者信息，不直连 API、Provider 或本地数据，不翻页、批量检索或存储目录。
  Public filters only. No patient data, direct API, Provider or local sources, paging, bulk queries or storage.
- 不做医生匹配或疗效比较。需要证照核验路径时，只用 Skillset MCP 的 `verification_guide` 提供指引。
  Do not select doctors or compare outcomes. Use `verification_guide` for manual licence-check directions only.

## 医学声明 · Disclaimer

目录仅供参考，无法证明接诊能力或医疗适用性。医疗决定由执业医生作出。
Directory information cannot establish availability or clinical suitability. Consult a licensed clinician.

---
© NEXA Longevity · CC BY 4.0 · https://skills.nxlongevity.com
