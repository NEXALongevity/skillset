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
const listing = '<span>Government listing · 2025-01-01</span><a rel="noreferrer" href="https://sample.gov.cn/doc">source</a>';
const siteRow = (slug, name, hint = "") =>
  `<a class="row" href="/hospital/${slug}"><div><strong>${name}</strong><small>示例省</small>${hint}</div>
  <span>Sample · 示例</span><span>Government listing · Official page</span></a>`;
const facts = domain => `<section class="facts"><div><small>Website</small><strong>${domain}</strong></div></section>`;
const sitePage = (name, domain, evidence) =>
  `<article><h1 lang="zh">${name}</h1><a href="/search?city=Sample"><svg></svg> Sample · 示例</a></article>
  ${facts(domain)}${listing}${evidence}`;
const pageLink = (url, checked = "") =>
  `<p><a rel="noreferrer" href="${url.replaceAll("&", "&amp;")}">Official page <svg></svg></a>${checked} </p>`;
const specialty = '<div class="reference"><a href="/search?topic=tcm">label</a><span>Source checked 2025-01-01</span>' +
  '<a href="https://github.com/NEXALongevity/skillset/blob/' + 'a'.repeat(40) + '/data/hospitals/tcm.yaml">ref</a></div>';
const httpsSite = "https://one.example.org/about?page=1&view=public#intro";
const httpSite = "http://two.example.org/";
let firstSite = sitePage("示例甲院", "one.example.org", pageLink(httpsSite, " · Source checked 2025-01-02"));
const searches = [];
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
    searches.push(searchParams);
    assert.equal(searchParams.has("page"), false);
    const q = searchParams.get("q");
    const siteFilter = searchParams.get("evidence") === "site";
    const selector = siteFilter && q !== "Ignored"
      ? '<select name="evidence"><option value="site" selected>Official page</option></select>' : "";
    if (q === "Web" || q === "Ignored" || searchParams.get("city") === "示例") {
      // Deliberately more hits than one page, including a keyword hint and a Chinese-only name.
      return sample(selector + '<h2>12 institutions</h2>' + siteRow("first", "示例甲院") +
        siteRow("second", "示例乙院", '<small class="hint">Name match only: Ophthalmology</small>') +
        Array.from({ length: 6 }, (_, i) => siteRow("other-" + i, "示例丙院")).join(""));
    }
    if (q === "Empty") return sample(selector + "<h2>0 institutions</h2>No matching hospitals.");
    const slug = q === "Gov" ? "gov" : siteFilter ? "tcm" : "abc";
    return sample(selector + `<h2>1 institution</h2><a class="row" href="/hospital/${slug}"><div><strong>Example</strong><small>示例医院</small></div><span>Example · 示例市</span></a>`);
  }
  if (pathname === "/hospital/first") return sample(firstSite);
  if (pathname === "/hospital/second")
    return sample(sitePage("示例乙院", "two.example.org", `<p>Official address (HTTP only): ${httpSite}</p>`));
  const article = '<article><h1>Example</h1><p lang="zh">示例医院</p><a href="/search?city=Sample"><svg></svg> Example · 示例市</a></article>';
  if (pathname === "/hospital/tcm") return sample(article + facts("one.example.org") + pageLink(httpsSite) + specialty);
  if (pathname === "/hospital/gov") return sample(article + '<span>Government listing · Date unknown</span><a rel="noreferrer" href="https://sample.gov.cn/doc">source</a>');
  return sample(article + specialty);
};
try {
  assert.equal((await api.fetch()).status, 404);
  const tool = (await call()).tools.find(t => t.name === "hospital_search");
  assert.equal(tool.inputSchema.oneOf[1].properties.catalog.const, "med123-public");
  const supported = tool.inputSchema.oneOf.filter(x => x.properties.website_only);
  assert.equal(supported.length, 1);
  assert.equal(supported[0].properties.catalog.const, "med123-public");
  assert.equal(supported[0].properties.website_only.type, "boolean");
  assert.ok(supported[0].properties.query);
  for (const input of [{}, { catalog: "med123", query: "Example" }, { city: "City", page: 1 },
    { website_only: true }, { website_only: "true", query: "Web" }, { website_only: 1, query: "Web" },
    { catalog: undefined, query: "Web", website_only: true },
    { catalog: "med123", query: "Web", website_only: true },
    { query: "Example", limit: 4 }, { query: "John 1234 5678" }, { hospital_id: "abc" }])
    assert.equal((await call(input)).isError, true);
  assert.equal(requests, 0);
  const a = (await call({ query: "Example" })).structuredContent.results[0];
  assert.equal(searches.at(-1).has("evidence"), false);
  assert.equal(a.evidence.some(e => e.kind === "official_website"), false);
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
  const recheck = args => call(args, "192.0.2.12");
  const id = (await recheck({ query: "Example" })).structuredContent.results[0].id;
  for (status of [302, 404, 429, 503]) assert.equal((await recheck({ hospital_id: id })).isError, true);
  status = 200;
  const results = await Promise.all(Array.from({ length: 12 }, () => call({ query: "Empty" }, "192.0.2.13")));
  assert.equal(results.filter(r => !r.isError).length, 8);

  const siteCall = args => call(args, "192.0.2.14");
  const before = requests;
  const web = (await siteCall({ query: "Web", website_only: true, limit: 2 })).structuredContent;
  assert.equal(searches.at(-1).get("evidence"), "site");
  assert.equal(searches.at(-1).get("q"), "Web");
  assert.equal(requests - before, 3); // One filtered search plus two public details, no paging or website fetches.
  assert.equal(web.count, 2);
  assert.equal(web.truncated, true);
  const [first, second] = web.results;
  const official = row => row.evidence.find(e => e.kind === "official_website");
  assert.deepEqual(official(first), { kind: "official_website", source_url: httpsSite, checked_on: "2025-01-02" });
  assert.deepEqual(official(second), { kind: "official_website", source_url: httpSite, checked_on: null });
  assert.ok(second.evidence.some(e => e.kind === "government_listing" && e.source_date === "2025-01-01"));
  assert.deepEqual(second.directions, []); // A keyword hint is not a specialty.
  assert.equal((await siteCall({ city: "示例", website_only: true, limit: 1 })).structuredContent.results[0].id, first.id);
  assert.equal(searches.at(-1).get("evidence"), "site");
  assert.equal((await siteCall({ hospital_id: first.id, website_only: true })).isError, true);
  assert.deepEqual((await siteCall({ hospital_id: first.id })).structuredContent.results[0], first);
  assert.equal((await siteCall({ query: "Gov", website_only: false })).structuredContent.count, 1);
  assert.equal(searches.at(-1).has("evidence"), false);
  assert.equal((await siteCall({ query: "Empty", website_only: true })).structuredContent.count, 0);
  const byTopic = (await siteCall({ direction: "tcm", website_only: true })).structuredContent.results[0];
  assert.equal(searches.at(-1).get("topic"), "tcm");
  assert.equal(searches.at(-1).get("evidence"), "site");
  assert.equal(byTopic.verified_on, "2025-01-01");
  assert.equal(official(byTopic).checked_on, null); // The specialty check did not verify the website.
  const regular = await call({ query: "Web", limit: 1 }, "192.0.2.15");
  assert.deepEqual(official(regular.structuredContent.results[0]), official(first));
  assert.equal((await call({ query: "Ignored", website_only: true, limit: 1 }, "192.0.2.15")).isError, true);
  firstSite = sitePage("示例甲院", "Not verified", "");
  assert.equal((await siteCall({ hospital_id: first.id })).isError, true); // Removed website, listing remains.

  // Never substitute another row or fall back to a local record on inconsistent upstream evidence.
  for (const [host, evidence] of [
    ["Not verified", ""],
    ["one.example.org", pageLink("https://other.example.org/")],
    ["one.example.org", pageLink("https://user@one.example.org/")],
    ["one.example.org", pageLink("javascript:void(0)")],
    ["127.0.0.1", pageLink("https://127.0.0.1/")],
  ]) {
    firstSite = sitePage("示例甲院", host, evidence);
    const invalid = await call({ query: "Web", website_only: true, limit: 2 }, "192.0.2.15");
    assert.equal(invalid.isError, true);
    assert.equal(invalid.structuredContent, undefined);
  }
  console.log("Med123 public access, website filtering, isolation, evidence and request limits passed");
} finally { globalThis.fetch = original; }
