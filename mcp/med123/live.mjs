// Small post-deploy read check. No application, login, real patient input, paging or saved results.
import assert from "node:assert/strict";

const endpoint = "https://mcp.nxlongevity.com/mcp/directory";
async function rpc(method, params = {}) {
  const res = await fetch(endpoint, { method: "POST", redirect: "error", signal: AbortSignal.timeout(20000),
    headers: { "Content-Type": "application/json", Accept: "application/json, text/event-stream" },
    body: JSON.stringify({ jsonrpc: "2.0", method, params, id: 1 }) });
  assert.equal(res.status, 200);
  const reply = (await res.json()).result;
  assert.ok(reply && !reply.isError, "Public directory unavailable");
  return reply;
}
const tool = (await rpc("tools/list")).tools.find(row => row.name === "hospital_search");
const catalogs = tool.inputSchema.oneOf?.map(x => x.properties.catalog?.const) || [];
assert.ok(catalogs.includes("med123-public") && !catalogs.includes("med123"));
assert.ok(tool.inputSchema.oneOf.some(x => x.properties.catalog?.const === "med123-public" &&
  x.properties.website_only?.type === "boolean"));
const call = async args => {
  const { structuredContent: data } = await rpc("tools/call", {
    name: "hospital_search", arguments: { catalog: "med123-public", locale: "zh", ...args },
  });
  assert.equal(data.catalog, "med123-public");
  assert.equal(data.count, 1);
  const row = data.results[0];
  assert.equal(row.scope, "institution");
  return row;
};
const hospital = await call({ query: "Jishuitan", limit: 1 });
assert.equal(hospital.name_zh, "北京积水潭医院");
assert.ok(hospital.evidence.some(e => e.direction === "orthopedics" && e.checked_on));
assert.equal((await call({ hospital_id: hospital.id })).id, hospital.id);
assert.equal((await call({ city: "北京", query: "积水潭", direction: "orthopedics", limit: 1 })).id, hospital.id);

// Exercise a website-backed institution outside the bundled specialty index.
const query = "四川大学华西第四医院";
const institution = await call({ query, website_only: true, limit: 1 });
assert.equal(institution.name_zh, query);
assert.ok(institution.evidence.some(e => e.kind === "official_website" && /^https?:\/\//.test(e.source_url)));
console.log("Med123 public search, profile, specialty and official website checks passed");
