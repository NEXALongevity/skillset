---
name: medical-terminology
description: Look up one exact Chinese or English label for a hospital category or service in China using the approved Med123 dictionary, preserving the original and flagging anything uncertain for review.
metadata:
  version: 1.3.0
  stage: cross-cutting
  owner: NEXA Longevity
  reviewed_by: ""
  reviewed_on: ""
  languages: [zh, en]
  license: CC-BY-4.0
  author: NEXA Longevity
---

# 医疗专业术语库 · Medical Terminology Dictionary

## 用途 · Purpose

核对中国医院分类、服务和专科称谓的中英文写法。以 [Med123 1.3.0](https://www.nxlongevity.com/terminology/) 已审核的 28 条中英词条为限。只核对措辞，不能据此认定医院资质、服务能力或保险待遇。

Check how to express a hospital category, service or designation in China using the 28 reviewed Chinese and English entries in Med123 1.3.0. These project labels do not establish credentials, availability or insurance coverage.

## 何时使用 · When to use

准备转诊材料、核对机构介绍、翻译服务清单或比对报价时，遇到完整、独立的中国医院或服务称谓，可先查此库。例如，原文只写医院级别时，英译也只保留级别。医院正式专名以机构公布的名称为准。

When preparing a referral, provider profile, service list or quote comparison, check a standalone label before translating it. A level alone stays a level. Use the institution’s own published name for proper names.

## 输入 · Inputs

| 参数 / Field | 要求 / Requirement |
|---|---|
| `term` | 一个公开通用称谓，保留大小写、空格与标点。One public label with its exact spelling, spacing and punctuation. |
| `source`, `target` | 仅支持 `zh` → `en` 或 `en` → `zh`。Only these two directions are enabled. |

不得输入姓名、联系方式、病历、整段报告、文件或内部机构资料。不要把用户文本拼接进 shell 命令。

Never supply names, contact details, patient records, paragraphs, files or private provider data. Pass user input as a separate argument or via standard input, never as shell code.

## 步骤 · Steps

1. 从原文摘出一个通用称谓，保留原文及上下文供人工核对。Extract one public label. Keep the original and its context with the reviewer.
2. 在本 Skill 目录运行随附的 [lookup.py](https://github.com/NEXALongevity/skillset/blob/main/skills/medical-terminology/scripts/lookup.py)，使用 Python 3.9+ 标准库。省略 `--term` 时从标准输入读一行。From this Skill directory, run the bundled script using only the Python 3.9+ standard library. Omit `--term` to read one line from stdin.
3. 脚本每次只请求固定的[公开 JSON](https://www.nxlongevity.com/terminology/dictionary-1.3.0.json)，在内存中核对摘要、发布状态、版本、语种、条数、来源和复核期。查询词留在本地。The script fetches only the pinned public release, rejects redirects, validates it in memory and matches locally. It sends no search term and saves no dictionary.
4. 仅当源语言标准词形唯一全等，且原文满足 `scope_zh` 时才采用译名。保留原文、适用范围和来源。Use the translation only for a unique exact canonical match within the stated scope. Retain the original, scope and source.
5. 其余保留原文并标记「术语待核」，说明需确认的具体问题。脚本无法运行时同样处理。Otherwise leave the term unchanged, mark it for human review and state what needs confirmation. Do the same when the script cannot run.

```bash
python3 scripts/lookup.py --source zh --target en --term '三级医院'
```

## 输出格式 · Output format

每次返回一个 JSON 对象。Each invocation returns one JSON object.

| 结果 / Result | 处理 / Action |
|---|---|
| `matched` (exit 0) | 原文 `original`、译名 `translation`、词条适用范围 `scope_zh`、项目内部标识 `project_code` 和来源 `reference`。Keep the supplied project identifier distinct from any clinical code. |
| `review` (exit 2) | 保留 `original`，`translation` 为 `null`，附 `reason`，不输出项目码。Keep the original and the reason. Do not substitute a translation or code. |

`not_found`、`ambiguous`、`alias_requires_review` 或 `invalid_term` 时向资料提供方核对全称。遇到 `unsupported_language` 请相应语种人员复核。遇到 `unavailable`、`unverified` 或 `stale`，等待来源恢复或经复核的更新。到达复核日当天（UTC）即停止自动使用。

Ask for the full label if missing, ambiguous, an alias or invalid. Route unsupported languages to a reviewer. If the source is unavailable, unverified or due for review, wait for a verified release. Automatic use stops at the start of the review date in UTC.

## 边界与禁止事项 · Boundaries

- 另外七种语言暂缓。禁止通过英语转译、模糊匹配、简称、搜索词、旧草稿或模型记忆补译。Seven other languages remain on hold. No pivot translation, fuzzy matching, abbreviations, search terms, older drafts or model guesses.
- 不补医院等次，不等同国际认证，不推断临床编码。不得把院方宣传语自动转为患者承诺。Do not infer a grade, accreditation or clinical code, or convert marketing language into a patient guarantee.
- 仅调用此公开版本。不得连接私有目录、批量导出或把词库复制进仓库。Use only this public release. Do not query private directories, bulk-export entries or vendor the dictionary.

## 来源与署名 · Source and attribution

[Med123 1.3.0](https://www.nxlongevity.com/terminology/) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [NOTICE](https://www.nxlongevity.com/terminology/NOTICE)
Based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com)

引用时保留上述署名、来源链接、许可和 `reference.change`。脚本原样摘录单条译名，后续改动须另行注明。Retain this attribution, source, license and upstream change note. The script extracts one label unchanged. Identify any subsequent edits separately.

## 医学声明 · Disclaimer

本工具只支持术语核对，不提供诊断或治疗建议。医疗决定由执业医生负责。This tool supports terminology checks only. Medical decisions belong to licensed clinicians.

---
© NEXA Longevity · CC BY 4.0 · https://skills.nxlongevity.com
