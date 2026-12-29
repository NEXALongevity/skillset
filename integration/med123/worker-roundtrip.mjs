// Only resolve the reserved test hostname to loopback. Use real HTTPS fetch with certificate validation.
import dns from "node:dns";
import assert from "node:assert/strict";
import worker from "../../mcp/dist/worker.js";

const original = dns.lookup;
dns.lookup = (host, options, callback) => {
  assert.equal(host, "med123.test");
  return original("127.0.0.1", options, callback);
};
const { PORT, SERVICE_TOKEN } = process.env;
const usage = new Map();
const env = {
  MED123_SEARCH_URL: `https://med123.test:${PORT}/v1/query`, MED123_SERVICE_TOKEN: SERVICE_TOKEN,
  KEYS_KV: { get: async () => ({ id: "example-client-a", status: "active", scopes: ["med123:read"], monthly_quota: 100 }) },
  USAGE_KV: { get: async k => JSON.parse(usage.get(k) ?? "null"), put: async (k, v) => usage.set(k, v) },
  MED123_LIMITER: { limit: async () => ({ success: true }) },
};
const query = async (args, overrides = {}) => {
  const req = new Request("https://example.org/mcp/directory", {
    method: "POST", headers: { Authorization: "Bearer fictional-key", "Content-Type": "application/json" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call",
      params: { name: "hospital_search", arguments: { catalog: "med123", ...args } } }),
  });
  const res = await worker.fetch(req, { ...env, ...overrides });
  const { result } = await res.json();
  assert.equal(res.headers.get("cache-control"), "no-store");
  assert.doesNotMatch(JSON.stringify(result), /fictional-key|campus|revision|草稿|撤回|未开放/);
  return result;
};
try {
  const found = (await query({ city: "示例市", locale: "zh" })).structuredContent;
  assert.equal(found?.data_source, "Med123");
  assert.equal(found.count, 3);
  assert.equal(found.truncated, true);
  const oncology = (await query({ direction: "oncology", city: "Example City" })).structuredContent;
  assert.equal(oncology.count, 2);
  assert.equal(oncology.truncated, false);
  const selected = oncology.results.find(x => x.name_zh.endsWith("东区"));
  assert.equal(selected.freshness, "current");
  const profile = (await query({ hospital_id: selected.id })).structuredContent;
  assert.deepEqual(profile.results, [selected]);
  const west = (await query({ query: "示例医院西区", locale: "zh", limit: 1 })).structuredContent;
  assert.equal(west.count, 1);
  assert.notEqual(west.results[0].id, selected.id);
  const stale = (await query({ direction: "tcm" })).structuredContent;
  assert.equal(stale.results[0].freshness, "expired");
  assert.deepEqual(stale.results[0].strengths, []);
  const another = { KEYS_KV: { get: async () => ({ ...await env.KEYS_KV.get(), id: "example-client-b" }) } };
  assert.equal((await query({ hospital_id: selected.id }, another)).isError, true);
  assert.equal((await query({ city: "示例市" }, { MED123_SERVICE_TOKEN: "incorrect" })).isError, true);
  assert.equal((await query({ query: "示例医院撤回" })).structuredContent.count, 0);
  for (const value of usage.values()) assert.doesNotMatch(value, /示例|Hospital|fictional-key/);
  console.log("Worker → TLS → Med123 reference → SQLite passed, with 9 requests");
} finally {
  dns.lookup = original;
}
