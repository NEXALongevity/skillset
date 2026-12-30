// Offline integration tests. Only fictional records and a synthetic MCP key.
import assert from "node:assert/strict";
import worker from "./dist/worker.js";

const key = { id: "demo", status: "active", scopes: ["med123:read"], monthly_quota: 100 };
const env = {
  MED123_SEARCH_URL: "https://example.org/test-only",
  MED123_SERVICE_TOKEN: "synthetic-test-value",
  KEYS_KV: { get: async () => key },
  USAGE_KV: { get: async () => null, put: async () => {} },
  MED123_LIMITER: { limit: async () => ({ success: true }) },
};
const row = {
  id: "demo-A01", name_zh: "示例甲院", name_en: "Example A Hospital", city: "示例市",
  directions: ["oncology"], strengths: ["示例学科"], source_url: "https://example.org/mock/A01",
  verified_on: "2020-01-01", valid_until: "2099-12-31", confidence: "medium",
};
const response = { version: "1", as_of: "2020-03-01", results: [row], truncated: false };
const args = { catalog: "med123", city: row.city };
const profile = { catalog: "med123", hospital_id: row.id };
const call = a => ({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "hospital_search", arguments: a } });
const send = async (body, options = {}, path = "/mcp/directory", auth = true) => {
  const headers = { "Content-Type": "application/json" };
  if (auth) headers.Authorization = "Bearer synthetic-client-key";
  const res = await worker.fetch(new Request("https://example.org" + path,
    { method: "POST", headers, body: JSON.stringify(body) }), { ...env, ...options });
  const data = await res.json();
  assert.doesNotMatch(JSON.stringify(data), /synthetic-test-value|synthetic-client-key|private-detail/);
  return { status: res.status, data, headers: res.headers };
};
const list = async options => (await send({ jsonrpc: "2.0", id: 2, method: "tools/list" }, options))
  .data.result.tools.find(t => t.name === "hospital_search").inputSchema;
const deny = async (a, options = {}) => {
  const { data } = await send(call(a), options);
  assert.equal(data.result.isError, true);
  assert.equal(data.result.structuredContent, undefined);
};
let pending = () => Response.json(response);
const seen = [];
const originalFetch = globalThis.fetch;
globalThis.fetch = async (url, init) => {
  seen.push({ url, init });
  return pending();
};
try {
  const schema = await list({});
  assert.equal(schema.oneOf[1].properties.catalog.const, "med123");
  assert.equal(schema.oneOf[1].properties.limit.maximum, 3);
  assert.ok(schema.oneOf[2].required.includes("hospital_id"));
  for (const option of [
    { MED123_SEARCH_URL: "" }, { MED123_SEARCH_URL: "http://example.org" },
    { MED123_SEARCH_URL: "https://example.org/path?token=X" },
    { MED123_SERVICE_TOKEN: "" }, { USAGE_KV: undefined }, { MED123_LIMITER: undefined },
    ...[{ scopes: [] }, { monthly_quota: 0 }, { monthly_quota: null }].map(change =>
      ({ KEYS_KV: { get: async () => ({ ...key, ...change }) } })),
  ]) {
    assert.equal((await list(option)).oneOf, undefined);
    await deny(args, option);
  }
  assert.equal((await send(call(args), {}, "/mcp", false)).data.result.isError, true);
  assert.equal((await send(args, {}, "/api/directory/hospitals")).status, 400);
  assert.equal((await send([call(args), call(profile)])).status, 400);
  assert.equal((await send(call(args), { USAGE_KV: { ...env.USAGE_KV, get: async () => ({ total: 100 }) } })).status, 429);
  for (const get of [async () => { throw Error("private-detail"); }, async () => ({ total: -1 })]) {
    assert.equal((await send(call(args), { USAGE_KV: { ...env.USAGE_KV, get } })).status, 503);
  }
  await deny(args, { USAGE_KV: { ...env.USAGE_KV, put: async () => { throw Error("private-detail"); } } });
  const buckets = new Map();
  const metered = {
    KEYS_KV: { get: async () => ({ ...key, monthly_quota: 1 }) },
    USAGE_KV: {
      get: async k => JSON.parse(buckets.get(k) ?? "null"),
      put: async (k, v) => { buckets.set(k, v); },
    },
  };
  await deny(args, { MED123_LIMITER: { limit: async () => ({ success: false }) } });
  for (const a of [
    { catalog: "med123" }, { hospital_id: row.id }, { ...profile, limit: 1 }, { ...profile, city: row.city },
    { ...args, website_only: true }, { website_only: true, city: row.city },
    { ...profile, hospital_id: "../test" }, { ...args, catalog: "other" }, { ...args, locale: "fr" },
    ...[0, 4, 2.5, "1", null].map(limit => ({ ...args, limit })),
    ...["*", " ", "foo@example.com", "123456789", "医疗\n信息", "a".repeat(81)].map(query => ({ ...args, query })),
    ...["type", "page", "cursor", "url", "patient", "direction"].map(k => ({ ...args, [k]: "private-detail" })),
  ]) await deny(a);
  assert.equal(seen.length, 0);
  for (const [a, expected] of [
    [args, { operation: "search", city: row.city, limit: 3 }],
    [{ catalog: "med123", query: row.name_zh, locale: "zh", limit: 1 },
      { operation: "search", query: row.name_zh, locale: "zh", limit: 1 }],
    [{ ...args, direction: "oncology" }, { operation: "specialty", direction: "oncology", city: row.city, limit: 3 }],
    [profile, { operation: "profile", hospital_id: row.id }],
  ]) {
    const { data, headers } = await send(call(a));
    const actual = data.result.structuredContent;
    assert.equal(data.result.isError, false);
    assert.equal(actual.data_source, "Med123");
    assert.deepEqual(actual.results, [{ ...row, freshness: "current" }]);
    assert.equal(headers.get("Cache-Control"), "no-store");
    const { url, init } = seen.at(-1);
    assert.equal(url, env.MED123_SEARCH_URL);
    assert.equal(init.method, "POST");
    assert.equal(init.redirect, "manual");
    assert.equal(init.headers.Authorization, "Bearer " + env.MED123_SERVICE_TOKEN);
    assert.match(init.headers["X-Med123-Consumer"], /^[a-f0-9]{64}$/);
    assert.deepEqual(JSON.parse(init.body), { version: "1", locale: "en", ...expected });
  }
  assert.equal((await send(call(args), metered)).data.result.isError, false);
  assert.equal((await send(call(args), metered)).status, 429);
  for (const value of buckets.values()) assert.doesNotMatch(value, /示例市|demo-A01|synthetic-client-key/);
  pending = () => Response.json({ ...response, results: [{ ...row, valid_until: "2021-01-01" }] });
  const historical = (await send(call(args))).data.result.structuredContent.results[0];
  assert.equal(historical.freshness, "expired");
  assert.deepEqual(historical.strengths, []);
  pending = () => Response.json({ ...response, results: [] });
  assert.equal((await send(call(args))).data.result.structuredContent.count, 0);
  await deny(profile);
  for (const bad of [
    { version: "0" }, { as_of: "2099-01-01" }, { as_of: "2020-02-31" }, { truncated: "true" },
    { patient: "private-detail" }, { results: [row, row] }, { results: [row, { ...row, id: "demo-A02" }] },
    ...[{ source_url: undefined }, { source_url: "https://localhost/test" }, { confidence: "verified" },
      { verified_on: "2020-03-02" }, { valid_until: "2018-12-31" }, { directions: ["unknown"] },
      { internal_note: "private-detail" }, { accepts_international: true }, { strengths: ["<script>"] }]
      .map(change => ({ results: [{ ...row, ...change }] })),
  ]) {
    pending = () => Response.json({ ...response, ...bad });
    await deny({ ...args, limit: 1 });
  }
  pending = () => Response.json(response);
  await deny({ ...profile, hospital_id: "demo-B02" });
  await deny({ ...args, direction: "tcm" });
  for (pending of [
    () => { throw Error("private-detail"); }, () => Response.json({ message: "private-detail" }, { status: 429 }),
    () => new Response("private-detail"), () => Response.json({ ...response, padding: "x".repeat(33000) }),
  ]) {
    const before = seen.length;
    await deny(args);
    assert.equal(seen.length, before + 1);
  }
  const publicEnv = { MED123_PUBLIC: { get() { throw Error("No institution lookup expected"); } } };
  const coverage = (suffix = "", method = "GET") => worker.fetch(
    new Request("https://example.org/directory/coverage" + suffix, { method }), publicEnv);
  const countSource = '<title>Search | Med123</title><main><select name="evidence">' +
    '<option value="site" selected>Official page</option></select><h2>98 institutions</h2>' +
    '<strong>Do not return this name</strong></main>';
  const page = html => new Response(html, { headers: { "Content-Type": "text/html" } });
  pending = () => page(countSource);
  const before = seen.length;
  assert.equal((await coverage("?q=not-supported")).status, 400);
  assert.equal((await coverage("", "POST")).status, 405);
  assert.equal(seen.length, before);
  const stats = await (await coverage()).json();
  assert.deepEqual(Object.keys(stats).sort(), ["observed_at", "source_url", "website_count"]);
  assert.equal(stats.website_count, 98);
  assert.equal(stats.source_url, "https://med123.nxlongevity.com/search?evidence=site");
  assert.equal(seen.at(-1).url, stats.source_url);
  for (pending of [
    () => page(countSource.replace(" selected", "")),
    () => page(countSource.replace("98", "unavailable")),
    () => new Response("private-detail", { status: 429 }),
  ]) {
    const failed = await coverage();
    assert.equal(failed.status, 503);
    assert.doesNotMatch(await failed.text(), /website_count|private-detail/);
  }
  console.log("Med123 directory mock tests passed");
} finally {
  globalThis.fetch = originalFetch;
}
