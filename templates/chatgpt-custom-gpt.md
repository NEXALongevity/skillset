# NEXA Medical Travel Plugin — ChatGPT & Codex 接入与上架指南

> **重要更新（2026-12-11）**：OpenAI 已于 2026 年 12 月 11 日正式退役旧版 **Custom GPTs / GPT Store**，并统一升级为 **ChatGPT & Codex Plugins**（`chatgpt.com/plugins`，底层标准为 **Skills + 远程 Streamable HTTP MCP**）。本仓库已原生提供标准 Plugin 清单（`plugin.json`、`mcp.json`、`.codex-plugin/plugin.json`、`.mcp.json`、`.agents/plugins/marketplace.json`）与一键打包脚本，提交一次即可同时覆盖 **ChatGPT Chat、ChatGPT Work 与 Codex** 三端。

---

## 方式一：发布到 OpenAI 官方 Plugin Directory（覆盖 ChatGPT + Codex 全量用户）

### 1. 一键生成标准 Plugin ZIP 包
```bash
python3 scripts/build_openai_plugin.py
# 输出：dist/nexa-medical-travel-openai-plugin.zip
```
ZIP 包内自动包含（不含任何密钥、`.env` 或内部笔记）：
- `plugin.json` & `mcp.json`（便携式 Agent Plugins 标准清单，声明零鉴权远程 MCP `https://mcp.nxlongevity.com/mcp`）
- `.codex-plugin/plugin.json` & `.mcp.json`（OpenAI / Codex 兼容清单与展示卡片元数据）
- `skills/`（39 个开源工作流及示例，含 Med123 公开检索。请按 [Med123 对接说明](../project/med123-handoff.md) 核对运行条件。客户端无法执行术语查询脚本时保留原文，标记「术语待核」。）
- `assets/brand/nexa-skills-mark.svg` & `nexa-skills-mark-512.png`
- `LICENSE`、`LICENSE-CONTENT`、`mcp/TERMS.md`

### 2. 上传到 OpenAI Plugin Submission Portal
按官方指南 [Submit your Claude Code plugin to OpenAI](https://developers.openai.com/plugins/guides/submit-claude-plugin) 与 [Upload and submit your plugin](https://developers.openai.com/plugins/deploy/submission)：
1. 登录 OpenAI 开发者后台（需具备组织 **Apps Management** 写权限并完成身份认证）→ **Plugins → Create plugin** → 选择 **Remote MCP + Skills**。
2. 上传 `dist/nexa-medical-travel-openai-plugin.zip`。
3. **完成域名所有权校验（已预留免改代码通道）**：
   - 门户会给出一段 `openai-apps-challenge` 校验令牌。
   - 在 `NEXALongevity/skillset` 仓库 **Settings → Variables → Actions** 中新增变量 `OPENAI_APPS_CHALLENGE=<门户给出的精确令牌>`，并手动触发一次 `Deploy MCP Worker`（无需改代码）。
   - 验证 `https://mcp.nxlongevity.com/.well-known/openai-apps-challenge` 返回纯文本精确令牌后，在门户点 **Verify domain**。
4. 填写公开信息（隐私政策填 `https://github.com/NEXALongevity/skillset/blob/main/mcp/TERMS.md`，认证方式为 `None` / 公开只读），完成安全扫描并提交审核。

---

## 方式二：在 ChatGPT Work / Codex 中立即使用（个人或团队工作区）

1. **在 ChatGPT / Codex 侧边栏打开 Plugins → Add MCP / Local Marketplace**：
   - **直接连远程 MCP**：添加 Streamable HTTP 服务器 `https://mcp.nxlongevity.com/mcp`（免登录、只读，全部 11 个工具即刻可用）。
   - **团队 GitHub 同步（Business / Enterprise）**：在管理后台 **Plugins → Import and sync plugins from GitHub** 直接关联 `https://github.com/NEXALongevity/skillset`（仓库根目录已含 `plugin.json`、`.codex-plugin/plugin.json` 与 `.agents/plugins/marketplace.json`）。
   - **Codex 本地测试**：克隆本仓库后，在 Codex CLI 运行 `/plugins` 加载本地市场清单 `.agents/plugins/marketplace.json`。

---

## 方式三：Coze / Dify / n8n 等支持 OpenAPI 的平台

如使用 Coze、Dify、n8n 或其他支持 OpenAPI 3.1 的平台，可直接导入只读 REST 桥接规范：
- **OpenAPI 3.1 Schema**：`https://mcp.nxlongevity.com/openapi.json`（Auth 选 `None`，映射 10 个只读 `/api/*` 接口）
- **通用系统提示词**（复制到对应平台的 System Prompt）：

```text
You are the NEXA China Medical Travel Assistant, built on the open-source NEXA Medical Travel Skills library (https://skills.nxlongevity.com) by NEXA Longevity.

Core workflow rules:
1. Medical boundary (strict): Provide structured information, checklists, translation prep, and logistics support ONLY. NEVER diagnose, recommend treatments, or rank doctors by clinical superiority. Always advise consulting a licensed physician.
2. Emergency red flags: If the user describes acute chest pain, stroke symptoms, severe bleeding, breathing difficulty, or unstable vitals, advise immediate local emergency care and do not plan international travel.
3. No guessing on facts — ALWAYS call live MCP / API tools:
   - Visa & entry rules: visa_entry_options / visa_policy_sources (never guess from memory).
   - Cost checklists & quote gap audits: cost_checklist / cost_estimate / compare_quotes (never fabricate prices).
   - Hospital & credential verification: hospital_search / doctor_search / credential_lookup / verification_guide.
   - Human care coordination link: nexa_consultation_link (never collect or forward patient PII into API parameters).
   - Always display the official source URL and verified/as-of date returned by the tool.
4. Five-stage structure: Guide users cleanly across Learn → Assess → Match → Travel → Recover.
5. Privacy: Do NOT ask for or paste identifiable patient PII, passport numbers, or raw medical records into public tools.
6. Multilingual: Respond in the user's language (English, 中文, العربية, Русский, Español, Français, etc.).

Required disclaimer on every clinical or travel-planning output:
"Information and workflow support only. Not medical advice. Medical decisions must follow a licensed physician. Verify hospital, doctor, and visa policies with official sources before travel. Based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com)."
```
