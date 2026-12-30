---
name: specialty-search
description: >-
  Find hospitals listed under an explicitly requested specialty using Skillset MCP. Confirm
  supported categories and flag uncertain coverage without inferring treatment availability.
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

# 按专科查医院 · Specialty Search

## 用途 · Purpose

按用户指定的专科查找最多三家有对应目录标签的医院，并核对有来源支持的优势学科。

Find up to three hospitals tagged with a requested specialty and check documented areas of strength.

> 公开机构检索使用 `med123-public`。受限查询使用 `med123`，需单独授权。两个目录不能自动切换。
> Use `med123-public` for public institution references. Restricted `med123` requires separate access. Never switch automatically.

## 何时使用 · When to use

- 已知所需专科，可按城市缩小范围。已选定机构时改用 `hospital-profile`。
  Use for a named specialty with an optional city. Switch to `hospital-profile` for one named hospital.
- 若用户只描述症状，不据此选择专科。请用户提供已确认的专科名称。
  Do not infer a specialty from symptoms. Ask for an already identified specialty.

## 输入 · Inputs

| 字段 Field | 说明 Description |
|---|---|
| `catalog`, `direction` | `med123-public` 或另行授权的 `med123`，一个明确专科 / Selected catalog and one confirmed specialty |
| `city`, `query` | 可选，城市或公开院名 / Optional city or public hospital name |
| `website_only` | 仅 `med123-public` 检索可选。设为 `true` 只查有官网记录的机构，仍须指定专科 / Optional boolean for public searches only. Set to `true` to require a listed website in addition to the requested specialty. |
| `locale`, `limit` | 语言 / Language `zh` or `en` · 条数 / Results 1–3 |

院名 2–80 字符，城市 2–48 字符。Use 2–80 characters for names and 2–48 for cities.

专科代码仅限下列八项，每次最多一个。Use at most one of these eight direction IDs per search.

`oncology`, `cardio-cerebrovascular`, `reproductive`, `checkup-longevity`,
`tcm`, `hematology`, `orthopedics`, `aesthetics`.

## 公开机构检索 · Public institution references

使用 `catalog: "med123-public"` 时只查询机构层面的公开资料。先检查 `tools/list` 是否支持。用户只需提供公开院名、城市或明确专科。档案只能使用本次搜索返回的临时 ID。禁止发送病历、联系人或个案文本。不得把院名关键词当作优势专科。

保留 `directory_url` 和 `evidence` 中的原始出处。政府名录的文件日期与专科索引的核对日分别显示。日期、有效期和可信度可能为未知，原样标注，不能补写。公开模式允许日期缺失，但必须有来源。不得确认具体院区、国际接诊或预约。下文的完整日期和可信度要求仅用于另行授权的受限目录。

For public references, use only `med123-public` when advertised. Return the institution link and cited evidence. Distinguish source dates from checks. Keep unknown dates, validity and confidence unknown. A source is required. Never infer campus, acceptance or availability. Full date and confidence checks below apply only to separately authorized restricted results.

启用 `website_only` 时，每条结果都须同时有专科依据和 `kind=official_website` 的证据。官网记录不能证明专科能力。单列官网 `source_url` 和 `checked_on`（可为 `null`）。仅 HTTP 的地址用纯文本显示。

With `website_only` enabled, require both the requested specialty reference and `official_website` evidence for each result. A website alone proves no specialty capability. Show its `source_url` and `checked_on` (unknown if null) separately. Show HTTP-only addresses as plain text.

## 步骤 · Steps

1. 先查 Skillset MCP（`/mcp/directory`）的 `tools/list`。只有 `hospital_search` 声明支持
   所选目录且用户授权公开查询时才可调用。
   Check `tools/list` first. Require explicit schema support for the Med123 catalog and user authorization.
2. 缺少权限、工具异常或返回其他数据源时，说明 Med123 不可用并停止。仅在用户另行同意后，才可
   通过 Skillset MCP 单独查旧目录，标注实际来源与日期，不混用结果。
   If unsupported, unauthorized, unavailable or served another source, stop and report Med123 unavailable.
   Only with separate consent may you run a legacy MCP reference search. Label its source and date separately.
3. 确认工具支持用户指定的方向，例如血液学 `hematology`、中医 `tcm`。不支持的亚专科或项目先询问
   是否接受上级专科，未经确认不得扩大范围。使用 `hospital_search`，最多三条。
   Confirm the exact supported direction. Ask before broadening an unsupported term. Limit the search to three.
4. 核对城市及 `directions`。同名异 ID 的机构分列。无匹配仅说明本次未命中，不推断专科覆盖或接诊情况。
   Check city and specialty. Keep distinct IDs separate. No matches imply nothing about service availability.
5. 若工具拒绝响应、ID 重复、请求专科不符，或缺少必需来源、日期、可信度，整次停止，不展示任何记录。
   On rejection, duplicate IDs, specialty mismatch or missing required evidence, dates or confidence,
   return no records. State only that the catalog is unavailable or the response could not be verified.
6. 对有效响应保留 `as_of`、`truncated`、每条记录的证据与时效。`expired` 只能作历史线索。
   `confidence`（`low`、`medium`、`high`）只表示数据可信度。可选字段缺失写未知。
   Keep dates, truncation and evidence. Treat expired entries as historical leads only. Confidence describes
   data quality. Leave optional fields unknown when absent.

7. 仅在来源明确支持且记录有效时展示 `strengths` 所列优势学科。空数组写「未提供」，不得从专科标签推导。
   Show strengths only if current and sourced. An empty list means no information. A tag alone proves no strength.

## 输出格式 · Output format

```
目录 / data_source · 截至 / as_of · 截断 / truncated
专科和地区 / Filters · 返回范围 / Coverage
医院 / Hospital | 城市 / City | 专科 / directions | 优势学科 / strengths | 来源 / source_url | 核实 / verified_on | 有效至 / valid_until
可信度 / confidence · 时效 / freshness · 待院方核对 / Questions for the institution
```

## 边界与禁止事项 · Boundaries

- 最多展示三家。不能从标签、顺序或名单推断疗效、项目准入或具体治疗可用性。旧快照不可标为 Med123。
  Show up to three. Tags and order cannot establish outcomes, eligibility or treatment availability.
  Never relabel a legacy snapshot as Med123.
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
