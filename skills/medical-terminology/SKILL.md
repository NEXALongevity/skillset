---
name: medical-terminology
description: Resolve NEXA medical terminology before translating or generating professional content. Return the version, term code and language-specific evidence, or flag missing or ambiguous terms. Never infer a clinical code from case text.
metadata:
  version: 1.1.0
  stage: cross-cutting
  owner: NEXA
  medical_review_required: false
  languages: [zh, en, id, ar, fr, es, ja, ko, ru]
  license: CC-BY-4.0
  author: NEXA Longevity
---


# 医疗专业术语库 · Medical Terminology Dictionary

## 用途

NEXA 专业译写的共享入口，配套 shared/medical-terminology.json 与 shared/glossary.yaml。
## 何时使用
机构、科室、医疗服务及病历的专业用语在生成、翻译和审校之前逐项查词。
## 输入
仅传通用术语或带版本的编码与目标语言。不得提交患者材料或身份信息。
## 步骤
1. 从仓库根目录执行 python3 scripts/terminology.py 三甲 en。没有执行环境则按相同顺序精确查共享 JSON 的 code、aliases、labels，不能仅靠模糊相似度。
2. 仅接受唯一匹配。未收录再查 shared/glossary.yaml。歧义、版本不符或仍缺失时保留原文并标记 [术语待核]。医院官方专名原样保留，冲突送审。
3. ICD-11 仅按明确编码或确切术语查 WHO MMS 对应版本；FHIR Coding 必须保留 system/version/code/display。不得依据症状推断诊断。SNOMED CT、LOINC 等没有核定映射时不自动转换。
4. 运行 python3 scripts/terminology.py --audit 检查引用和复核期限。草案只在 preview 对比，不能作正式译名依据。标准变化须复核原文、增加 history、同步站点与快照、更新版本并提 PR。禁止自动覆盖旧版。
## 输出格式
原词、目标译名、术语编号、版本、适用依据、待核状态。项目译名不得标为官方翻译。
## 边界
仅规范语言和代码，不判断医院能力、转诊资格或医疗方案；原文事实优先。
## 医学声明
不提供诊断或治疗建议；临床用途需专业人员复核。

