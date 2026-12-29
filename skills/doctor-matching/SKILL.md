---
name: doctor-matching
description: >-
  Prepare a short, unranked set of hospital options and questions for a human coordinator using
  public directory filters. Use after a specialty is confirmed. Never select a doctor or treatment.
metadata:
  version: 0.2.0
  stage: match
  owner: NEXA Longevity
  medical_review_required: true
  reviewed_by: ""
  reviewed_on: ""
  languages: [zh, en]
  license: CC-BY-4.0
  author: NEXA Longevity
---

# 候选医院与待确认事项 · Hospital Options and Open Questions

## 用途 · Purpose

将已明确的专科和地点要求整理成最多三家医院的查询结果，供顾问逐项向院方确认。

Prepare up to three directory results and a question list for a coordinator to verify with each hospital.

## 何时使用 · When to use

- 用户已明确院名、地点或专科，希望核对公开机构信息或接诊流程。
  Use for public hospital information or intake questions with a known name, location or specialty.
- 需要判断病情、选择专科、医生或治疗时，交由执业医生评估。不根据症状推定科室。
  Leave clinical decisions to licensed clinicians. Never infer a specialty from symptoms.

## 输入 · Inputs

| 字段 Field | 用途 Use |
|---|---|
| 院名、城市或一个已确认专科 / Name, city or one confirmed specialty | 检索条件 / Public filters |
| 已选公开 ID / Selected public ID | 可选，查一家医院 / Optional single profile |
| 语言服务、接诊安排等问题 / Language and intake questions | 留给顾问确认 / For the coordinator only |

无需病历、身份或联系方式。旧流程中的 `needs_profile`、`case_summary` 不得传给目录。
Do not request records or identifiers. Never forward a needs profile or case summary to directory tools.

## 公开机构检索 · Public institution references

使用 `catalog: "med123-public"` 时只查询机构层面的公开资料。先检查 `tools/list` 是否支持。用户只需提供公开院名、城市或明确专科。档案只能使用本次搜索返回的临时 ID。禁止发送病历、联系人或个案文本。不得把院名关键词当作优势专科。

保留 `directory_url` 和 `evidence` 中的原始出处。政府名录的文件日期与专科索引的核对日分别显示。日期、有效期和可信度可能为未知，原样标注，不能补写。公开模式允许日期缺失，但必须有来源。不得确认具体院区、国际接诊或预约。下文的完整日期和可信度要求仅用于另行授权的受限目录。

For public references, use only `med123-public` when advertised. Return the institution link and cited evidence. Distinguish source dates from checks. Keep unknown dates, validity and confidence unknown. A source is required. Never infer campus, acceptance or availability. Full date and confidence checks below apply only to separately authorized restricted results.

## 步骤 · Steps

1. 按院名或城市用 `hospital-search`，按明确专科用 `specialty-search`。只对选定的公开 ID 用
   `hospital-profile`。名称或院区有歧义先请用户确认。
   Route by name or city, confirmed specialty, or one selected ID respectively. Resolve ambiguous campuses first.
2. 仅由所选 Skill 调用 Skillset MCP `hospital_search`。先查 `tools/list`，确认支持
   所选目录且用户已授权。权限不足、调用失败或来源不符时，说明不可用并停止。
   Require explicit catalog support and authorization. Stop on missing access, failure or unexpected sources.
   另查旧目录须单独同意并标明来源。A separate legacy reference search requires separate consent and attribution.
3. 一次最多三条，仅合并同源同 ID 且一致的重复项。无结果就报告本次未命中，不补足数量、不推断接诊状况。
   Limit searches to three. Collapse consistent duplicates from the same source and ID. Leave empty results empty.
4. 核对来源、日期、可信度和时效。缺失、过期、冲突的信息标为待核实。将接诊范围、等候时间、语言与费用
   留作院方书面确认的问题。Check evidence and dates. Flag gaps, expiry and conflicts. Ask the hospital to
   confirm intake, waiting time, language support and charges in writing.
5. 顾问复核后再对外提供结果。披露已知合作关系，不因付费关系调整名单。
   Require human review before sharing. Disclose known relationships and keep payment out of selection.

## 输出格式 · Output format

```
条件和来源 / Filters and source · 状态 / Status
医院 / Hospital | 城市 / City | 目录标签 / Tags | 来源 / source_url | 核实 / verified_on | 有效至 / valid_until
可信度 / confidence · 时效 / freshness · 院方待确认 / Questions for the hospital
顾问复核事项 / Coordinator review · 已知合作关系 / Known affiliations
```

## 边界与禁止事项 · Boundaries

- 不评分、不推荐具体医生、医院或治疗，不承诺疗效、价格、档期或接诊。不自动联系医院或发送病历。
  No scoring, recommendations, guarantees, outreach or record transfer.
- 不直连 API、Provider 或本地数据，不批量查询、翻页或留存目录。证照路径仅用 `verification_guide` 指引。
  No direct API, Provider or local data access, bulk queries, paging or storage. Licence guidance only.

## 医学声明 · Disclaimer

这是服务协调清单。目录信息不能判断个体医疗适用性，医疗决定由执业医生作出。
For coordination only. Directory listings do not establish suitability. Medical decisions belong to clinicians.

---
© NEXA Longevity · CC BY 4.0 · https://skills.nxlongevity.com
