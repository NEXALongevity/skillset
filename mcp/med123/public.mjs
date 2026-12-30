// Med123 L1. Only the application's named object can respond. No public HTTP entry.
export default { fetch: () => new Response(null, { status: 404 }) };

const ORIGIN = "https://med123.nxlongevity.com";
const TOPICS = new Set(["oncology", "cardio-cerebrovascular", "reproductive", "checkup-longevity",
  "tcm", "hematology", "orthopedics", "aesthetics"]);
const PERIOD = 86_400_000;
function check(ok, status = 503) {
  if (!ok) throw Object.assign(new Error("Unavailable"), { status });
}
const decode = text => text.replaceAll("&quot;", '"').replaceAll("&#39;", "'").replaceAll("&amp;", "&").trim();
const day = value => /^\d{4}-\d\d-\d\d$/.test(value) && Number.isFinite(Date.parse(value)) &&
  new Date(value).toISOString().slice(0, 10) === value && value <= new Date().toISOString().slice(0, 10);
const textOK = (s, max) => typeof s === "string" && s.length > 1 && s.length <= max &&
  s === s.trim() && /\p{L}/u.test(s) && !/\d{7}/.test(s.replace(/\D/g, "")) &&
  /^[\p{L}\p{M}\p{N} .,'&()（）·’\-]+$/u.test(s);

function validate(r) {
  const fields = r?.operation === "profile" ? ["hospital_id"] : ["query", "city", "direction", "limit", "website_only"];
  check(r?.version === "1" && ["zh", "en"].includes(r.locale) &&
    Object.keys(r).every(k => ["version", "operation", "locale", ...fields].includes(k)), 400);
  if (r.operation === "profile") {
    check(typeof r.hospital_id === "string" && /^pub-[0-9a-f-]{36}$/.test(r.hospital_id), 400);
    return;
  }
  check((r.query || r.city || r.direction) && Number.isInteger(r.limit) && r.limit >= 1 && r.limit <= 3 &&
    (r.website_only === undefined || typeof r.website_only === "boolean") &&
    (r.query === undefined || textOK(r.query, 80)) && (r.city === undefined || textOK(r.city, 48)) &&
    (r.direction === undefined ? r.operation === "search" : r.operation === "specialty" && TOPICS.has(r.direction)), 400);
}

async function readPage(path) {
  const res = await fetch(ORIGIN + path, {
    method: "GET", redirect: "manual", cache: "no-store", signal: AbortSignal.timeout(6000),
    headers: { Accept: "text/html", "X-NEXA-Client": "med123-public-query/1" },
  });
  check(res.status === 200, [404, 429].includes(res.status) ? res.status : 503);
  check(/^text\/html\b/i.test(res.headers.get("content-type")) && Number(res.headers.get("content-length")) <= 131072);
  const html = await res.text();
  check(html.length <= 131072 && html.includes(" | Med123</title>") && html.includes("</main>"));
  return html.split("<main>")[1]?.split("</main>")[0] || "";
}

// The public Beta exposes server-rendered pages. Never page through results or treat a name match as a specialty.
async function search(r) {
  const params = new URLSearchParams();
  const terms = [];
  if (r.city && /\p{Script=Han}/u.test(r.city)) params.set("city", r.city.replace(/市$/, ""));
  else if (r.city) terms.push(r.city);
  if (r.query) terms.push(r.query);
  if (terms.length) params.set("q", terms.join(" "));
  if (r.direction) params.set("topic", r.direction);
  // Let Med123 apply the evidence filter to the entire index before limiting results.
  if (r.website_only) params.set("evidence", "site");
  check((params.get("q") || "").length <= 80, 400);
  const page = await readPage("/search?" + params);
  if (r.website_only) {
    const filters = page.match(/<select name="evidence"[^>]*>(.*?)<\/select>/s)?.[1];
    check(filters && /<option value="site"\s+selected>/.test(filters));
  }
  const n = page.match(/<h2>(\d+) institutions?<\/h2>/);
  check(n);
  const count = Number(n[1]);
  const hits = [...page.matchAll(/<a class="row" href="\/hospital\/([a-z0-9-]{1,80})"><div><strong>([^<>]+)<\/strong><small>([^<>]*)<\/small>(?:<small class="hint">[^<>]*<\/small>)?<\/div>\s*<span>([^<>]+)<\/span>/g)];
  check(hits.length === Math.min(count, 8) && (count || page.includes("No matching hospitals.")));
  const chosen = hits.filter(([, , , , city]) => !r.city || decode(city).split(" · ").some(part =>
    part.toLowerCase() === r.city.toLowerCase().replace(/市$/, "")));
  check(!count || chosen.length);
  return { hits: chosen.slice(0, r.limit), truncated: count > r.limit || count > chosen.length };
}

function governmentSource(url) {
  const u = new URL(url);
  return ["http:", "https:"].includes(u.protocol) && u.hostname.endsWith(".gov.cn") &&
    !u.port && !u.username && !u.password && !u.search && !u.hash && url.length <= 512;
}

// An official page must agree with the Website field of this institution. Keep
// HTTP-only references as supplied, never probe them or infer a verification date.
function officialWebsite(page) {
  const facts = page.match(/<section class="facts">(.*?)<\/section>/s)?.[1] || "";
  const domains = [...facts.matchAll(/<small>Website<\/small>\s*<strong>([^<>]+)<\/strong>/g)];
  const markers = [...page.matchAll(/<p>\s*(?:<a rel="noreferrer" href="([^"]+)">Official page\s*(?:<svg\b[^>]*>.*?<\/svg>)?<\/a>|Official address \(HTTP only\):\s*([^<>\s]+))\s*(?:·\s*Source checked ([\d-]+)\s*)?<\/p>/gs)];
  if (!markers.length) {
    check(!domains.length || (domains.length === 1 && domains[0][1] === "Not verified"));
    return null;
  }
  check(domains.length === 1 && markers.length === 1);
  const [, https, http, date] = markers[0];
  const source_url = decode(https || http);
  const domain = decode(domains[0][1]).toLowerCase();
  const u = new URL(source_url);
  check(source_url.length <= 1024 && !/[\s<>\\\x00-\x1f\x7f]/.test(source_url) &&
    source_url.startsWith(https ? "https://" : "http://") &&
    source_url.split(/[/?#]/)[2].toLowerCase() === domain && u.hostname === domain &&
    /^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$/.test(domain) &&
    !/\.(?:local|internal|localhost|invalid|test|onion|home|lan)$/.test(domain) &&
    (date === undefined || day(date)));
  return { kind: "official_website", source_url, checked_on: date ?? null };
}

async function details(slug, locale, direction) {
  check(/^[a-z0-9-]{1,80}$/.test(slug));
  const page = await readPage("/hospital/" + slug);
  const article = page.match(/<article>(.*?)<\/article>/s)?.[1];
  const zh = article?.match(/<(?:h1|p) lang="zh">([^<>]+)<\/(?:h1|p)>/)?.[1];
  const en = article?.match(/<h1>([^<>]+)<\/h1>/)?.[1];
  const city = article?.match(/href="\/search\?city=[^"]+">\s*(?:<svg\b[^>]*>.*?<\/svg>)?\s*([^<>]+)<\/a>/s)?.[1];
  check(zh && city);
  const areas = decode(city).split(" · ");
  const name_zh = decode(zh), name_en = en ? decode(en) : undefined;
  check(areas.length === 2 && areas.every(c => textOK(c, 48)) &&
    textOK(name_zh, 140) && (!name_en || textOK(name_en, 180)));
  const directory_url = ORIGIN + "/hospital/" + slug;
  const evidence = [], directions = [];
  const gov = page.match(/<span>Government listing · ([^<>]+)<\/span><a rel="noreferrer" href="([^"]+)"/);
  if (gov) {
    const link = decode(gov[2]);
    evidence.push({ kind: "government_listing", source_date: day(gov[1]) ? gov[1] : null,
      source_url: governmentSource(link) ? link : directory_url });
  }
  for (const [, topic, date, url] of page.matchAll(/<div class="reference"><a href="\/search\?topic=([a-z-]+)">[^]*?<\/a>\s*<span>Source checked ([\d-]+)<\/span>\s*<a href="([^"]+)"/g)) {
    check(TOPICS.has(topic) && day(date) && !directions.includes(topic));
    check(/^https:\/\/github\.com\/NEXALongevity\/skillset\/blob\/[a-f0-9]{40}\/data\/hospitals\/[a-z-]+\.yaml$/.test(url)
      && url.endsWith("/" + topic + ".yaml"));
    directions.push(topic);
    evidence.push({ kind: "specialty_reference", direction: topic, checked_on: date, source_url: url });
  }
  const website = officialWebsite(page);
  if (website) evidence.push(website);
  check(evidence.length && (!direction || directions.includes(direction)));
  const primary = (direction && evidence.find(e => e.direction === direction)) || evidence[0];
  return { name_zh, name_en, city: areas[locale === "zh" ? 1 : 0], city_en: areas[0], city_zh: areas[1], directions, strengths: [],
    directory_url, evidence, source_url: primary.source_url, verified_on: primary.checked_on ?? null,
    valid_until: null, freshness: "unknown", confidence: "not_assessed", scope: "institution" };
}

async function fingerprint(row) {
  const input = new TextEncoder().encode(JSON.stringify([row.name_zh, row.name_en, row.city_zh, row.city_en, row.directory_url, row.evidence]));
  return [...new Uint8Array(await crypto.subtle.digest("SHA-256", input))].join(".");
}

export class Med123Directory {
  constructor(state) { this.storage = state.storage; }
  async alarm() {
    const record = await this.storage.get("budget");
    if (!record || record.day < Math.floor(Date.now() / PERIOD)) await this.storage.deleteAll();
  }
  async fetch(request) {
    const send = (status, o = {}) => Response.json(o, { status, headers: { "Cache-Control": "private, no-store" } });
    try {
      check(request.method === "POST" && request.url === "https://med123.internal/v1/public/query", 404);
      const r = await request.json();
      validate(r);
      const now = Date.now(), today = Math.floor(now / PERIOD), minute = Math.floor(now / 60000);
      const selected = await this.storage.transaction(async tx => {
        let b = await tx.get("budget");
        if (!b || b.day !== today) b = { day: today, calls: 0, entries: [] };
        if (b.minute !== minute) { b.minute = minute; b.recent = 0; }
        check(b.calls < 40 && b.recent < 8, 429);
        b.calls++; b.recent++;
        await tx.put("budget", b);
        return r.hospital_id ? b.entries.find(e => e.id === r.hospital_id && e.until > now) : null;
      });
      await this.storage.setAlarm((today + 1) * PERIOD + 1000);
      let results, truncated = false;
      if (r.operation === "profile") {
        check(selected, 404);
        const row = await details(selected.slug, r.locale);
        check(selected.signature === await fingerprint(row) && selected.until > Date.now(), 404);
        results = [{ ...row, id: selected.id }];
      } else {
        const page = await search(r);
        truncated = page.truncated;
        const rows = await Promise.all(page.hits.map(async ([, slug, primary, secondary, city]) => {
          const item = await details(slug, r.locale, r.direction);
          check(!r.website_only || item.evidence.some(e => e.kind === "official_website"));
          check([decode(primary), decode(secondary)].includes(item.name_zh) && decode(city).split(" · ").includes(item.city));
          return { item, slug, signature: await fingerprint(item), id: "pub-" + crypto.randomUUID() };
        }));
        check(new Set(rows.map(row => row.slug)).size === rows.length);
        results = await this.storage.transaction(async tx => {
          const b = await tx.get("budget");
          check(b?.day === today);
          const out = rows.map(row => {
            let entry = b.entries.find(e => e.slug === row.slug);
            if (!entry) { entry = { slug: row.slug }; b.entries.push(entry); }
            if (entry.signature !== row.signature || entry.until <= now) {
              Object.assign(entry, { signature: row.signature, id: row.id, until: now + 600000 });
            }
            return { ...row.item, id: entry.id };
          });
          check(b.entries.length <= 18, 429);
          await tx.put("budget", b);
          return out;
        });
      }
      return send(200, { version: "1", as_of: new Date().toISOString().slice(0, 10), results, truncated });
    } catch (error) {
      return send([400, 404, 429].includes(error?.status) ? error.status : 503);
    }
  }
}
