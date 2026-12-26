# NEXA Medical Travel Skills · 跨境医疗旅游 Skills 库

> **Longevity as a Choice.** An open-source library of AI Skills that helps cross-border medical travel professionals guide international patients to the right doctors, hospitals and treatments in China.
>
> 一套开源的 AI Skills，帮助跨境医疗从业人员为国际患者找到中国合适的医生、医院与治疗方案，并精准、及时地完成赴华就医。

Maintained by **[NEXA Longevity](https://nxlongevity.com)** · Site: <https://skills.nxlongevity.com>

---

## 60 秒快速上手 · Quick Start (3 Ways)

### 1. 浏览器免费可视化工具（零安装，面向患者与跨境医疗顾问）
- **[来华就医免签/签证自查器 · China Medical Visa Checker](https://skills.nxlongevity.com/?utm_source=github&utm_medium=readme&utm_campaign=quick_start&tool=visa_entry_options#playground)** — 实时核查 49 国免签（延至 2028 年底）、240 小时过境与就医目的风险。
- **[医院报价逐项漏项对比器 · Hospital Quote Comparator](https://skills.nxlongevity.com/?utm_source=github&utm_medium=readme&utm_campaign=quick_start&tool=compare_quotes#playground)** — 逐项标出包含、排除、未定价与漏项（零编造价格）；也可先看 [Case 02 端到端回放](https://skills.nxlongevity.com/?utm_source=github&utm_medium=readme&utm_campaign=skillset_launch&utm_content=quote_demo#trace)。
- **[八大卓越专科医院检索与资质核验 · Hospital & Credential Checker](https://skills.nxlongevity.com/?utm_source=github&utm_medium=readme&utm_campaign=quick_start&tool=hospital_search#playground)** — 67 家权威医院官方来源与卫健委/药监局核验渠道。

### 2. 一行命令安装到 AI Agent（Claude Code / Cursor / Codex / OpenClaw）
```bash
# 安装全部 35 个 Skills（skills.sh / Agent Skills 标准）
npx skills add NEXALongevity/skillset

# 一行接入免费只读远程 MCP（11 个实时工具，免登录）
claude mcp add --transport http nexa-travel https://mcp.nxlongevity.com/mcp

# 或在 Claude Code 内通过插件市场安装（含全部 Skills + MCP）
/plugin marketplace add NEXALongevity/skillset
/plugin install nexa-medical-travel@nexa-skillset
```

### 3. ChatGPT Custom GPT / OpenAPI 3.1 直连
- 直接在 ChatGPT GPT Actions 中 **Import from URL**：`https://mcp.nxlongevity.com/openapi.json`（免登录只读，见 [3 分钟上架模板](templates/chatgpt-custom-gpt.md)）。
- 反馈与需求：欢迎在 [Issue #25](https://github.com/NEXALongevity/skillset/issues/25) 提交真实流程问题，或查看 [增长与生态分发手册](growth/GROWTH_PLAYBOOK.md)。

## 适用对象 · Who it is for

- 跨境医疗从业人员与医疗顾问（首要使用者）
- 国际患者及家属、中国医生与医疗机构、海外合作伙伴
- 在 Claude、ChatGPT、Cursor、Codex 等 AI 工具中调用 Skills 与 MCP 的开发者

## Skills（共 35 个）

| 阶段 Stage | Skill | 目录 Directory | 版本 | MCP |
|---|---|---|---|---|
| 了解 Learn | 中医康养目的地 TCM & Wellness Destinations | `skills/tcm-wellness-destinations` | v0.2 |  |
| 了解 Learn | 中国医疗体系导览 China Healthcare Guide | `skills/china-healthcare-guide` | v0.1 |  |
| 了解 Learn | 医生与机构档案查询 Hospital & Doctor Lookup | `skills/hospital-lookup` | v0.1 |  |
| 了解 Learn | 治疗方案对比 Treatment Option Comparison | `skills/treatment-comparison` | v0.2 |  |
| 评估 Assess | 中医体质辨识 TCM Body Constitution Self-Assessment | `skills/tcm-constitution` | v0.2 |  |
| 评估 Assess | 体检报告解读 Check-up Report Explainer | `skills/checkup-report-explainer` | v0.2 |  |
| 评估 Assess | 初步需求评估 Initial Needs Assessment | `skills/needs-assessment` | v0.1 |  |
| 评估 Assess | 病历整理与医学翻译 Medical Record Summary & Translation | `skills/medical-record-summary` | v0.1 |  |
| 评估 Assess | 病历翻译 Medical Record Translation | `skills/medical-record-translation` | v0.2 |  |
| 评估 Assess | 第二诊疗意见准备 Second Opinion Preparation | `skills/second-opinion-prep` | v0.3 |  |
| 评估 Assess | 长寿与生物年龄评估 Longevity & Biological Age Assessment | `skills/longevity-bioage` | v0.2 |  |
| 匹配 Match | 医生与方案匹配 Doctor & Treatment Matching | `skills/doctor-matching` | v0.1 |  |
| 匹配 Match | 医生与机构资质核验 Doctor & Facility Credential Check | `skills/credential-verification` | v0.2 | ★ MCP |
| 匹配 Match | 医生号源查询与预约 Specialist Appointment Booking | `skills/appointment-booking` | v0.2 |  |
| 匹配 Match | 医美项目对比与资质核验 Aesthetic Procedure Comparison & Verification | `skills/aesthetics-compare-verify` | v0.2 | ★ MCP |
| 匹配 Match | 报价单生成 Quote Builder | `skills/quote-builder` | v0.2 |  |
| 匹配 Match | 费用预估与比价 Cost Estimate & Quote Comparison | `skills/cost-estimate` | v0.3 | ★ MCP |
| 匹配 Match | 远程会诊安排 Teleconsultation Coordination | `skills/teleconsult-coordination` | v0.2 |  |
| 就医 Travel | 在华就医实用指南 Practical Guide to Care in China | `skills/china-practical-guide` | v0.2 |  |
| 就医 Travel | 家属陪同指南 Family Companion Guide | `skills/family-companion-guide` | v0.2 |  |
| 就医 Travel | 签证与入境政策查询 Visa & Entry Policy Lookup | `skills/visa-entry-policy` | v0.2 | ★ MCP |
| 就医 Travel | 签证与行程规划 Visa & Itinerary Planning | `skills/visa-itinerary` | v0.1 |  |
| 就医 Travel | 来华支付准备 Payment Readiness for Visitors to China | `skills/china-payment-readiness` | v0.1 |  |
| 就医 Travel | 跨境支付与保险理赔 Cross-border Payment & Insurance Claims | `skills/payment-insurance-claims` | v0.2 |  |
| 康复 Recover | 回国随访交接 Return-home Follow-up Handover | `skills/return-followup-handover` | v0.2 |  |
| 康复 Recover | 慢病随访 Chronic Care Follow-up | `skills/chronic-care-followup` | v0.2 |  |
| 康复 Recover | 术后康复行程 Post-operative Recovery Itinerary | `skills/post-op-recovery-itinerary` | v0.2 |  |
| 康复 Recover | 营养与运动 Nutrition & Exercise Planning | `skills/nutrition-exercise` | v0.2 |  |
| 全程 All | 合作医院尽职调查 Partner Hospital Due Diligence | `skills/partner-hospital-due-diligence` | v0.2 |  |
| 全程 All | 合同风险检查 Contract Risk Check | `skills/contract-risk-check` | v0.2 |  |
| 全程 All | 合规与风险检查 Compliance & Risk Check | `skills/compliance-check` | v0.1 |  |
| 全程 All | 多语言沟通 Multilingual Communication | `skills/multilingual-communication` | v0.1 |  |
| 全程 All | 多语言沟通话术 Multilingual Communication Scripts | `skills/multilingual-scripts` | v0.2 |  |
| 全程 All | 案例记录与复盘 Case Record & Review | `skills/case-review` | v0.2 |  |
| 全程 All | 药物与保健品相互作用 Drug & Supplement Interaction Check | `skills/drug-supplement-interactions` | v0.2 |  |

睡眠管理由易见康按自身节奏推进，不在本库范围内。

## MCP · 实时信息与计算（v0.3.0 · 11 个工具）

Skill 引流，MCP 连接。四个只读 MCP 分端点部署在 Cloudflare，免登录，每条结果附官方来源与核实日期：

- 签证与入境政策查询：`https://mcp.nxlongevity.com/mcp/visa`
- 费用预估与比价（不含任何价格数据，只做计算与漏项检查）：`https://mcp.nxlongevity.com/mcp/cost`
- 医生与机构资质核验（知识库 + 官方核验渠道）：`https://mcp.nxlongevity.com/mcp/credentials`
- 医院/医生目录与 NEXA Care 咨询入口：`https://mcp.nxlongevity.com/mcp/directory`

```bash
claude mcp add --transport http nexa-travel https://mcp.nxlongevity.com/mcp
```

详见 [mcp/README.md](mcp/README.md) 与 [mcp/TERMS.md](mcp/TERMS.md)。

基础 MCP 与 OpenAPI 3.1 REST 接口（`https://mcp.nxlongevity.com/openapi.json`）可免登录直接使用。机构注册 MCP Key 申请入口已接通 NEXA Care：[在线申请](https://mcp.nxlongevity.com/apply) · [机构合作说明](https://skills.nxlongevity.com/partner.html) · 详见 [MCP 申请说明](mcp/README.md#applications-for-reviewed-mcp-access)。

知识库 v0.2：**八大卓越专科（Centers of Excellence）**共 81 条官方记录，见 `data/hospitals/`（其中 7 个方向取自复旦大学医院管理研究所《2023年度中国医院专科声誉排行榜》各前 10，中医方向取自国家中医药管理局 2025 年官方公布的首批 11 家双中心建设单位，不设排名）：

| 卓越专科 | 方向 ID | 权威来源 | 备注 |
|---|---|---|---|
| 肿瘤专科 | `oncology` | 复旦 2023 肿瘤学 Top 10 | 常设专科 |
| 心脑血管专科 | `cardio-cerebrovascular` | 复旦 2023 心血管病 Top 10 | 常设专科 |
| 生殖医学 | `reproductive` | 复旦 2023 生殖医学 Top 10 | 常设专科 |
| 体检与长寿医学 | `checkup-longevity` | 复旦 2023 健康管理 Top 10 | 常设专科 |
| 骨科与运动医学 | `orthopedics` | 复旦 2023 骨科 Top 10 | 常设专科 |
| 医疗美容与整形 | `aesthetics` | 复旦 2023 整形外科 Top 10 | 常设专科 |
| 中医·整合与生活方式医学 | `tcm` | 国家中医药管理局 2025 首批 11 家双中心建设单位 | 常设专科（不设排名） |
| 血液病专科（阶段重点专题） | `hematology` | 复旦 2023 血液学 Top 10 | 第 8 席·定期轮换（当前专题） |

## 使用方法 · How to use

### 方式一：零安装（推荐给跨境医疗顾问与非技术用户）
- **Claude Project 模板**：见 [templates/claude-project.md](templates/claude-project.md)（2 分钟连上实时 MCP）
- **ChatGPT Custom GPT 模板**：见 [templates/chatgpt-custom-gpt.md](templates/chatgpt-custom-gpt.md)
- **在线实时试用 MCP**：访问 <https://skills.nxlongevity.com/#playground>

### 方式二：开发者与 AI Agent
每个 Skill 是一个包含 `SKILL.md` 的目录，可直接放入 Claude Code、Claude.ai 或其他支持 Agent Skills 的工具中使用：

```bash
git clone https://github.com/NEXALongevity/skillset
cp -r skillset/skills/doctor-matching ~/.claude/skills/
```

机器可读入口（Agent-readable）：
- `https://skills.nxlongevity.com/llms.txt` · `https://skills.nxlongevity.com/llms-full.txt`
- `https://skills.nxlongevity.com/skills.json` · `https://skills.nxlongevity.com/.well-known/mcp.json`
- 系统状态与审核进度：`https://skills.nxlongevity.com/status.html`
- 机构合作与 Registered MCP Key：`https://skills.nxlongevity.com/partner.html`

## 医学声明 · Medical disclaimer

本库仅提供信息整理、解释与流程支持，**不提供诊断或治疗决策，一切以执业医生意见为准**。This library provides information and workflow support only. It does not diagnose or recommend treatment. Always follow the advice of a licensed physician.

## 许可证与署名 · License & attribution

- 代码 Code：[Apache-2.0](LICENSE)
- 知识内容 Content (`skills/**/*.md`, `data/`, `shared/`)：[CC BY 4.0](LICENSE-CONTENT)

使用或改编时请署名：**"Based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com)"**。

## 参与贡献 · Contributing

见 [CONTRIBUTING.md](CONTRIBUTING.md)。直接涉及医疗内容的 Skill 公开标注审核状态，由 NEXA Care 医生团队负责医学审核。

## 社区 · Community

- 💬 [GitHub Discussions](https://github.com/NEXALongevity/skillset/discussions)：提问、提需求、分享用法 · Q&A, ideas and show-and-tell
- 🌐 [NEXA Longevity on LinkedIn](https://www.linkedin.com/company/nxlongevity/)：全球动态与合作联系 · Global updates & partnerships
- 🌍 [全球 16 国赴华就医指南](https://skills.nxlongevity.com/guides/index.html)：新加坡、马来西亚、泰国、印尼、越南、哈萨克斯坦、乌兹别克斯坦、俄罗斯、白俄罗斯、阿联酋、沙特、卡塔尔、法国、西班牙、澳大利亚、美国
- 🤝 [机构合作与 MCP Key 入口](https://skills.nxlongevity.com/partner.html)：跨境医疗机构、转诊经纪与 AI Agent 集成
- 🎨 [品牌 Logo 与视觉源文件](assets/brand/README.md)：SVG 矢量源文件、高清 PNG 导出与 Open Graph 分享图
- 微信交流群筹建中，开放后会在这里贴二维码 · WeChat group coming soon
