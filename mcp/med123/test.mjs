import assert from "node:assert/strict";
import worker from "../dist/worker.js";
import api, { Med123Directory } from "./public.mjs";

const objects = new Map();
const env = { MED123_PUBLIC: {
  idFromName: name => name,
  get(name) {
    if (!objects.has(name)) {
      let saved, tail = Promise.resolve();
      const store = {
        async transaction(fn) {
          const next = tail.then(() => fn({
            get: async () => structuredClone(saved),
            put: async (_, next) => { saved = structuredClone(next); },
          }));
          tail = next.catch(() => {});
          return next;
        },
        async setAlarm() {},
      };
      objects.set(name, new Med123Directory({ storage: store }));
    }
    return { fetch: (url, opts) => objects.get(name).fetch(new Request(url, opts)) };
  },
} };
const call = async (args, ip = "192.0.2.10") => {
  const body = args ? { method: "tools/call", params: { name: "hospital_search",
    arguments: { catalog: "med123-public", ...args } } } : { method: "tools/list" };
  const res = await worker.fetch(new Request("https://example.org/mcp/directory", {
    method: "POST", headers: { "CF-Connecting-IP": ip }, body: JSON.stringify({ id: 1, jsonrpc: "2.0", ...body }),
  }), env);
  return (await res.json()).result;
};
const base = "https://med123.nxlongevity.com";
const sample = (content, status = 200) => new Response("<title>Example | Med123</title><main>" + content + "</main>",
  { status, headers: { "Content-Type": "text/html" } });
const original = globalThis.fetch;
let requests = 0, status = 200;
globalThis.fetch = async (url, init) => {
  requests++;
  assert.equal(init.redirect, "manual");
  assert.equal(init.cache, "no-store");
  const { origin, pathname, searchParams } = new URL(url);
  assert.equal(origin, base);
  if (status !== 200) return sample("", status);
  if (pathname === "/search") {
    assert.equal(searchParams.has("page"), false);
    if (searchParams.get("q") === "Empty") return sample("<h2>0 institutions</h2>No matching hospitals.");
    const slug = searchParams.get("q") === "Gov" ? "gov" : "abc";
    return sample(`<h2>1 institution</h2><a class="row" href="/hospital/${slug}"><div><strong>Example</strong><small>示例医院</small></div><span>Example · 示例市</span></a>`);
  }
  const article = '<article><h1>Example</h1><p lang="zh">示例医院</p><a href="/search?city=Sample"><svg></svg> Example · 示例市</a></article>';
  if (pathname === "/hospital/gov") return sample(article + '<span>Government listing · Date unknown</span><a rel="noreferrer" href="https://sample.gov.cn/doc">source</a>');
  return sample(article + '<div class="reference"><a href="/search?topic=tcm">label</a><span>Source checked 2025-01-01</span><a href="https://github.com/NEXALongevity/skillset/blob/' + 'a'.repeat(40) + '/data/hospitals/tcm.yaml">ref</a></div>');
};
try {
  assert.equal((await api.fetch()).status, 404);
  const tool = (await call()).tools.find(t => t.name === "hospital_search");
  assert.equal(tool.inputSchema.oneOf[1].properties.catalog.const, "med123-public");
  for (const input of [{}, { catalog: "med123", query: "Example" }, { city: "City", page: 1 },
    { query: "Example", limit: 4 }, { query: "John 1234 5678" }, { hospital_id: "abc" }])
    assert.equal((await call(input)).isError, true);
  assert.equal(requests, 0);
  const a = (await call({ query: "Example" })).structuredContent.results[0];
  const b = (await call({ hospital_id: a.id })).structuredContent.results[0];
  assert.deepEqual(a, b);
  assert.equal(a.scope, "institution");
  assert.equal(a.verified_on, "2025-01-01");
  assert.equal((await call({ direction: "tcm" })).structuredContent.results[0].id, a.id);
  assert.equal((await call({ direction: "oncology" })).isError, true);
  assert.equal((await call({ hospital_id: a.id }, "192.0.2.11")).isError, true);
  const gov = (await call({ query: "Gov" })).structuredContent.results[0];
  assert.deepEqual(gov.directions, []);
  assert.equal(gov.verified_on, null);
  assert.equal((await call({ query: "Empty" })).structuredContent.count, 0);
  for (status of [302, 404, 429, 503]) assert.equal((await call({ hospital_id: a.id })).isError, true);
  status = 200;
  const results = await Promise.all(Array.from({ length: 12 }, () => call({ query: "Empty" }, "192.0.2.13")));
  assert.equal(results.filter(r => !r.isError).length, 8);
  console.log("Med123 public access, isolation, evidence and request limits passed");
} finally { globalThis.fetch = original; }
