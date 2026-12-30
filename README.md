# NEXA Medical Travel Skills · 跨境医疗旅游 Skills 库

> **Longevity as a Choice.** Open-source AI workflows for cross-border care, starting with China. Help coordinators prepare questions for specialists, check hospital quotes and plan follow-up with the home team.
>
> 跨境就医的开源 AI 工作流，从赴华就医开始。帮助协调员准备第二意见所需的问题、核对院方报价，并安排回国随访交接。

Maintained by **[NEXA Longevity](https://nxlongevity.com)** · Site: <https://skills.nxlongevity.com>

[项目复盘与 90 天建议 · 2026-12-26](project/review-2026-12-26.md) · [2026-12-26 内容审计与验收（当时 35 项）](project/portfolio-2026-12-26.md) · [Coordinator worksheet · EN / 中文](shared/coordinator-pilot.md) · [增长与生态分发手册](growth/GROWTH_PLAYBOOK.md) · [AI 目录提交包](growth/DIRECTORY_SUBMISSIONS.md)

---

## 60 秒快速上手 · Quick Start (3 Ways)

### 1. 浏览器免费可视化工具（零安装，仅使用虚构输入 · Fictional inputs only）
- **[Quote comparison demo · 报价对比案例回放](https://skills.nxlongevity.com/?case=2&step=2&utm_source=github&utm_medium=readme&utm_campaign=skillset_launch&utm_content=quote_demo#trace)** — 打开虚构 Case 02，逐项查看两份书面报价为何覆盖不同服务。
- **[Hospital Quote Comparator · 报价漏项对比器](https://skills.nxlongevity.com/?tool=compare_quotes&utm_source=github&utm_medium=readme&utm_campaign=skillset_launch&utm_content=quote_playground#playground)** — 浏览器可视化逐项标出包含、排除、未定价与漏项（零编造价格）。
- **[China Medical Visa Checker · 来华免签/签证自查器](https://skills.nxlongevity.com/?tool=visa_entry_options&utm_source=github&utm_medium=readme&utm_campaign=quick_start#playground)** 与 **[Hospital & Credential Checker · 医院与资质核验](https://skills.nxlongevity.com/?tool=hospital_search&utm_source=github&utm_medium=readme&utm_campaign=quick_start#playground)** — 实时查询 49 国免签（延至 2028 年底）、67 家权威参考医院与卫健委/药监局官方核验渠道。

### 2. 一行命令安装到 AI Agent（Claude Code / Cursor / Codex / OpenClaw）
```bash
# 从仓库的 39 个 Skills 中选择安装（skills.sh / Agent Skills 标准）
npx skills add NEXALongevity/skillset

# 一行接入免费只读远程 MCP（11 个实时工具，免登录）
claude mcp add --transport http nexa-travel https://mcp.nxlongevity.com/mcp

# 或在 Claude Code 内通过插件市场安装（含全部 Skills + MCP）
/plugin marketplace add NEXALongevity/skillset
/plugin install nexa-medical-travel@nexa-skillset
```

### 3. ChatGPT & Codex Plugin（新版官方插件，Custom GPTs 已于 2026-12-11 退役）与 REST 桥接
- **ChatGPT / Codex 原生插件**：仓库已内置 `plugin.json`、`mcp.json`、`.codex-plugin/plugin.json` 与 `.mcp.json`；运行 `python3 scripts/build_openai_plugin.py` 即可生成可上传 OpenAI Plugin Portal 的标准 ZIP 包（一次上架覆盖 ChatGPT Chat、Work 与 Codex 三端，详见 [ChatGPT & Codex 插件指南](templates/chatgpt-custom-gpt.md)）。
- **Coze / Dify / n8n / REST 开发者**：直接导入 OpenAPI 3.1：`https://mcp.nxlongevity.com/openapi.json`（免登录只读）。
- **[Workflow feedback · 工作流反馈](https://github.com/NEXALongevity/skillset/issues/25)**：欢迎仅提交虚构样例，反馈报价漏项或可复现案例。

## 适用对象 · Who it is for

- 跨境医疗从业人员与医疗顾问（首要使用者）
- 国际患者及家属、中国医生与医疗机构、海外合作伙伴
- 在 Claude、ChatGPT、Cursor、Codex 等 AI 工具中调用 Skills 与 MCP 的开发者

## Skills（共 39 个）

[Med123 对接说明 · Integration handoff](project/med123-handoff.md)

**Med123 公开检索** · 医院搜索、医院档案和按专科查医院共用 `hospital_search`。先查 `tools/list`，再显式选择 `catalog: "med123-public"`。需要官网时，在名称、城市或专科检索中加 `website_only: true`，也可[直接查询机构官网](https://skills.nxlongevity.com/?lang=zh#institutions)。仅返回[公开目录](https://med123.nxlongevity.com/zh/)的机构层信息和出处，最多三条。院区、国际接诊和实际服务需另行核实。受限视图单独授权。[术语库 v1.3.0](skills/medical-terminology/SKILL.md) 核对 28 个中英文通用称谓。

Med123 public discovery, profiles and specialty lookup share one MCP tool. Select `med123-public` explicitly for up to three institution-level references. Add `website_only: true` to a name, city or specialty search to [find institutions with listed websites](https://skills.nxlongevity.com/?lang=en#institutions). Restricted records require separate access. The terminology workflow verifies 28 Chinese and English labels locally.

单项版本以各目录的 `SKILL.md` 为准，完整版本见[机器可读目录](docs/skills.json)。MCP 服务和 GitHub Release 另行编号。

| 阶段 Stage | Skill | 目录 Directory | 版本 | MCP |
|---|---|---|---|---|
| 了解 Learn | 中医康养目的地 TCM & Wellness Destinations | `skills/tcm-wellness-destinations` | v0.1 |  |
| 了解 Learn | 中国医疗体系导览 China Healthcare Guide | `skills/china-healthcare-guide` | v0.1 |  |
| 了解 Learn | 医院查询兼容入口 Hospital Lookup Router | `skills/hospital-lookup` | v0.2.0 |  |
| 了解 Learn | 医院搜索 Hospital Search | `skills/hospital-search` | v0.1.0 | ★ MCP |
| 了解 Learn | 医院档案 Hospital Profile | `skills/hospital-profile` | v0.1.0 | ★ MCP |
| 了解 Learn | 按专科查医院 Specialty Search | `skills/specialty-search` | v0.1.0 | ★ MCP |
| 了解 Learn | 治疗方案对比 Treatment Option Comparison | `skills/treatment-comparison` | v0.1 |  |
| 评估 Assess | 中医体质辨识 TCM Body Constitution Self-Assessment | `skills/tcm-constitution` | v0.1 |  |
| 评估 Assess | 体检报告解读 Check-up Report Explainer | `skills/checkup-report-explainer` | v0.1 |  |
| 评估 Assess | 初步需求评估 Initial Needs Assessment | `skills/needs-assessment` | v0.1 |  |
| 评估 Assess | 病历整理与医学翻译 Medical Record Summary & Translation | `skills/medical-record-summary` | v0.1 |  |
| 评估 Assess | 病历翻译 Medical Record Translation | `skills/medical-record-translation` | v0.1 |  |
| 评估 Assess | 第二诊疗意见准备 Second Opinion Preparation | `skills/second-opinion-prep` | v0.3 |  |
| 评估 Assess | 长寿与生物年龄评估 Longevity & Biological Age Assessment | `skills/longevity-bioage` | v0.1 |  |
| 匹配 Match | 候选医院与待确认事项 Hospital Options and Open Questions | `skills/doctor-matching` | v0.2.0 |  |
| 匹配 Match | 医生与机构资质核验 Doctor & Facility Credential Check | `skills/credential-verification` | v0.1 | ★ MCP |
| 匹配 Match | 医生号源查询与预约 Specialist Appointment Booking | `skills/appointment-booking` | v0.1 |  |
| 匹配 Match | 医美项目对比与资质核验 Aesthetic Procedure Comparison & Verification | `skills/aesthetics-compare-verify` | v0.1 | ★ MCP |
| 匹配 Match | 报价单生成 Quote Builder | `skills/quote-builder` | v0.1 |  |
| 匹配 Match | 费用预估与比价 Cost Estimate & Quote Comparison | `skills/cost-estimate` | v0.3 | ★ MCP |
| 匹配 Match | 远程会诊安排 Teleconsultation Coordination | `skills/teleconsult-coordination` | v0.1 |  |
| 就医 Travel | 在华就医实用指南 Practical Guide to Care in China | `skills/china-practical-guide` | v0.2 |  |
| 就医 Travel | 家属陪同指南 Family Companion Guide | `skills/family-companion-guide` | v0.2 |  |
| 就医 Travel | 签证与入境政策查询 Visa & Entry Policy Lookup | `skills/visa-entry-policy` | v0.1 | ★ MCP |
| 就医 Travel | 签证与行程规划 Visa & Itinerary Planning | `skills/visa-itinerary` | v0.1 |  |
| 就医 Travel | 来华支付准备 Payment Readiness for Visitors to China | `skills/china-payment-readiness` | v0.1 |  |
| 就医 Travel | 跨境支付与保险理赔 Cross-border Payment & Insurance Claims | `skills/payment-insurance-claims` | v0.2 |  |
| 康复 Recover | 回国随访交接 Return-home Follow-up Handover | `skills/return-followup-handover` | v0.1 |  |
| 康复 Recover | 慢病随访 Chronic Care Follow-up | `skills/chronic-care-followup` | v0.1 |  |
| 康复 Recover | 术后康复行程 Post-operative Recovery Itinerary | `skills/post-op-recovery-itinerary` | v0.1 |  |
| 康复 Recover | 营养与运动 Nutrition & Exercise Planning | `skills/nutrition-exercise` | v0.1 |  |
| 全程 All | 合作医院尽职调查 Partner Hospital Due Diligence | `skills/partner-hospital-due-diligence` | v0.1 |  |
| 全程 All | 合同风险检查 Contract Risk Check | `skills/contract-risk-check` | v0.1 |  |
| 全程 All | 合规与风险检查 Compliance & Risk Check | `skills/compliance-check` | v0.1 |  |
| 全程 All | 医疗专业术语库 Medical Terminology Dictionary | `skills/medical-terminology` | v1.3.0 |  |
| 全程 All | 多语言沟通 Multilingual Communication | `skills/multilingual-communication` | v0.1 |  |
| 全程 All | 多语言沟通话术 Multilingual Communication Scripts | `skills/multilingual-scripts` | v0.1 |  |
| 全程 All | 案例记录与复盘 Case Record & Review | `skills/case-review` | v0.1 |  |
| 全程 All | 药物与保健品相互作用 Drug & Supplement Interaction Check | `skills/drug-supplement-interactions` | v0.1 |  |

睡眠管理由易见康按自身节奏推进，不在本库范围内。

## MCP · 实时信息与计算（v0.3.0 · 11 个工具）

四个只读 MCP 分端点部署在 Cloudflare，基础工具免登录。使用公开资料时请核对来源与日期，费用计算仅基于输入。请勿上传病历、原始报价文件或个人信息。

- 签证与入境政策查询：`https://mcp.nxlongevity.com/mcp/visa`
- 费用预估与比价（不含任何价格数据，只做计算与漏项检查）：`https://mcp.nxlongevity.com/mcp/cost`
- 医生与机构资质核验（知识库 + 官方核验渠道）：`https://mcp.nxlongevity.com/mcp/credentials`
- 医院/医生目录与 NEXA Care 咨询入口：`https://mcp.nxlongevity.com/mcp/directory`

```bash
claude mcp add --transport http nexa-travel https://mcp.nxlongevity.com/mcp
```

详见 [mcp/README.md](mcp/README.md) 与 [mcp/TERMS.md](mcp/TERMS.md)。

基础 MCP 与 OpenAPI 3.1 REST 接口（`https://mcp.nxlongevity.com/openapi.json`）可免登录直接使用。机构与开发者可[申请 MCP 接入](https://mcp.nxlongevity.com/apply)，提交后由人工审核，获批与开通分开处理，仅填写业务信息。另有[机构合作咨询](https://care.nxlongevity.com/become-a-partner)与[患者服务申请](https://care.nxlongevity.com/start)。详见 [MCP 申请说明](mcp/README.md#applications-for-reviewed-mcp-access)。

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

### 方式一 · 零安装（推荐给跨境医疗顾问与非技术用户）

- **ChatGPT & Codex Plugin 接入指南**：见 [templates/chatgpt-custom-gpt.md](templates/chatgpt-custom-gpt.md)（原生 Skills + 远程 MCP，已替代退役的 Custom GPTs）
- **Claude Project 模板**：见 [templates/claude-project.md](templates/claude-project.md)
- **在线实时试用可视化工具**：访问 <https://skills.nxlongevity.com/#playground>

### 方式二 · 开发者与 AI Agent

每个 Skill 都有独立的 `SKILL.md`。请先检查所选客户端的安装方式，以及该 Skill 依赖的其他目录、数据和工具。可先在本地查看虚构样例。下面以 [Claude Code 的项目目录](https://code.claude.com/docs/en/skills)为例，安装第二意见准备模板，不覆盖已有版本。

```bash
git clone https://github.com/NEXALongevity/skillset
cd skillset
cat shared/coordinator-pilot.md
mkdir -p .claude/skills
if [ ! -e .claude/skills/second-opinion-prep ]; then
  cp -R skills/second-opinion-prep .claude/skills/
fi
```

机器可读入口（Agent-readable）

- `https://skills.nxlongevity.com/llms.txt` · `https://skills.nxlongevity.com/llms-full.txt`
- `https://skills.nxlongevity.com/skills.json` · `https://skills.nxlongevity.com/.well-known/mcp.json`
- 系统状态与审核进度：`https://skills.nxlongevity.com/status.html`
- Registered MCP Key 申请说明：`https://skills.nxlongevity.com/partner.html`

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
- 🤝 [机构合作](https://care.nxlongevity.com/become-a-partner) · [MCP Key 申请说明](https://skills.nxlongevity.com/partner.html)
- 🎨 [品牌 Logo 与视觉源文件](assets/brand/README.md)：SVG 矢量源文件、高清 PNG 导出与 Open Graph 分享图
- 微信交流群筹建中，开放后会在这里贴二维码 · WeChat group coming soon
