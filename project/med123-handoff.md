# Med123 × Skillset 正式需求交接

2026-12-30 · 产品范围已确认 · P0 并行开发 · 公开机构检索接入 · 受限院区查询单独验证

Med123 为全球用户提供中国医疗资源专业搜索，也为 AI Agent 提供受控查询。用户可以先查某一专科，辨认医院与院区，再核对服务信息的出处。涉及国际接诊、转诊或申请服务时，由对应业务团队核实并承接。

**Skill 开源，数据不随 Skill 打包。** 本文确认产品分工、十项能力和优先级。受限协议 v1 已有独立的[参考服务](../integration/med123/README.md)和自动化验收，真实环境的字段与授权仍待核对。仓库中存在工作流或工具名称，不能证明已接通生产服务。

## 责任和数据边界

| 责任方 | 负责内容 | 交付边界 |
| --- | --- | --- |
| Provider | 采集、核验、维护，处理重复、变更、撤回 | 向 Med123 提供获准发布的数据。私库、内部 ID、备注和凭证对 Agent 不可见 |
| Med123 | 面向用户的搜索及受控查询 API | 筛选可用字段，提供来源、核实日期、有效期、可信度与公开标识。执行服务端权限、总量控制及防遍历 |
| Skillset | 开源工作流、MCP 工具注册、鉴权、配额与调用管理 | Agent 经 Skillset MCP 访问 Med123。仅显示有限结果，不建镜像或提供全量下载 |
| China / Care | 公开转诊指引、个案确认、人工核验和实际服务 | 将公开条件与个案清单分开。患者在授权服务渠道自行提交，搜索调用不接收病历 |

原六项需求继续有效。专业资源检索拆为医院、专科、医生及比较。国际接诊能力必须有院方服务范围和有效期证据。数据有效性核验要能说明记录从哪里来、何时核过、哪些仍待确认。转诊要求区分公开资料与个案补件。人工核验与服务申请共用 Care 入口，分别记录意图和结果。打开链接、收到申请、医院确认接诊是三个不同状态。

## 能力清单

| 优先级 | Skill | 验收重点 | 数据或服务责任方与当前进度 |
| --- | --- | --- | --- |
| P0 | [hospital-search](../skills/hospital-search/SKILL.md) | 按公开院名、城市筛选，区分同名院区，保留来源和时效 | Med123。接入公开检索和来源 |
| P0 | [hospital-profile](../skills/hospital-profile/SKILL.md) | 按前次结果选中的公开 ID 返回单一档案。身份有歧义先澄清 | Med123。接入机构档案，受限院区视图仅本地测试 |
| P0 | [specialty-search](../skills/specialty-search/SKILL.md) | 查明确专科及有依据的优势学科，区分标签和服务能力 | Med123。首版复用八个方向，细分学科映射待确认 |
| P0 | [medical-terminology](../skills/medical-terminology/SKILL.md) | 仅中英，精确匹配，原文、范围、署名、版本可追溯 | Med123 官网 v1.3.0 已发布。Skillset 有独立查询脚本 |
| P1 | hospital-compare | 按相同口径并列医院、院区、来源与时效，缺项留空，不设综合评分 | Med123。待开发 |
| P1 | doctor-search | 区分同名医生、执业机构和执业地点 | Med123。先评估已有 doctor_search 的字段与授权 |
| P1 | provider-verification | 解释来源、冲突、时效及可信度，必要时转人工 | Med123。复用 verification_guide 提供核验路径，保留实际核验状态 |
| P2 | international-patient-access | 逐院区核实接诊人群、语言、科室、渠道与时间。仅有英文网页时标未知 | Med123。待取得对应服务证据 |
| P2 | referral-requirements | 展示有来源的公开材料要求，单列院方或 Care 确认的个案补件 | China / Care。待确认各渠道材料规则 |
| P2 | care-handoff | 区分请求人工核验与发起服务申请，明确授权及回执 | Care。先复用 nexa_consultation_link 引导，不能据此声称申请成功 |

本轮复用现有 11 个 MCP 工具中的 `hospital_search` 承接三个查询工作流。`hospital-lookup` 兼容旧调用，`doctor-matching` 只整理候选和需确认的问题。旧公开快照和 Care 已发布视图保持独立，只有用户另行同意才查询，必须注明真实来源。旧结果不能充当 Med123 的验证记录。

## 术语基线

采用 [官网发布页](https://www.nxlongevity.com/terminology/) 与 [v1.3.0 发布文件](https://www.nxlongevity.com/terminology/dictionary-1.3.0.json)。28 个中英词条已完成医学审核与授权。另七种语言单独审核，通过前不自动翻译或经英语转译。[PR #35](https://github.com/NEXALongevity/skillset/pull/35) 的 v1.2.0 仅作历史草案，不作为合并和运行依据。

- 运行时仅获取固定的公开文件，在内存中验证摘要、版本、发布状态、语种、条数及复核期。仅在本地匹配一个称谓，查询词不随网络请求发送。
- 官方专名按机构公布的名称保留。简称、歧义词、未收录、来源异常或到期时保留原文并标为「术语待核」。项目用语不证明资质、等次、国际认证或个案适用性。
- 本版来源核对日为 2026-12-28，下一复核日为 2027-03-28。该日 UTC 零时起暂停自动使用，更新时重新检查授权、范围、复核期和摘要，再运行双向测试。
- [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [NOTICE](https://www.nxlongevity.com/terminology/NOTICE) · Based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com)。引用译名时保留来源及变更说明。词条授权不延伸至医院目录。

## 可上线的公开机构检索

[Med123 公开目录](https://med123.nxlongevity.com/zh/)已经提供机构检索、专科筛选及单机构出处。Skillset 的 `hospital_search` 通过内部绑定调用 Med123 公开查询服务，每次仅访问当前查询的第一页和最多三个选中条目的公开详情。未下载完整目录，未改变公开站点的快照、授权、限流和收录设置。公开检索与下节受限院区视图使用不同参数，不互相回退。

在 `/mcp/directory` 的 `tools/list` 确认能力后，经 `tools/call` 传入下列参数。只传公开机构名称、地区或专科，禁止输入患者资料。

| 目的 | hospital_search 参数 |
| --- | --- |
| 找医院 | `{"catalog":"med123-public","query":"Jishuitan","locale":"zh","limit":1}` |
| 只找有官网记录的机构 | `{"catalog":"med123-public","city":"成都","website_only":true,"locale":"zh","limit":3}` |
| 找专科 | `{"catalog":"med123-public","city":"北京","direction":"orthopedics","locale":"zh","limit":2}` |
| 查档案 | `{"catalog":"med123-public","hospital_id":"<上一步返回的 id>","locale":"zh"}` |

- `website_only` 是仅供 `med123-public` 检索使用的可选布尔值，仍须提供院名、城市或专科中的至少一项。设为 `true` 时，Med123 在[公开目录](https://med123.nxlongevity.com/search?evidence=site)先按 `evidence=site` 筛选，再由 Skillset 选取结果并核对详情。省略或设为 `false` 时不限制官网。查单一档案或查询受限目录时不传该字段。
- 以 `scope=institution` 标明机构层信息。返回 `directory_url` 和 `evidence`。政府名录的资料日期、专科索引的核对日期和官网核对日期分列。官网证据 `kind=official_website` 保留 `source_url` 和 `checked_on`（未知为 `null`）。HTTPS 可链接，仅 HTTP 的地址用纯文本显示。官网记录不能证明资质、服务能力或国际接诊。没有依据时不生成有效期、置信等级、优势学科或接诊判断。
- 无参数的 [`GET /directory/coverage`](https://mcp.nxlongevity.com/directory/coverage) 只返回 Med123 有官网记录的机构数 `website_count`、读取时间 `observed_at` 和出处 `source_url`。该数值与专科榜单存在范围重叠，不得相加或标成已核验机构数。该入口不提供机构明细。
- 公开查询以已注册密钥身份或匿名网络来源分隔。首版每个来源每分钟 8 次、每个 UTC 日 40 次及 18 个不同机构。检索每次最多 3 条，不提供翻页、批量调用或导出。匿名共用出口的请求共享限额。临时 ID 有效期最多十分钟，UTC 换日后重查。查询档案时重新读取出处，身份、证据变更或条目下架均停止展示旧档。
- [服务代码](../mcp/med123/public.mjs)只暴露内部绑定，外部入口由 Skillset 管理。短期保存当日用量、公开页面定位符和证据摘要，不保留查询文字或结果全文。当前解析固定站点的公开页面结构。来源变更、限流或无法核对时返回错误，不切换到本地快照。
- 按现有 MCP 发布流程先部署独立服务，再绑定网关。运行 `node mcp/med123/test.mjs` 做离线检查，生产环境运行 `node mcp/med123/live.mjs` 做只读回测。回退时先从网关移除 `MED123_PUBLIC` 绑定并部署，保留其他工具。

## 受限院区视图 · 协议提案 v1

**调用顺序**　Agent 先读取 `tools/list`。只有用户授权且 `hospital_search` 的输入结构声明支持 `catalog="med123"` 时，才发送一次 `tools/call`。搜索用一个以上明确条件，每次最多三条。档案仅接受前一步选中的公开标识。禁止批量调用、分页、枚举和患者输入。REST 接口不开放此目录。

| 操作 | MCP 参数示例（虚构） | Skillset 发给 Med123 的 POST JSON |
| --- | --- | --- |
| 医院检索 | `{"catalog":"med123","city":"示例市","locale":"zh"}` | `{"version":"1","operation":"search","city":"示例市","locale":"zh","limit":3}` |
| 专科检索 | `{"catalog":"med123","direction":"oncology","limit":2}` | `{"version":"1","operation":"specialty","direction":"oncology","locale":"en","limit":2}` |
| 医院档案 | `{"catalog":"med123","hospital_id":"demo-A01"}` | `{"version":"1","operation":"profile","hospital_id":"demo-A01","locale":"en"}` |

检索可组合公开院名 `query`（2–80 字符）、`city`（2–48 字符）、一个 `direction`。传方向即使用专科操作。首版沿用 [八个方向 ID](../skills/specialty-search/SKILL.md)，未覆盖的亚专科先澄清。语言限 zh、en，默认 en。单条档案禁止混入其他筛选条件。公开 ID 为 3–80 位字母、数字、下划线或连字符，以字母或数字开头，由 Med123 签发。生产环境必须限制 ID 的访问范围与有效期。

**Med123 响应样例（全为虚构）**

```json
{
  "version": "1",
  "as_of": "2026-12-30",
  "truncated": false,
  "results": [{
    "id": "demo-A01",
    "name_zh": "示例甲院",
    "name_en": "Example A Hospital",
    "city": "示例市",
    "directions": ["oncology"],
    "strengths": [],
    "source_url": "https://example.org/mock/A01",
    "verified_on": "2026-11-20",
    "valid_until": "2027-02-20",
    "confidence": "medium"
  }]
}
```

- `name_en` 可省略，无证据的优势学科使用空数组。只允许有同一来源和有效期支撑的公开字段。不得回传私有主键、内部备注、个人信息或国际接诊结论。
- `as_of` 为目录截至日期，`verified_on` 为记录核实日期。Skillset 以 UTC 日期计算 `freshness`。超过 `valid_until` 标记 expired，仅作历史线索。其他标记 current。`confidence` 用 low、medium、high 描述记录可信度。可信度分级标准由 Med123 确认。
- 缺证据、字段异常、重复 ID、超量、专科或档案 ID 不符时拒绝整次结果。无匹配保留空结果。超时、权限不足、超额等异常不自动切换旧目录，不回显上游错误。
- 仅服务器配置受控 HTTPS 入口及服务凭证。使用独立的服务授权头，附 `X-Med123-Consumer`（调用方标识的分域摘要）供限额与防遍历使用。禁止向上游转发用户令牌。上游返回 JSON，首版限 32 KiB、5 秒，不跟随重定向。

## 受限视图已验证范围

[本地联调](../integration/med123/roundtrip.py)通过真实 HTTPS 请求连接构建后的 Worker、独立的 Python 查询服务和临时 SQLite 测试库。仅网络解析、密钥与边缘存储使用测试配置。服务端只读已发布且明确允许展示的虚构记录，按调用方签发短期院区 ID。每月调用量、每分钟调用量和每月不同院区数分别受限。过期信息保留核对日期，优势学科置空。未查询、导入或导出 Provider 数据。

这套测试可验证两端是否遵循同一协议。它没有验证线上 Med123 的权限、数据质量、实际接诊能力、检索覆盖率或多节点一致性。真实环境验收前保持受控入口关闭。

## 受限视图并行开发与验收

| 责任方 | 已可独立推进 | 开放真实查询前的验收 |
| --- | --- | --- |
| Skillset | 运行 [模拟测试](../mcp/med123.test.mjs)、[术语测试](../tests/test_terminology.py) 和[打包检查](../tests/test_plugin.py) | 核对作用域、正数月额度、服务配置和限流。未授权不展示目录，任一异常都不能返回旧数据 |
| Med123 | 用上述虚构样例确认三种操作、字段、错误处理、院区映射、可信度规则及允许展示的范围 | 提供受控测试环境及短期授权，演示未发布记录不可查、ID 不可遍历、过期及撤回处理、跨请求总量控制。凭证经私密渠道交付 |
| 双方 | 对照样例逐条检查，不需要导出 Provider | 同一测试机构完成搜索、按 ID 查档、按专科核对。对无权限、超额、撤回、超时及错误来源进行反向测试，再决定是否开放 |

开发版使用 `KEYS_KV` 的 active 密钥、`med123:read` 作用域、正数月额度、`USAGE_KV`、`MED123_LIMITER`、`MED123_SEARCH_URL` 与 `MED123_SERVICE_TOKEN`。默认部署没有启用受限目录。现有用量统计与边缘限流只作前置检查，跨节点精确配额与防止目录重建仍需服务端验证。撤销作用域或移除服务配置即可关闭受控分支。

在仓库根目录离线验证，另需现有构建依赖。

```sh
python3 scripts/validate.py
python3 -m unittest discover -s tests
python3 mcp/build.py
node mcp/test.mjs
node mcp/med123.test.mjs
python3 -m unittest discover -s integration/med123
python3 integration/med123/roundtrip.py
python3 scripts/build_site.py
```
