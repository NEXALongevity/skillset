# 35 个 Skills 的内容审计与验收清单

[项目复盘](review-2026-12-26.md) · [英文试用表](../shared/coordinator-pilot.md) · [源代码基线](https://github.com/NEXALongevity/skillset/tree/912cc4cd47c251d7d6b601601a51a44bc7fa7e06)

截至 2026-12-26，按用户任务重排现有 35 项。每项只归入一处，便于后续分工。以下优先级为建议，原目录、审核标记与运行逻辑保持不变。

## 一、先让两种交付物可用

| 任务 | 当前内容 | 建议处置及完成条件 |
|---|---|---|
| 向院方问清费用和服务范围 · 2 | [费用核对](../skills/cost-estimate/SKILL.md)、[报价生成](../skills/quote-builder/SKILL.md) | 首批。没有报价时只整理问题。核单份时保留原币、有效期、未决项。多份对照前核实范围。正式报价需授权人员确认来源和披露事项 |
| 准备第二意见 · 4 | [问题与材料](../skills/second-opinion-prep/SKILL.md)、[病历摘要](../skills/medical-record-summary/SKILL.md)、[全文翻译](../skills/medical-record-translation/SKILL.md)、[远程会诊安排](../skills/teleconsult-coordination/SKILL.md) | 首批。公开端交付空白材料表。获准环境内分别处理摘要和逐字翻译，保留冲突、单位和原始出处。缺接收方或许可时暂停交接 |
| 核对机构与服务 · 4 | [机构查询](../skills/hospital-lookup/SKILL.md)、[资质核验](../skills/credential-verification/SKILL.md)、[合作尽调](../skills/partner-hospital-due-diligence/SKILL.md)、[预约](../skills/appointment-booking/SKILL.md) | 支撑前两项。区分公开收录、查到官方记录、院方确认接收、预约确认。每一步有独立证据 |
| 咨询中的沟通与复盘 · 5 | [合规检查](../skills/compliance-check/SKILL.md)、[合同风险](../skills/contract-risk-check/SKILL.md)、[多语言沟通](../skills/multilingual-communication/SKILL.md)、[话术](../skills/multilingual-scripts/SKILL.md)、[案例复盘](../skills/case-review/SKILL.md) | 作为共用步骤。一个入口选择语言与场景，输出可直接回复的文本。合同疑点交专业人士确认，复盘只公开虚构复现 |
| 赴华前准备 · 6 | [入境政策](../skills/visa-entry-policy/SKILL.md)、[行程](../skills/visa-itinerary/SKILL.md)、[在华指南](../skills/china-practical-guide/SKILL.md)、[家属陪同](../skills/family-companion-guide/SKILL.md)、[日常支付](../skills/china-payment-readiness/SKILL.md)、[跨境支付与理赔](../skills/payment-insurance-claims/SKILL.md) | 保持更新。按出行决定提供准备清单。每条时效信息带来源和核对日期，日常消费、院方押金、保险预授权分别确认 |
| 出院与回国交接 · 1 | [回国随访交接](../skills/return-followup-handover/SKILL.md) | 在合作试点中记录接收方、缺件和回执。只整理医生签发的安排。转入用药或康复判断时，进入相应审核路径 |
| 目的地与体系介绍 · 2 | [医疗体系](../skills/china-healthcare-guide/SKILL.md)、[中医康养目的地](../skills/tcm-wellness-destinations/SKILL.md) | 维护来源和更正入口。用高频问题改进指南，先观察能否帮助读者完成下一步 |
| 直接涉及临床判断 · 11 | [需求评估](../skills/needs-assessment/SKILL.md)、[医生匹配](../skills/doctor-matching/SKILL.md)、[治疗比较](../skills/treatment-comparison/SKILL.md)、[医美比较](../skills/aesthetics-compare-verify/SKILL.md)、[体检解读](../skills/checkup-report-explainer/SKILL.md)、[生物年龄](../skills/longevity-bioage/SKILL.md)、[中医体质](../skills/tcm-constitution/SKILL.md)、[药物相互作用](../skills/drug-supplement-interactions/SKILL.md)、[慢病随访](../skills/chronic-care-followup/SKILL.md)、[术后行程](../skills/post-op-recovery-itinerary/SKILL.md)、[营养运动](../skills/nutrition-exercise/SKILL.md) | 11 项均待医学审核。按试点依赖优先评需求评估、医生匹配和治疗比较。医生记录版本、审核人、日期、适用范围与停止条件。实质修改后重新审核 |

流程类内容不加医学待审标签。若其中调用了待审的临床步骤，展示该步骤的状态，不让其输出自动成为可出行、可治疗或已接收的结论。以[贡献规范](../CONTRIBUTING.md)和[审核页](https://skills.nxlongevity.com/status.html)为准。

## 二、扩大试用前要验证的行为

下表「当前观察」基于源码、公开页面和本地虚构测试。右栏是下一次变更的验收条件。当前构建通过不能证明这些条件已满足。

| 优先级与负责人 | 当前观察 | 验收用例与期望 |
|---|---|---|
| P0 · 费用工具维护者 | [费用说明](../skills/cost-estimate/SKILL.md)要求核实币种、使用带日期的汇率。[Worker](https://github.com/NEXALongevity/skillset/blob/912cc4cd47c251d7d6b601601a51a44bc7fa7e06/mcp/src/worker.js#L150-L236) 对缺失币种默认填 CNY，缺换算日期仍会计算 | A 的 100 未注明币种，B 的 200 为 CNY，须先确认 A。120 USD 配汇率 7 但无日期，须保留 USD。缺项不能记零，预付款不得二次计入，同名不同范围须拆行 |
| P0 · 隐私与内容维护者 | [未授权示例](../skills/medical-record-summary/examples/02-no-consent.md)从报告出具地推测国籍。[通用模板](../templates/chatgpt-custom-gpt.md)的身份信息提示留有例外 | 未提供的国籍保持未知。在公开场景只给空表或虚构演示。未核实授权、接收方和传输渠道时不转交。公共 MCP、GitHub、渠道参数和技术接入表单均不接收病历 |
| P0 · 目录维护者 | [机构查询说明](../skills/hospital-lookup/SKILL.md)仍写六方向，枚举漏血液病。[示例](../skills/hospital-lookup/examples/02-not-in-database.md)称中医未收录。[实际目录](../data/hospitals/)有八类，11 条中医记录没有排名 | 测血液病、中医无排名、医生空结果、Care 不可用四种情形。注明来源和日期。无排名保持无排名。机构可明确回退至公开快照，医生不得从记忆补齐。未提供国际部信息时写待确认 |
| P0 · 前端与 Care | [首页脚本](https://github.com/NEXALongevity/skillset/blob/912cc4cd47c251d7d6b601601a51a44bc7fa7e06/docs/index.html#L242-L290)合并了两种接入点击。[试用组件](https://github.com/NEXALongevity/skillset/blob/912cc4cd47c251d7d6b601601a51a44bc7fa7e06/docs/index.html#L502-L546)默认自动运行，手动运行在返回前记数 | 按下节区分入口、操作、成功和接收。无效 JSON、网络失败、工具报错均不能记成功。无申请时仍可用完清单 |
| P1 · 集成维护者 | [Agent Skills 规范](https://agentskills.io/specification)定义字符串元数据。本库用语言数组和审核布尔值，部分 Skill 还依赖其他目录。仅复制医生匹配会漏掉查询逻辑和数据 | 在两个目标客户端从干净环境安装，用同一虚构输入验证发现、触发和返回内容。必要时生成兼容包，保留源数据类型。缺依赖时明确报缺，不编造结果 |
| P1 · 文档与站点维护者 | [回放](../scripts/trace_data.py)与[实时预设](../docs/index.html)是不同数据。回放写 4 项与 6 项，混币种预设实际为 2 项与 4 项。默认入境预设日期已早于评审日。基线 README 中 21 行版本与 Skill 声明不一致 | 让同名案例复用测试输入或明确为不同练习。固定日期注明历史样例。单项版本从源文件核对，区分网站目录、Worker、Release 和第三方标签 |
| P1 · 数据与发布维护者 | [MCP 网页结构化数据](../mcp/src/worker.js)给整个 WebAPI 标注 CC BY，而[条款草案](../mcp/TERMS.md)区分开源内容与 Care 目录 | 网页、机器可读清单、文档及结果分别标明代码、开放知识和受限目录边界。配置和返回结果都通过后，才能对外宣布目录能力可用 |

## 三、把有效使用与服务结果分开

建议先在隔离环境用虚构任务验收。以下事件名是设计建议，当前实现只接受 [4 类事件](https://github.com/NEXALongevity/skillset/blob/912cc4cd47c251d7d6b601601a51a44bc7fa7e06/mcp/src/worker.js#L604-L701)。现有聚合分别统计来源、内容、活动、路径和事件总数，不能从各列边际总数还原同一用户的路径。

| 模拟动作 | 应记录 | 不应发生 |
|---|---|---|
| 只打开首页或从深链接自动加载 | 页面浏览，自动演示另计 | 手动试用、有效结果、咨询均为零 |
| 运行一次虚构比价，分别测试正常、输入无效、服务异常 | 工具名、主动触发、结果类别。只在收到可解析且符合该工具要求的有效输出后计一次成功 | HTTP 200 内含 JSON-RPC error 或 isError 时误报成功。不得记录请求原文、报价或响应正文 |
| 查看合作说明后再点技术接入 | 说明页浏览一次，技术接入跳转一次。仅按白名单传递来源和活动 | 两次技术申请或一次患者转诊 |
| 分别选择业务合作、患者咨询、独立使用 | 业务合作跳转与患者咨询跳转各计其类。独立使用无需跳转 | 技术接入与业务咨询互算。跳转直接记作已受理 |
| 测试方在 Care 测试环境提交、重复发送并完成受理 | Care 内部按请求去重，区分提交、人工受理、院方回执。仅在获准范围内输出按渠道与任务分组的汇总 | 生产造单、重复受理、跨站跟踪个人，或将病例及请求标识回传公开站 |

按固定的来源、活动、通用任务代码与结果类别做联合汇总，使用受控值，避免自由文本。测试流量独立计数。样本太少时不公开细分。每周人工复核伙伴复用与院方回执，未知来源单列。不要用汇总事件相除估算独立访客转化率。

## 四、维护者如何复查

在干净工作树中按 [CI](../.github/workflows/ci.yml) 安装 Python 依赖 pyyaml、jsonschema、markdown，并使用 Node.js 22。站点生成器会重建整个 docs 目录，长期项目文档保留在 project 目录。

```bash
python3 scripts/validate.py
python3 scripts/check_freshness.py --fail-on-warn
node mcp/test.mjs
python3 mcp/build.py
python3 scripts/build_site.py
git diff --exit-code -- mcp/dist docs
```

本次核对时，35 项均有两份示例文件。[结构校验](../scripts/validate.py)检查章节、元数据、文件数量与机构数据格式。[时效检查](../scripts/check_freshness.py)检查日期阈值。二者都不能代替院方核实、跨客户端执行或医学审核。后续修订应在 PR 中附虚构输入、预期输出、实测偏差与复测结果。
