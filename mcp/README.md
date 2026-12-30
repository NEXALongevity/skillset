# NEXA Medical Travel MCP

A free, read-only [Model Context Protocol](https://modelcontextprotocol.io) server that pairs with the Skills in this repo. "Skills attract, MCP connects": the Skills teach an agent the workflow, the MCP gives it facts that change quickly (with sources and dates) and calculations it should not do by hand.

**Endpoint:** `https://mcp.nxlongevity.com/mcp` (Streamable HTTP, stateless, JSON responses, no login)

| Path | Tools |
|---|---|
| `/mcp` | all public tools below, plus `mcp_access_application` |
| `/mcp/visa` | `visa_entry_options`, `visa_policy_sources` |
| `/mcp/cost` | `cost_checklist`, `cost_estimate`, `compare_quotes` |
| `/mcp/credentials` | `credential_lookup`, `verification_guide` |
| `/mcp/directory` | `hospital_search`, `doctor_search`, `nexa_consultation_link` |

## What each server does, and does not do

**Visa & entry policy.** Matches a nationality and stay length against China's unilateral visa-free list, the MFA mutual visa-exemption list (ordinary passports), the 240-hour transit and Hainan 30-day policies, and always returns "apply for a visa" as a fallback. Flags that published visa-free purposes do not list medical treatment, and warns when a stay crosses a policy end date. Data in [`data/visa.json`](data/visa.json), every entry linked to an official source. Nationalities not in the dataset are reported as not covered, never guessed.

**Cost estimate & quote comparison.** Holds **no prices**. It lists the cost items to ask about per direction, computes a low/high range from supplied amounts, and distinguishes priced, bundled, excluded, unpriced and missing items in comparisons. Listed totals exclude explicitly excluded items. Mixed currencies are flagged and kept separate.

**Doctor & facility credential check.** Looks a hospital up in the NEXA knowledge base (public ranking source, year, verified date) and returns the official channels to verify a doctor, facility, aesthetic scope, drug or device (NHC physician registry, NHC facility lists, NMPA database). It does not perform the official lookup itself.

**Med123 public references.** In `tools/list` check for the `med123-public` catalog of `hospital_search`. Send `{"catalog":"med123-public","query":"Jishuitan","limit":1}` via MCP, then use the selected result's `id` as `hospital_id` in the same catalog. Only the private binding to the Med123 public query service can resolve these temporary handles. It reads current public pages on demand. It never treats a name keyword as evidence or claims confirmed intake. No batch requests, public REST access to individual records or bundled directory. See [access limits](../project/med123-handoff.md).

**Institutions with websites.** For example, send `{"catalog":"med123-public","city":"成都","website_only":true,"limit":3}`. Med123 applies [the website filter](https://med123.nxlongevity.com/search?evidence=site) before Skillset selects up to three results. This optional boolean requires a public name, city or specialty. Omit it for profiles and the restricted catalog. The `official_website` evidence item carries `source_url` and a nullable `checked_on`. Link HTTPS pages and show HTTP-only addresses as plain text. A website alone establishes no service capability.

[`GET /directory/coverage`](https://mcp.nxlongevity.com/directory/coverage) takes no parameters. It returns only the count of Med123 institutions with listed websites (`website_count`), observation time (`observed_at`) and source (`source_url`). This count can overlap the specialty snapshot. Do not add the counts or treat either as a count of verified providers.

**Med123 restricted directory (staged, disabled by default).** The [P0 handoff and draft API](../project/med123-handoff.md) cover authorized MCP calls to `hospital_search` with `catalog=med123`. The gateway checks access, limits the response and returns evidence or a closed error. Provider maintains the underlying records. This path never queries Provider, Care or a snapshot directly. Run `node mcp/med123.test.mjs` with synthetic fixtures.

**Legacy hospital & doctor directory.** When the Worker has `CARE_MCP_BASE` set, `hospital_search` and `doctor_search` read Care's MCP view, which returns only published records cleared for public MCP use (public source or rights-holder permission). Until then, or if Care is unreachable, `hospital_search` falls back to the 8-center open snapshot in `data/hospitals` and `doctor_search` returns no results. Care results are covered by the [MCP Terms of Use](TERMS.md), not CC BY, and are never copied into this repository.

**NEXA consultation link.** `nexa_consultation_link` returns the NEXA Care page where the patient submits their own request. This server never receives or forwards patient information.

## Connect

Claude Code:

```bash
claude mcp add --transport http nexa-travel https://mcp.nxlongevity.com/mcp
```

Any MCP client that supports remote HTTP servers (including **ChatGPT & Codex Plugins**, Claude, Cursor): add `https://mcp.nxlongevity.com/mcp` as a Streamable HTTP server URL. To package & submit to the OpenAI Plugin Directory (ChatGPT + Codex), run `python3 scripts/build_openai_plugin.py` and see [`templates/chatgpt-custom-gpt.md`](../templates/chatgpt-custom-gpt.md). For OpenAI Portal domain verification, set GitHub repo variable `OPENAI_APPS_CHALLENGE` (served as plain text at `GET /.well-known/openai-apps-challenge`).

### REST clients, Coze, Dify & n8n (OpenAPI 3.1)

Import `https://mcp.nxlongevity.com/openapi.json` (no authentication, read-only). It maps 10 read-only tools onto `/api/visa/*`, `/api/cost/*`, `/api/credentials/*`, and `/api/directory/*`.

## Applications for reviewed MCP access

The visa, cost and verification endpoints remain public. For capabilities that require NEXA review, `mcp_access_application` provides the NEXA Care application link without accepting arguments. An applicant using a browser can use `GET /apply` once applications are enabled.

Configure `MCP_ACCESS_APPLICATION_URL` in the Worker only after the dedicated NEXA Care intake and internal review queue are ready. The destination must be on `https://care.nxlongevity.com`. When it is unset or invalid, the tool returns `unavailable` and `GET /apply` returns 503. Both entry points add `source=skillset&medium=mcp` for attribution.

Before enabling, verify that a test application reaches the correct internal queue and that staff can record a decision before provisioning access. Use business contact information, organisation or professional role, intended workflow and requested capabilities. Keep patient information and private review records in their approved systems. This Worker returns a link; NEXA Care owns submission and NEXA staff own approval and provisioning.

## Develop

```bash
python mcp/build.py     # bundles mcp/data + data/hospitals into mcp/dist/worker.js
node mcp/test.mjs       # smoke tests
```

`mcp/dist/worker.js` is a single-file Cloudflare Worker. Edit `mcp/src/worker.js` and `mcp/data/*.json`, rebuild, then deploy the dist file (Cloudflare dashboard editor or `wrangler deploy` with [`wrangler.toml`](wrangler.toml)).

When you update data, change `as_of`, cite the official source URL, and keep the rule: if a fact cannot be traced to an official source, it does not go in.

## Anonymous usage metrics

`GET /metrics` exposes a 7-day rolling count of tool calls by tool name (`{ total_7d, by_tool_7d, daily }`). It records **only the UTC date and tool name** — never IPs, request arguments, or PII.

`GET /metrics/campaigns?days=14` exposes aggregated campaign and funnel counts (`pageview`, `playground_run`, `trace_interact`, `apply_click`) received via `POST /beacon` from `https://skills.nxlongevity.com`, grouped by `utm_source`, `utm_campaign`, `utm_content`, and route `path`. Strictly zero IPs, zero cookies, zero user-agents, and zero PII. When the Worker secret `METRICS_ADMIN_TOKEN` is set, `/metrics/campaigns` requires `Authorization: Bearer <METRICS_ADMIN_TOKEN>` (for server-to-server reads by NEXA Care Admin).

`GET /apply` redirects to `MCP_ACCESS_APPLICATION_URL` with `source=skillset&medium=mcp` and optionally forwards only sanitized `utm_source` and `utm_campaign` (dropping all other query parameters so no PII is ever forwarded).

To persist counts across Cloudflare Worker isolates, attach a Cloudflare KV namespace bound as `USAGE_KV` in the `nexa-mcp` Worker settings (90-day TTL per daily bucket). Without `USAGE_KV`, the Worker falls back gracefully to an in-memory counter.

## Registered MCP API keys & usage radar

Public anonymous calls remain free without login. For registered partners (usage tracking & optional monthly quota for token/infra cost recovery):

1. Bind a Cloudflare KV namespace named `KEYS_KV` to `nexa-mcp`.
2. Store each key under `key:<sha256_hex_of_token>` (raw tokens are never stored):
   ```json
   { "id": "partner_uae_01", "org": "Dubai Care", "tier": "pro", "monthly_quota": 500, "status": "active" }
   ```
3. Clients pass `Authorization: Bearer <token>`. Monthly tool counts are recorded under `usage:key:<id>:YYYY-MM` in `USAGE_KV` (still zero PII / zero arguments), and partners can check remaining quota via `GET /metrics/me`.

## Licence

Code Apache-2.0; open knowledge-base data CC BY 4.0; NEXA Care directory results under the [MCP Terms of Use](TERMS.md). Attribution: Based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com). Information only; not medical, legal or immigration advice.
