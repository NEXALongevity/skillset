// Smoke tests: node mcp/test.mjs
import worker from "./dist/worker.js";
import assert from "node:assert/strict";
const call = async (path, body, env) => {
  const r = await worker.fetch(new Request("https://x" + path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) }), env);
  return r.status === 202 ? null : r.json();
};
const tool = async (name, args, path = "/mcp", env) => (await call(path, { jsonrpc: "2.0", id: 1, method: "tools/call", params: { name, arguments: args } }, env)).result;

const init = await call("/mcp", { jsonrpc: "2.0", id: 0, method: "initialize", params: { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "t", version: "1" } } });
assert.equal(init.result.serverInfo.name, "nexa-medical-travel");
assert.equal(await call("/mcp", { jsonrpc: "2.0", method: "notifications/initialized" }), null);
const all = await call("/mcp", { jsonrpc: "2.0", id: 2, method: "tools/list" });
assert.equal(all.result.tools.length, 11);
const visaOnly = await call("/mcp/visa", { jsonrpc: "2.0", id: 3, method: "tools/list" });
assert.deepEqual(visaOnly.result.tools.map((t) => t.name), ["visa_entry_options", "visa_policy_sources"]);

let v = (await tool("visa_entry_options", { nationality: "法国", stay_days: 28, entry_date: "2028-12-10", purpose: "surgery" })).structuredContent;
assert.equal(v.nationality, "France");
assert.ok(v.risks.some((r) => r.includes("2028-12-31")));
assert.ok(v.risks.some((r) => r.includes("Medical treatment is not listed")));
v = (await tool("visa_entry_options", { nationality: "俄罗斯", stay_days: 14, entry_date: "2027-03-01", purpose: "check-up" })).structuredContent;
assert.equal(v.nationality, "Russia");
assert.ok(v.options.some((o) => o.route.startsWith("Unilateral") && o.may_apply === true && o.valid_until === "2028-12-31"));
v = (await tool("visa_entry_options", { nationality: "Singapore", stay_days: 5, purpose: "check-up" })).structuredContent;
assert.ok(v.options.some((o) => o.route.startsWith("Mutual") && o.may_apply === true));
v = (await tool("visa_entry_options", { nationality: "United States", stay_days: 14 })).structuredContent;
assert.ok(v.risks[0].includes("not in this dataset"));
assert.equal(v.summary, "Apply for a visa.");
v = (await tool("visa_entry_options", { nationality: "UK", stay_days: 40, entry_date: "2029-01-10" })).structuredContent;
assert.equal(v.options[0].may_apply, false);
v = (await tool("visa_entry_options", { nationality: "台湾" })).structuredContent;
assert.ok(v.summary.includes("台胞证"));

let c = (await tool("cost_estimate", { direction: "reproductive", contingency_pct: 20, items: [
  { category: "medical", name: "促排与监测", amount: 18000, source: "A" }, { category: "medical", name: "取卵", amount: 6000, source: "A" },
  { category: "medical", name: "胚胎培养", amount: 8000, source: "A" }, { category: "medical", name: "移植", amount: 5000, source: "A" },
  { category: "medical", name: "促排药费" }, { category: "travel", name: "住宿", amount: 11250 }, { category: "service", name: "口译", amount: 6400 }] })).structuredContent;
assert.equal(c.totals_by_currency.CNY.low, 54650);
assert.equal(c.totals_by_currency.CNY.high, 65580);
assert.deepEqual(c.pending_quote, ["促排药费"]);
c = (await tool("cost_estimate", { contingency_pct: 15, fx: { from: "AUD", to: "CNY", rate: 4.7, date: "2026-11-26" }, items: [
  { category: "medical", name: "手术及住院", amount_min: 95000, amount_max: 120000, source: "Q" }, { category: "travel", name: "机票", amount: 3200, currency: "AUD" },
  { category: "travel", name: "住宿", amount: 10800 }, { category: "service", name: "口译", amount: 2700 }] })).structuredContent;
assert.equal(c.converted.low, 123540);
assert.equal(c.converted.high, 170821);
const q = (await tool("compare_quotes", { direction: "reproductive", quotes: [{ label: "A", items: [{ name: "取卵", amount: 6000 }] }, { label: "B", items: [{ name: "取卵", included: true }, { name: "移植", included: true }] }] })).structuredContent;
assert.deepEqual(q.gaps[0].missing_items, ["移植"]);
const scoped = (await tool("compare_quotes", { quotes: [
  { label: "A", currency: "CNY", items: [{name: "Consult", amount: 0}, {name: "Device", amount: 90, included: false}, {name: "Stay"}] },
  { label: "B", currency: "USD", items: [{name: "Consult", included: true}, {name: "Device", amount: 60}] }
] })).structuredContent;
assert.deepEqual(scoped.table[0].statuses, ["priced", "included"]);
assert.deepEqual(scoped.gaps[0].excluded_items, ["Device"]);
assert.deepEqual(scoped.gaps[0].unpriced_items, ["Stay"]);
assert.deepEqual(scoped.gaps[1].missing_items, ["Stay"]);
assert.deepEqual(scoped.listed_totals.map(({ listed_total }) => listed_total), [0, 60]);
assert.equal(scoped.mixed_currencies, true);
assert.equal((await tool("compare_quotes", { quotes: [{label: "A", items: [{name: "Room", amount: 20}, {name: "room", amount: 30}]}, {label: "B", items: []}] })).isError, true);
assert.equal((await tool("cost_estimate", { items: [{name: "Incomplete range", amount_max: 100}] })).isError, true);
assert.equal((await tool("cost_estimate", { items: [{name: "Reversed range", amount_min: 100, amount_max: 60}] })).isError, true);
const k = (await tool("credential_lookup", { name: "积水潭" })).structuredContent;
assert.ok(k.found && k.results[0].source_url.startsWith("https://"));
const ktcm = (await tool("credential_lookup", { name: "广安门", direction: "tcm" })).structuredContent;
assert.ok(ktcm.found && ktcm.results[0].id === "cacms-guanganmen");
const khem = (await tool("credential_lookup", { name: "血液病医院", direction: "hematology" })).structuredContent;
assert.ok(khem.found && khem.results[0].ranking.rank === 2);
const chem = (await tool("cost_checklist", { direction: "hematology" })).structuredContent;
assert.ok(chem.medical_items.some((x) => x.includes("CAR-T")));
const g = (await tool("verification_guide", { target_type: "aesthetic_doctor,device" })).structuredContent;
assert.ok(g.channels.device[0].url.includes("datasearch.nmpa.gov.cn"));
const bad = await tool("cost_checklist", { direction: "unknown" });
assert.equal(bad.isError, true);
const application = "mcp_access_application";
const applicationEnv = { MCP_ACCESS_APPLICATION_URL: "https://care.nxlongevity.com/mcp/apply?lang=en" };
const applicationLink = "https://care.nxlongevity.com/mcp/apply?lang=en&source=skillset&medium=mcp";
assert.equal((await tool(application, {})).structuredContent.status, "unavailable");
assert.equal((await tool(application, {}, "/mcp", applicationEnv)).structuredContent.application_url, applicationLink);
assert.equal((await tool(application, { contact: "test@example.invalid" }, "/mcp", applicationEnv)).isError, true);
assert.equal((await tool(application, {}, "/mcp", { MCP_ACCESS_APPLICATION_URL: "https://care.nxlongevity.com.example.test/apply" })).structuredContent.status, "unavailable");
const apply = new Request("https://x/apply?contact=should-not-forward");
assert.equal((await worker.fetch(apply)).status, 503);
const redirect = await worker.fetch(apply, applicationEnv);
assert.equal(redirect.status, 302);
assert.equal(redirect.headers.get("location"), applicationLink);
assert.equal((await worker.fetch(new Request("https://x/apply", { method: "POST" }), applicationEnv)).status, 405);

// Anonymous tool-usage metrics (memory fallback + mocked KV)
const memMetricsRes = await worker.fetch(new Request("https://x/metrics"));
assert.equal(memMetricsRes.status, 200);
const memMetrics = await memMetricsRes.json();
assert.equal(memMetrics.storage, "memory");
assert.equal(memMetrics.window_days, 7);
assert.ok(memMetrics.total_7d >= 10);
assert.ok(memMetrics.by_tool_7d.visa_entry_options >= 5);
assert.equal((await worker.fetch(new Request("https://x/metrics", { method: "POST" }))).status, 405);

const kvStore = new Map();
const mockKv = {
  async get(k, type) { const v = kvStore.get(k); return v ? (type === "json" ? JSON.parse(v) : v) : null; },
  async put(k, v) { kvStore.set(k, v); },
};
const pending = [];
const mockCtx = { waitUntil(p) { pending.push(p); } };
await worker.fetch(new Request("https://x/mcp", {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({ jsonrpc: "2.0", id: 99, method: "tools/call", params: { name: "credential_lookup", arguments: { name: "北京协和医院" } } }),
}), { USAGE_KV: mockKv }, mockCtx);
await Promise.all(pending);
const kvMetrics = await (await worker.fetch(new Request("https://x/metrics"), { USAGE_KV: mockKv })).json();
assert.equal(kvMetrics.storage, "kv");
assert.equal(kvMetrics.total_7d, 1);
assert.equal(kvMetrics.by_tool_7d.credential_lookup, 1);
assert.ok(![...kvStore.values()].some((v) => v.includes("北京协和医院")));

// Registered MCP API Key (SHA-256 hashed in KEYS_KV + per-key monthly usage radar + quota)
const rawKey = "nexa_test_key_001";
const keyHashBuf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(rawKey));
const keyHash = [...new Uint8Array(keyHashBuf)].map((b) => b.toString(16).padStart(2, "0")).join("");
const keysMap = new Map([[`key:${keyHash}`, JSON.stringify({ id: "partner_uae_01", org: "Dubai Care Pilot", tier: "pro", monthly_quota: 1, status: "active" })]]);
const mockKeysKv = {
  async get(k, type) { const v = keysMap.get(k); return v ? (type === "json" ? JSON.parse(v) : v) : null; },
};
const keyEnv = { KEYS_KV: mockKeysKv, USAGE_KV: mockKv };
assert.equal((await worker.fetch(new Request("https://x/metrics/me"), keyEnv)).status, 401);
assert.equal((await worker.fetch(new Request("https://x/metrics/me", { headers: { authorization: "Bearer wrong_key" } }), keyEnv)).status, 401);
const keyPending = [];
const keyRes1 = await worker.fetch(new Request("https://x/mcp", {
  method: "POST",
  headers: { "content-type": "application/json", authorization: `Bearer ${rawKey}` },
  body: JSON.stringify({ jsonrpc: "2.0", id: 101, method: "tools/call", params: { name: "cost_checklist", arguments: { direction: "oncology" } } }),
}), keyEnv, { waitUntil(p) { keyPending.push(p); } });
assert.equal(keyRes1.status, 200);
await Promise.all(keyPending);
const meRes = await worker.fetch(new Request("https://x/metrics/me", { headers: { authorization: `Bearer ${rawKey}` } }), keyEnv);
assert.equal(meRes.status, 200);
const me = await meRes.json();
assert.equal(me.id, "partner_uae_01");
assert.equal(me.used, 1);
assert.equal(me.remaining, 0);
assert.equal(me.tools.cost_checklist, 1);
const keyRes2 = await worker.fetch(new Request("https://x/mcp", {
  method: "POST",
  headers: { "content-type": "application/json", authorization: `Bearer ${rawKey}` },
  body: JSON.stringify({ jsonrpc: "2.0", id: 102, method: "tools/call", params: { name: "cost_checklist", arguments: { direction: "oncology" } } }),
}), keyEnv);
assert.equal(keyRes2.status, 429);

// Directory tools: 8-center open snapshot (Care not enabled)
const dirOnly = await call("/mcp/directory", { jsonrpc: "2.0", id: 201, method: "tools/list" });
assert.deepEqual(dirOnly.result.tools.map((t) => t.name), ["hospital_search", "doctor_search", "nexa_consultation_link"]);
let h = (await tool("hospital_search", { direction: "orthopedics", limit: 3 })).structuredContent;
assert.equal(h.data_source, "NEXA open knowledge base (snapshot)");
assert.equal(h.results.length, 3);
assert.equal(Math.min(...h.results[0].rankings.map((r) => r.rank)), 1);
h = (await tool("hospital_search", { direction: "hematology", limit: 3 })).structuredContent;
assert.equal(h.results.length, 3);
h = (await tool("hospital_search", { direction: "tcm", limit: 3 })).structuredContent;
assert.equal(h.results.length, 3);
h = (await tool("hospital_search", { query: "zhongshan-fudan" })).structuredContent;
assert.equal(h.count, 1);
assert.ok(h.results[0].directions.length >= 2, "merged across directions");
assert.ok(h.consult.startsWith("https://care.nxlongevity.com/start?lang=en"));
let d = (await tool("doctor_search", { direction: "oncology" })).structuredContent;
assert.equal(d.count, 0);
assert.ok(d.note.includes("not yet enabled"));
const link = (await tool("nexa_consultation_link", { language: "ru" })).structuredContent;
assert.ok(link.url.includes("lang=ru") && link.url.includes("source=nexa-mcp") && link.privacy.includes("does not collect"));
assert.equal((await tool("hospital_search", { direction: "dental" })).isError, true);

// Directory tools: NEXA Care enabled (mocked) + 503 fallback
const realFetch = globalThis.fetch;
const seen = [];
globalThis.fetch = async (u) => {
  seen.push(String(u));
  return new Response(JSON.stringify({ items: [{ id: "c1", kind: "doctor", title: "Dr Test", exposure: "public_source" }], truncated: false, asOf: "2026-12-04" }), { status: 200 });
};
try {
  const careEnv = { CARE_MCP_BASE: "https://care.example/api/china-health/v1/mcp" };
  d = (await tool("doctor_search", { query: "test", direction: "oncology" }, "/mcp", careEnv)).structuredContent;
  assert.equal(d.data_source, "NEXA Care");
  assert.equal(d.results[0].title, "Dr Test");
  assert.ok(seen[0].startsWith("https://care.example/api/china-health/v1/mcp/records?kind=doctor"));
  globalThis.fetch = async () => new Response(JSON.stringify({ items: [], truncated: false, asOf: "2026-12-05" }), { status: 200 });
  h = (await tool("hospital_search", { city: "北京" }, "/mcp", careEnv)).structuredContent;
  assert.equal(h.data_source, "NEXA open knowledge base (snapshot)");
  assert.ok(h.count > 0 && h.care_status.includes("0 matching published institutions"));
  globalThis.fetch = async () => new Response("down", { status: 503 });
  h = (await tool("hospital_search", { city: "上海" }, "/mcp", careEnv)).structuredContent;
  assert.equal(h.data_source, "NEXA open knowledge base (snapshot)");
  assert.ok(h.care_status.includes("unavailable"));
  const landingInfo = await (await worker.fetch(new Request("https://x/"), careEnv)).json();
  assert.equal(landingInfo.endpoints.directory, "/mcp/directory");
  assert.equal(landingInfo.endpoints.campaigns, "/metrics/campaigns");
  assert.equal(landingInfo.data_as_of.care_directory, "enabled");
  assert.ok(landingInfo.terms.includes("TERMS.md"));
} finally {
  globalThis.fetch = realFetch;
}

// Zero-PII UTM campaign attribution radar (/beacon + /metrics/campaigns)
assert.equal((await worker.fetch(new Request("https://x/beacon", { method: "GET" }))).status, 405);
assert.equal((await worker.fetch(new Request("https://x/beacon", {
  method: "POST",
  headers: { origin: "https://evil.example", "content-type": "text/plain" },
  body: JSON.stringify({ event: "pageview", utm_source: "linkedin" }),
}))).status, 403);
assert.equal((await worker.fetch(new Request("https://x/beacon", {
  method: "POST",
  headers: { origin: "https://skills.nxlongevity.com", "content-type": "text/plain" },
  body: JSON.stringify({ event: "bogus_event" }),
}))).status, 400);
assert.equal((await worker.fetch(new Request("https://x/beacon", {
  method: "POST",
  headers: { origin: "https://skills.nxlongevity.com", "content-type": "text/plain" },
  body: JSON.stringify({ event: "pageview", utm_source: "LinkedIn", utm_campaign: "v030_launch", utm_content: "founder_post", path: "/?utm_source=linkedin" }),
}))).status, 204);
const memCamp = await (await worker.fetch(new Request("https://x/metrics/campaigns?days=7"))).json();
assert.equal(memCamp.storage, "memory");
assert.equal(memCamp.window_days, 7);
assert.equal(memCamp.total_events, 1);
assert.equal(memCamp.by_event.pageview, 1);
assert.equal(memCamp.by_source.linkedin, 1);
assert.equal(memCamp.by_campaign.v030_launch, 1);
assert.equal(memCamp.by_content.founder_post, 1);
assert.equal(memCamp.by_path["/"], 1);
assert.equal((await worker.fetch(new Request("https://x/metrics/campaigns", { method: "POST" }))).status, 405);

const campPending = [];
const campCtx = { waitUntil(p) { campPending.push(p); } };
assert.equal((await worker.fetch(new Request("https://x/beacon", {
  method: "POST",
  headers: { origin: "https://skills.nxlongevity.com", "content-type": "text/plain" },
  body: JSON.stringify({ event: "playground_run", utm_source: "hn", utm_campaign: "show_hn", path: "/index.html" }),
}), { USAGE_KV: mockKv }, campCtx)).status, 204);
await Promise.all(campPending);
const kvCamp = await (await worker.fetch(new Request("https://x/metrics/campaigns?days=14"), { USAGE_KV: mockKv })).json();
assert.equal(kvCamp.storage, "kv");
assert.equal(kvCamp.window_days, 14);
assert.equal(kvCamp.total_events, 1);
assert.equal(kvCamp.by_event.playground_run, 1);
assert.equal(kvCamp.by_source.hn, 1);
assert.equal(kvCamp.by_campaign.show_hn, 1);
assert.equal(kvCamp.by_path["/index.html"], 1);

// Optional METRICS_ADMIN_TOKEN protection on /metrics/campaigns
const protectedEnv = { USAGE_KV: mockKv, METRICS_ADMIN_TOKEN: "sec_care_radar_123" };
assert.equal((await worker.fetch(new Request("https://x/metrics/campaigns"), protectedEnv)).status, 401);
assert.equal((await worker.fetch(new Request("https://x/metrics/campaigns", { headers: { authorization: "Bearer wrong" } }), protectedEnv)).status, 401);
const authCampRes = await worker.fetch(new Request("https://x/metrics/campaigns?days=7", { headers: { authorization: "Bearer sec_care_radar_123" } }), protectedEnv);
assert.equal(authCampRes.status, 200);
assert.equal((await authCampRes.json()).total_events, 1);

// Allowlisted non-PII UTM forwarding on /apply (still drops arbitrary params like contact)
const utmApply = await worker.fetch(
  new Request("https://x/apply?utm_source=LinkedIn&utm_campaign=skillset_launch&contact=pii@example.com"),
  applicationEnv
);
assert.equal(utmApply.status, 302);
assert.equal(
  utmApply.headers.get("location"),
  "https://care.nxlongevity.com/mcp/apply?lang=en&source=skillset&medium=mcp&utm_source=linkedin&utm_campaign=skillset_launch"
);

// OpenAPI 3.1 bridge for ChatGPT Custom GPT Actions & REST clients (/openapi.json + /api/*)
const oaRes = await worker.fetch(new Request("https://x/openapi.json"));
assert.equal(oaRes.status, 200);
const oa = await oaRes.json();
assert.equal(oa.openapi, "3.1.0");
assert.equal(oa.servers[0].url, "https://mcp.nxlongevity.com");
assert.ok(oa.paths["/api/visa/options"]?.post?.["x-openai-isConsequential"] === false);
assert.ok(oa.paths["/api/cost/compare-quotes"]?.post?.operationId === "compareQuotes");
assert.equal((await worker.fetch(new Request("https://x/api/visa/options", { method: "GET" }))).status, 405);
const restVisa = await (await worker.fetch(new Request("https://x/api/visa/options", {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({ nationality: "France", stay_days: 20, entry_date: "2027-03-10", purpose: "medical" }),
}))).json();
assert.equal(restVisa.nationality, "France");
assert.equal(restVisa.attribution.provider, "NEXA Longevity");
const restQuote = await (await worker.fetch(new Request("https://x/api/cost/compare-quotes", {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({
    direction: "orthopedics",
    quotes: [
      { label: "A", currency: "CNY", items: [{ name: "Procedure", amount: 80000 }, { name: "Follow-up", included: false }] },
      { label: "B", currency: "CNY", items: [{ name: "Procedure", amount: 70000 }, { name: "Follow-up", included: true }] },
    ],
  }),
}))).json();
assert.deepEqual(restQuote.gaps[0].excluded_items, ["Follow-up"]);
const restConsult = await (await worker.fetch(new Request("https://x/api/directory/consultation-link?language=ar"))).json();
assert.ok(restConsult.url.includes("lang=ar"));
assert.equal((await worker.fetch(new Request("https://x/api/cost/checklist", {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({ direction: "invalid_dir" }),
}))).status, 400);

// OpenAI Plugin Portal domain verification endpoint (/.well-known/openai-apps-challenge)
assert.equal((await worker.fetch(new Request("https://x/.well-known/openai-apps-challenge"))).status, 404);
const chRes = await worker.fetch(new Request("https://x/.well-known/openai-apps-challenge"), { OPENAI_APPS_CHALLENGE: "oai_verify_token_test_123" });
assert.equal(chRes.status, 200);
assert.equal(await chRes.text(), "oai_verify_token_test_123");

console.log("all MCP smoke tests passed");
