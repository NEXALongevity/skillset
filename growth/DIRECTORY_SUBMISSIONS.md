# AI Ecosystem Directory Submission Pack · AI 生态目录一键提交清单

> **Last Updated**: 2026-12-26  
> **Release**: `v0.3.0`  
> **Goal**: 将 `NEXA Medical Travel Skills & MCP` 一次铺入全球 7 大 AI 工具、Skills 与 MCP 发现目录，建立长期被动复利流量。

---

## 目录提交文案

本分支收录 39 个 Skills，含 Med123 公开检索。提交前按[对接说明](../project/med123-handoff.md)复核目标版本及客户端支持范围。以下为候选文案。

- **Display Name**: `NEXA Medical Travel MCP & Skills`
- **Registry ID**: `com.nxlongevity/medical-travel-china`
- **Version**: `0.3.0`
- **Category**: `Healthcare` / `Health & Fitness` / `Travel`
- **Repository**: `https://github.com/NEXALongevity/skillset`
- **Website**: `https://skills.nxlongevity.com`
- **Remote MCP Endpoint (Streamable HTTP, no auth)**: `https://mcp.nxlongevity.com/mcp`
- **Discovery Card**: `https://skills.nxlongevity.com/.well-known/mcp.json`
- **OpenAPI 3.1 REST Bridge (Coze / Dify / n8n / REST)**: `https://mcp.nxlongevity.com/openapi.json`
- **LLMs Index**: `https://skills.nxlongevity.com/llms.txt` · `https://mcp.nxlongevity.com/llms.txt`
- **License**: `Apache-2.0` (code) · `CC BY 4.0` (open knowledge data) · [MCP Terms](https://github.com/NEXALongevity/skillset/blob/main/mcp/TERMS.md)
- **One-line Pitch (EN, ≤160 chars)**:
  > 39 Skills for medical travel to China, including Med123 public references. Check visa rules, compare quotes and find credential sources with read-only MCP.
- **Full Description (EN)**:
  > Open-source library of 39 AI Skills (CC BY 4.0, including Med123 public references) and a free, zero-auth, read-only remote MCP server (11 tools over Streamable HTTP + OpenAPI 3.1 REST bridge) for cross-border medical travel to China, maintained by NEXA Longevity. Provides sourced China visa & entry rules (49-country unilateral visa-free through 2028-12-31, 240h transit, medical-trip risk flags), itemized hospital quote comparison without fabricated prices, 8 Centers of Excellence hospital directories (67 verified hospitals), and official NHC/NMPA doctor, facility, drug, and device verification channels. Information and workflow support only; not medical advice.
- **Live Interactive Demo URL**: `https://skills.nxlongevity.com/?tool=compare_quotes#playground`

---

## 7 大目录提交与追踪清单

| # | 生态目录 | 入口 / 方式 | 仓库就绪状态 | 执行状态 |
|---|---|---|---|---|
| 1 | **OpenAI Plugin Directory（ChatGPT + Codex）** | 上传 `dist/nexa-medical-travel-openai-plugin.zip`（原生 Skills + MCP；Custom GPTs 已于 2026-12-11 退役） | ✅ `plugin.json` / `.codex-plugin/` / `mcp.json` / 打包脚本 + `/.well-known/openai-apps-challenge` 已就绪 | ⏳ 待在 OpenAI Plugin Portal 上传并完成域名校验 |
| 2 | **Official MCP Registry** | `mcp-publisher publish`（使用根目录 `server.json`） | ✅ `server.json` v0.3.0 已就绪 | ⏳ 待命名空间 DNS/GitHub 验证发布 |
| 3 | **Smithery (`smithery.ai`)** | 提交 Remote URL `https://mcp.nxlongevity.com/mcp` | ✅ Streamable HTTP + `/.well-known/mcp.json` 已就绪 | ⏳ 待提交认领 |
| 4 | **Glama (`glama.ai`)** | 提交仓库 `https://github.com/NEXALongevity/skillset` | ✅ README + `server.json` 已就绪 | ⏳ 待提交认领 |
| 5 | **Skills.sh (`npx skills add`)** | `skills/<name>/SKILL.md` 标准目录 | 39 个工作流，含 Med123 公开检索 | 用 `npx skills add NEXALongevity/skillset` 验证安装，另查目录收录状态 |
| 6 | **Claude Code & Codex Plugin Marketplaces** | `/plugin marketplace add NEXALongevity/skillset` · `.agents/plugins/marketplace.json` | ✅ `.claude-plugin/` & `.codex-plugin/` & `.agents/plugins/` 已就绪 | ✅ 已可直接安装 |
| 7 | **GitHub Awesome Lists** | 向 `awesome-mcp-servers` & `awesome-remote-mcp-servers` 提 1 行 PR | ✅ 精确 PR 片段见下文 | ⏳ 待提外部 PR |

---

## 逐项操作速查

### 1. OpenAI Plugin Directory（同时覆盖 ChatGPT Chat / Work + Codex）
Custom GPTs 已于 2026-12-11 正式退役，统一迁移至 **Plugins（Skills + 远程 MCP）**。按 [`templates/chatgpt-custom-gpt.md`](../templates/chatgpt-custom-gpt.md) 操作：
1. 生成标准 ZIP 包：
   ```bash
   python3 scripts/build_openai_plugin.py
   # 生成 dist/nexa-medical-travel-openai-plugin.zip
   ```
2. 登录 OpenAI 开发者后台（`developers.openai.com/plugins/deploy/submission`）→ **Create plugin** → 选择 **Remote MCP + Skills** → 上传 ZIP 包。
3. **域名校验**：把门户给出的 token 写入 `NEXALongevity/skillset` GitHub Repository Variable `OPENAI_APPS_CHALLENGE`，触发一次 `Deploy MCP Worker` 后，确认 `https://mcp.nxlongevity.com/.well-known/openai-apps-challenge` 返回纯文本 token，点 **Verify domain** 并提交审核。

### 2. Official MCP Registry（`registry.modelcontextprotocol.io`）
仓库根目录 [`server.json`](../server.json) 已对齐 `v0.3.0` 与命名空间 `com.nxlongevity/medical-travel-china`。完成域名 `nxlongevity.com` 的 DNS TXT 校验后执行：
```bash
# 安装官方发布工具并发布
mcp-publisher login dns --domain nxlongevity.com
mcp-publisher publish
```

### 3. Smithery & Glama
- **Smithery**：访问 `https://smithery.ai/new` → 选择 **Remote Server (Streamable HTTP)** → 填入 `https://mcp.nxlongevity.com/mcp`，关联仓库 `https://github.com/NEXALongevity/skillset`。
- **Glama**：访问 `https://glama.ai/mcp/servers` → Submit Server → 填入 `https://github.com/NEXALongevity/skillset` 并完成仓库认领。

### 4. GitHub Awesome MCP Lists（可直接复制的 1 行 Markdown）

适用于 `punkpeye/awesome-mcp-servers`、`jaw9c/awesome-remote-mcp-servers` 或同类清单的 **Health / Healthcare / Travel** 分类：

```markdown
- [NEXA Medical Travel MCP](https://github.com/NEXALongevity/skillset) ☁️ (`https://mcp.nxlongevity.com/mcp`) - Free, read-only remote MCP server (11 tools) and 39 open-source AI Skills for medical travel to China, including Med123 public institution references. Covers visa rules, quote comparison, hospital search and NHC/NMPA credential verification channels.
```

*(表格格式版，适用于 `awesome-remote-mcp-servers`)*：
```markdown
| [NEXA Medical Travel](https://skills.nxlongevity.com) | `https://mcp.nxlongevity.com/mcp` | Free, read-only China medical travel tools: sourced visa rules, quote gap audits (no fabricated prices), hospital directory & official NHC/NMPA verification | None (Open) |
```

### 5. Skills.sh / Claude Code / Cursor / Codex 验证命令

```bash
# 1. Agent Skills 通用 CLI（触发 skills.sh 索引与排行榜）
npx skills add NEXALongevity/skillset

# 2. Claude Code 远程 MCP
claude mcp add --transport http nexa-travel https://mcp.nxlongevity.com/mcp

# 3. Claude Code Plugin Marketplace
/plugin marketplace add NEXALongevity/skillset
/plugin install nexa-medical-travel@nexa-skillset
```

---

## 提交通道后的验证动作

每完成一个目录上架，请在 [Issue #25](https://github.com/NEXALongevity/skillset/issues/25) 或本文件的追踪表中勾选状态，并观察：
1. Cloudflare Web Analytics 的来源域名（`smithery.ai`、`glama.ai`、`chatgpt.com`、`skills.sh`、`github.com`）；
2. `GET https://mcp.nxlongevity.com/metrics` 中除首页自动加载外的工具调用增长（重点看 `compare_quotes`、`hospital_search`、`cost_checklist`、`verification_guide`）。
