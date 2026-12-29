---
name: hospital-profile
description: >-
  Summarise one named hospital from Skillset MCP search results. Resolve namesakes and campuses
  first, then separate sourced public facts from unresolved questions.
metadata:
  version: 0.1.0
  stage: learn
  owner: NEXA Longevity
  reviewed_by: ""
  reviewed_on: ""
  languages: [zh, en]
  license: CC-BY-4.0
  author: NEXA Longevity
  mcp: nexa-travel-mcp/hospital_search
---

# 医院档案 · Hospital Profile

## 用途 · Purpose

核对一家医院的身份和公开信息，列出院方仍需确认的事项。

Resolve one hospital's identity and prepare a sourced brief with open questions for the institution.

> 接入验证中，需要 Med123 授权。Staged integration. Requires Med123 access.

## 何时使用 · When to use

- 已知院名，需要给协调员一份简短档案，或需区分同名机构与不同院区。
  Use when a coordinator needs a brief on a named hospital or help telling campuses apart.
- 院名未知时先用 `hospital-search`。按专科找多家机构时用 `specialty-search`。
  Use `hospital-search` for discovery and `specialty-search` for specialty lists.

## 输入 · Inputs

| 字段 Field | 说明 Description |
|---|---|
| `catalog` | 固定为 / Fixed to `med123` |
| `hospital_id` | 已选 Med123 搜索结果中的公开 `id` 原值 / Exact public opaque `id` from the selected Med123 result |
| `locale` | 可选 / Optional · `zh` or `en` |

只有院名时先用 `hospital-search`。不得由院名生成 ID 或复用其他来源的 ID。
Start with `hospital-search` if given only a name. Never derive an ID or import one from a different catalog.

## 步骤 · Steps

1. 先查 Skillset MCP（`/mcp/directory`）的 `tools/list`。只有 `hospital_search` 声明支持
   `catalog: "med123"` 且用户已授权时才可调用。
   Check `tools/list` first. Require explicit schema support for the Med123 catalog and user authorization.
2. 缺少权限、工具异常或返回其他数据源时，说明 Med123 不可用并停止。仅在用户另行同意后，才可
   通过 Skillset MCP 单独查旧目录，标注实际来源与日期，不混用结果。
   If unsupported, unauthorized, unavailable or served another source, stop and report Med123 unavailable.
   Only with separate consent may you run a legacy MCP reference search. Label its source and date separately.
3. 还须确认支持 `hospital_id`。对同名、不同院区且 ID 不同的有效搜索结果，最多列三条，等用户选择。
   Require schema support for `hospital_id`. For ambiguous names or campuses, show up to three clues and ask.
4. 仅传 `catalog`、`hospital_id` 和可选 `locale`。只接受一条未截断且 ID 一致的记录。无结果、重复、
   ID 不符时不展示档案。不得合并多个院区的信息。
   Send only these profile fields. Require one untruncated match. Stop on missing, duplicate or mismatched
   records. Never merge campuses.
5. 若工具拒绝响应、ID 重复、请求专科不符，或缺少必需来源、日期、可信度，整次停止，不展示任何记录。
   On rejection, duplicate IDs, specialty mismatch or missing required evidence, dates or confidence,
   return no records. State only that the catalog is unavailable or the response could not be verified.
6. 对有效响应保留 `as_of`、`truncated`、每条记录的证据与时效。`expired` 只能作历史线索。
   `confidence`（`low`、`medium`、`high`）只表示数据可信度。可选字段缺失写未知。
   Keep dates, truncation and evidence. Treat expired entries as historical leads only. Confidence describes
   data quality. Leave optional fields unknown when absent.

## 输出格式 · Output format

```
目录 / data_source · 截至 / as_of · 截断 / truncated
身份 / Identity · 院名 / name_zh, name_en (if available) · 城市 / city
目录标签 / directions · 目录所列方向 / strengths · 待院方确认 / Open questions
来源 / source_url | 核实 / verified_on | 有效至 / valid_until | 可信度 / confidence | 时效 / freshness
```

## 边界与禁止事项 · Boundaries

- 仅生成一份档案。目录标签不可作疗效证明。国际部、语言和接诊安排无依据时只列作问题。
  Produce one brief. Tags do not establish outcomes. Ask about unconfirmed language or intake services.
- 仅用 Skillset MCP。不直连 API、Provider 或本地数据，不批量查询、翻页、留存或索取患者信息。
  Use Skillset MCP only. No direct API, Provider, local data, bulk calls, paging, storage or patient data.
- 保留署名、许可及声明。如需证照指引，仅用 Skillset MCP 的 `verification_guide`（`target_type=facility`）。
  Preserve attribution, terms and disclaimers. Use `verification_guide` only for manual licence-check guidance.

## 医学声明 · Disclaimer

仅提供目录信息。收录不代表资质已核实、适合某位患者、可预约或承诺接诊。医疗决定由执业医生作出。

Directory information only. A listing cannot establish licensing, clinical fit, availability or acceptance.
Medical decisions belong to licensed clinicians.

---
© NEXA Longevity · CC BY 4.0 · https://skills.nxlongevity.com
