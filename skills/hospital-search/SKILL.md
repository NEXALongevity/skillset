---
name: hospital-search
description: >-
  Find a few hospitals by a public name or city using Skillset MCP. Show source, dates
  and gaps. Use for discovery before resolving a single institution or campus.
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

# 医院搜索 · Hospital Search

## 用途 · Purpose

按院名或城市查找最多三家医院，帮助用户辨认目标机构及需要核实的事项。

Find up to three hospitals by name or location and identify what the user still needs to confirm.

> 公开机构检索使用 `med123-public`。受限查询使用 `med123`，需单独授权。两个目录不能自动切换。
> Use `med123-public` for public institution references. Restricted `med123` requires separate access. Never switch automatically.

## 何时使用 · When to use

- 只记得部分院名，或想了解某地有哪些目录记录。
  Use for partial names or a location-based search.
- 已有选定结果的公开 ID 时用 `hospital-profile`，以专科为主时用 `specialty-search`。
  Use `hospital-profile` for one selected public ID or `specialty-search` for a specialty.

## 输入 · Inputs

| 字段 Field | 说明 Description |
|---|---|
| `catalog` | 公开机构 / Public `med123-public` · 另行授权 / Restricted `med123` |
| `query`, `city`, `direction` | 院名、城市或专科，至少一项 / Public name, city or specialty. Require at least one. |
| `website_only` | 仅 `med123-public` 检索可选。设为 `true` 只查有官网记录的机构，仍需上述条件之一 / Optional boolean for public searches only. Set to `true` to require a listed website in addition to a search term. |
| `locale`, `limit` | 语言 / Language `zh` or `en` · 条数 / Results 1–3 |

院名 2–80 字符，城市 2–48 字符。Use 2–80 characters for names and 2–48 for cities.

专科代码仅限下列八项，每次最多一个。Use at most one of these eight direction IDs per search.

`oncology`, `cardio-cerebrovascular`, `reproductive`, `checkup-longevity`,
`tcm`, `hematology`, `orthopedics`, `aesthetics`.

## 公开机构检索 · Public institution references

使用 `catalog: "med123-public"` 时只查询机构层面的公开资料。先检查 `tools/list` 是否支持。用户只需提供公开院名、城市或明确专科。档案只能使用本次搜索返回的临时 ID。禁止发送病历、联系人或个案文本。不得把院名关键词当作优势专科。

保留 `directory_url` 和 `evidence` 中的原始出处。政府名录的文件日期与专科索引的核对日分别显示。日期、有效期和可信度可能为未知，原样标注，不能补写。公开模式允许日期缺失，但必须有来源。不得确认具体院区、国际接诊或预约。下文的完整日期和可信度要求仅用于另行授权的受限目录。

For public references, use only `med123-public` when advertised. Return the institution link and cited evidence. Distinguish source dates from checks. Keep unknown dates, validity and confidence unknown. A source is required. Never infer campus, acceptance or availability. Full date and confidence checks below apply only to separately authorized restricted results.

用户要求官网时，确认工具支持 `website_only` 后传 `true`。每条结果须有 `kind=official_website` 的证据。保留该项 `source_url` 和 `checked_on`（可为 `null`）。仅 HTTP 的地址用纯文本显示。官网记录不能证明服务能力。

When the user requires a website, check the schema and set `website_only` to `true`. Require `official_website` evidence for every result. Show its `source_url` and `checked_on` (unknown if null). Show HTTP-only addresses as plain text. A website alone proves no service capability.

## 步骤 · Steps

1. 先查 Skillset MCP（`/mcp/directory`）的 `tools/list`。只有 `hospital_search` 声明支持
   所选目录且用户授权公开查询时才可调用。
   Check `tools/list` first. Require explicit schema support for the Med123 catalog and user authorization.
2. 缺少权限、工具异常或返回其他数据源时，说明 Med123 不可用并停止。仅在用户另行同意后，才可
   通过 Skillset MCP 单独查旧目录，标注实际来源与日期，不混用结果。
   If unsupported, unauthorized, unavailable or served another source, stop and report Med123 unavailable.
   Only with separate consent may you run a legacy MCP reference search. Label its source and date separately.
3. 仅把用户提供的公开检索条件传给 `hospital_search`，最多三条。无条件时先询问，不支持的名称先澄清。
   Send only supported public filters and a limit of up to three. Ask before searching if terms are unclear.
4. 核对院名、城市与专科。同名异 ID 的机构分列，等用户选定后将公开 `id` 交给 `hospital-profile`。
   若无匹配，请补充正式院名或城市。Check names, cities and tags. Keep distinct IDs separate.
   Ask for an official name or city on no match. Use only a selected public ID for a profile.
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
检索条件 / Filters · 返回范围 / Coverage
院名 / Name | 城市 / City | 专科 / Tags | 来源 / source_url | 核实 / verified_on | 有效至 / valid_until
可信度 / confidence · 时效 / freshness · 待核实 / Unconfirmed · 下一步 / Next
```

## 边界与禁止事项 · Boundaries

- 最多展示三条。不能推断医院总数、优先级或合作关系。旧快照不得称为 Med123 结果。
  Show up to three. Infer no local totals, priority or partnership. Never relabel a snapshot as Med123.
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
