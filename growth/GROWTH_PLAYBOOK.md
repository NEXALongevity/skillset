# NEXA Skills & MCP Growth Playbook · 让更多人真正用起来的增长与分发手册

> **Version**: v1.0 (2026-12-26)  
> **Scope**: `NEXALongevity/skillset` (`skills.nxlongevity.com` + `mcp.nxlongevity.com`)  
> **Audience**: NEXA 产品、运营、BD 团队及跨仓库协作 AI Agents（Codex / Claude / Antigravity）  
> **Companion Docs**: [项目复盘与 90 天试验建议](../project/review-2026-12-26.md) · [2026-12-26 内容审计（当时 35 项）](../project/portfolio-2026-12-26.md) · [双语协调员试用表](../shared/coordinator-pilot.md) · [AI 生态目录提交包](DIRECTORY_SUBMISSIONS.md)

---

## 1. 核心认知：为什么「专业内容扎实」不等于「有人用」？

开源 AI Skills 与 MCP 在冷启动阶段，最常见的误区是把「内容完备度」等同于「用户采用率」。复盘上线首月行为路径，真正卡住采用率的通常不是内容深度，而是以下 **三个结构性摩擦**：

| 结构性瓶颈 | 典型表现 | 破局原则 |
|---|---|---|
| **1. 上手门槛过高** | 非技术受众（海外患者、跨境医疗协调员、诊所、TPA）不会装命令行，也不会看终端里的原始 JSON；纯文档模板要求用户手动配置，流失率 > 95%。 | **零配置直达**：网页端默认展示「人类可读的可视化卡片/对比表」，同时通过 **ChatGPT & Codex Plugin（Skills + MCP）** 一键上架官方插件目录，把首次体验压缩到 **5 秒内**。 |
| **2. AI 生态被动发现缺口** | 开发者与 AI Agent 不会凭空输入独立域名，而是通过 **ChatGPT Plugin Directory**、Official MCP Registry、Smithery、Glama、`skills.sh`、Claude Plugin Marketplace 与 `awesome-*` 列表寻找工具。 | **先占领生态入口**：垂直「跨境医疗 / 中国就医」在各大 AI 目录中几乎为零竞争蓝海，一次提交即可获得长期复利分发。 |
| **3. 首次触点过重（选择悖论）** | 「39 个工作流（含 Med123 公开检索）+ 8 大专科 + 16 国指南」适合做权威背书，但不适合做第一眼获客钩子——用户不知道先点哪一个。 | **用 3 把「尖刀场景」获客**：从现有目录选出 3 个自带搜索量与转发欲的单点工具，再自然沉淀到全套工作流与 NEXA Care 履约。 |

---

## 2. 四大高杠杆增长支柱（工程 + 产品 + 分发协同）

### 支柱一：三层零摩擦接入（覆盖全光谱用户）

| 用户层级 | 典型人群 | 最佳入口 | 接入成本 |
|---|---|---|---|
| **L1 · 零安装网页工具** | 海外患者、家属、医疗旅游顾问、医院国际部 | `skills.nxlongevity.com/#playground`（默认可视化卡片模式） | **0 秒**（打开即用） |
| **L2 · 消费级 AI 对话** | 使用 ChatGPT（Chat / Work）、Claude.ai、Coze / Dify 的非技术协调员与海外诊所 | **ChatGPT & Codex Plugin Directory**（原生 Skills + 远程 MCP，已取代 2026-12-11 退役的 Custom GPTs）+ Claude Project + OpenAPI 3.1（Coze/Dify） | **1 次点击安装** |
| **L3 · 开发者与 AI Agent** | 医疗 AI 开发者、机构自动化团队、独立 Agent 构建者 | `npx skills add NEXALongevity/skillset` · `claude mcp add` · `plugin.json` / `.codex-plugin/` / `.claude-plugin/` | **1 行命令** |

> **关键设计纪律**：网页端 Interactive Tools 默认展示**人类可读的结果卡片**（风险红绿标、逐项对比表、待问医院清单、官方来源外链），而 `Result JSON` / `RPC Request` / `Raw` 折叠在右侧开发者 Tab 中——既服务 95% 的真实业务用户，也不损失 5% 的极客透明度。

---

### 支柱二：3 把「尖刀场景」替代「全部 Skills」对外获客

所有对外文章、社媒帖、主站导流卡片与 B2B 演示，统一优先围绕以下 **3 个高频刚需切口**：

1. **B2B 效率尖刀（最高商业价值）——「医院报价逐项漏项对比」**
   - 痛点：两家医院报同一项手术总价差 30%，往往不是更便宜，而是排除了康复、复诊或 ICU 应急费。
   - 直达入口：`https://skills.nxlongevity.com/?tool=compare_quotes#playground`
   - 配套案例：`https://skills.nxlongevity.com/?case=2&step=2#trace`
   - 严守红线：**绝不编造价格**，只做逐项范围对照与漏项/混币种审计。

2. **SEO / GEO 流量尖刀（最大自然搜索量）——「49 国对华免签延至 2028 年底：赴华就医怎么避坑」**
   - 痛点：免签清单延长至 `2028-12-31`，但官方免签事由未单列医疗，且停留天数含术后康复缓冲极易超期。
   - 直达入口：`https://skills.nxlongevity.com/?tool=visa_entry_options#playground` + 16 国多语指南（`/guides/*.html`）。
   - SEO/GEO 优势：官方来源 + `as_of` 日期 + 5 语界面（ZH/EN/AR/RU/ES）+ `llms.txt` / `WebAPI` Schema，天然适配 Google 搜索与 AI 搜索引擎引用。

3. **信任背书尖刀（海外医生与机构转诊刚需）——「中国三甲医院与官方资质核验」**
   - 痛点：海外医生和患者不了解中国医院评级，也不知去哪里核验执业医师和药械真伪。
   - 直达入口：`https://skills.nxlongevity.com/?tool=hospital_search#playground` + 8 大卓越专科目录（`/specialties/*.html`）+ 卫健委/药监局官方核验指南。

---

### 支柱三：AI 生态目录全面铺设（被动复利流量）

将同一套事实源一次铺入 7 大高权重 AI 生态入口，详见配套执行清单 [`DIRECTORY_SUBMISSIONS.md`](DIRECTORY_SUBMISSIONS.md)：

1. **OpenAI ChatGPT & Codex Plugin Directory**（`chatgpt.com/plugins`，原生 Skills + 远程 MCP，运行 `python3 scripts/build_openai_plugin.py` 生成上传包，一次上架覆盖 ChatGPT Chat / Work / Codex 三端）
2. **Official MCP Registry**（`server.json` v0.3.0）
3. **Smithery**（`https://mcp.nxlongevity.com/mcp`）
4. **Glama**（`https://github.com/NEXALongevity/skillset`）
5. **Cline / Cursor / Codex Community Marketplaces**（根目录 `plugin.json` + `.agents/plugins/marketplace.json`）
6. **GitHub `awesome-mcp-servers` & `awesome-remote-mcp-servers`**（Health 分类 PR）
7. **Agent Skills 生态**：`skills.sh`（`npx skills add NEXALongevity/skillset`）+ Claude Code Plugin Marketplace（`.claude-plugin/marketplace.json`）

---

### 支柱四：B2B 种子协调员冷启动 + 主站导流闭环

1. **先送免费工具，再谈深度合作（对齐 NEXA Care B2B2C Partner 路线）**
   - 筛选 10–20 家海外医疗旅游中介、诊所协调员、保险 TPA 或合作医院国际部。
   - 首次触达**不推销付费**，直接赠送「3 件套免费工具包」：
     1. 网页版免签自查 + 报价对比直达链接（带专属渠道 `utm_source`）
     2. ChatGPT / Codex 官方插件安装链接（或双语院方回函试用表 `shared/coordinator-pilot.md`）
     3. 1 页目标语种（EN / AR / RU / ES）快速上手卡
   - 请对方用真实脱敏/虚构询盘试跑一次，收集反馈回到 [Issue #25](https://github.com/NEXALongevity/skillset/issues/25) 迭代，顺理成章转化为机构注册 MCP Key 与 NEXA Care 合作伙伴。

2. **释放 `nxlongevity.com` 主站与跨站点互链**
   - 主站每一篇跨境就医/专科/签证文章的**文章中部（非仅文末）**嵌入「免费在线试跑」卡片，带标准 UTM 参数（`utm_source=nexa_website&utm_campaign=...&tool=...`）直达对应工具。
   - `mcp.nxlongevity.com` 所有工具返回均附标准 `attribution`（官网 Skills、中国医疗目录、NEXA Care 人工协调），形成「工具被调用 → 品牌被引用 → 复杂需求导流 Care」的自增长飞轮。

---

## 3. 转化漏斗与健康度指标（零 PII 原则）

所有增长复盘坚持 **零 IP、零 Cookie、零用户画像、零患者 PII**，只追踪聚合转化率：

```text
[AI 目录 / SEO / 主站 / B2B 分享]
        ↓  (utm_source / utm_campaign)
1. Pageview（进站浏览）
        ↓  目标交互率 ≥ 15%
2. Interactive Activation（Playground 动手试跑 / Trace 案例交互 / ChatGPT & Codex Plugin 调用）
        ↓  目标点击率 ≥ 5%
3. Apply / Care Click（点击 /partner.html 或 /apply，白名单透传 utm_source / utm_campaign）
        ↓
4. NEXA Care Intake（机构注册 MCP Key 申请 / 患者人工协调咨询）
```

### 30 天阶段北极星目标

| 指标 | 冷启动基线方向 | 30 天目标 |
|---|---|---|
| 已上架的 AI 生态目录数 | 0 / 7 | **≥ 6 / 7**（含 ChatGPT & Codex Plugin Directory + Official MCP Registry + skills.sh） |
| 官网主动工具交互率（`playground_run` + `trace_interact` / PV） | ~2% | **≥ 15%** |
| 每周真实外部 MCP / OpenAPI 工具调用量 | 极低 | **≥ 200 次/周**（排除首页自动加载） |
| 真实 B2B 种子协调员/机构试用数 | 0 | **≥ 10 家**（产出 ≥ 5 条真实工作流反馈） |

---

## 4. 合规与医学红线（任何增长动作不可突破）

- **医学边界**：所有工具、GPT、推广文案均明确声明「仅作信息整理与流程支持，不构成诊断或治疗建议，以执业医生意见为准」。
- **事实溯源**：不编造价格、不猜测签证、不虚构排名；所有输出必带官方来源 URL 与 `as_of` / `verified_on` 日期。
- **隐私零容忍**：所有公开接口、埋点与 `/apply` 跳转严格禁止采集、记录或透传患者姓名、护照号、联系方式、病历等 PII。
