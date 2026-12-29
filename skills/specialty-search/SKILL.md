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

> 接入验证中，需要 Med123 授权。Staged integration. Requires Med123 access.

## 何时使用 · When to use

- 已知所需专科，可按城市缩小范围。已选定机构时改用 `hospital-profile`。
  Use for a named specialty with an optional city. Switch to `hospital-profile` for one named hospital.
- 若用户只描述症状，不据此选择专科。请用户提供已确认的专科名称。
  Do not infer a specialty from symptoms. Ask for an already identified specialty.

## 输入 · Inputs

| 字段 Field | 说明 Description |
|---|---|
| `catalog`, `direction` | 固定 `med123`，一个明确专科 / Fixed catalog and one confirmed specialty |
| `city`, `query` | 可选，城市或公开院名 / Optional city or public hospital name |
| `locale`, `limit` | 语言 / Language `zh` or `en` · 条数 / Results 1–3 |

院名 2–80 字符，城市 2–48 字符。Use 2–80 characters for names and 2–48 for cities.

专科代码仅限下列八项，每次最多一个。Use at most one of these eight direction IDs per search.

`oncology`, `cardio-cerebrovascular`, `reproductive`, `checkup-longevity`,
`tcm`, `hematology`, `orthopedics`, `aesthetics`.

## 步骤 · Steps

1. 先查 Skillset MCP（`/mcp/directory`）的 `tools/list`。只有 `hospital_search` 声明支持
   `catalog: "med123"` 且用户已授权时才可调用。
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
