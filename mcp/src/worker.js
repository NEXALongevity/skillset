// NEXA Medical Travel MCP — Cloudflare Worker (Streamable HTTP, JSON responses)
// Tools: visa & entry policy, cost estimate & quote comparison, credential verification,
// hospital/doctor directory (NEXA Care when enabled, else the 8-center open snapshot) and a NEXA consultation link.
// Only legacy open data is bundled. Authorized Med123 queries use a separate server-side path.
// © NEXA Longevity · Apache-2.0 (code) · CC BY 4.0 (open data) · MCP Terms (NEXA Care directory)

const SERVER = { name: "nexa-medical-travel", version: "0.3.0" };
const PROTOCOL_VERSIONS = ["2025-06-18", "2025-03-26", "2024-11-05"];
const DISCLAIMER =
  "Information only, not medical, legal or immigration advice. Verify with the official source before acting. 仅供参考，以官方与执业医生意见为准。";
const SITE = "https://skills.nxlongevity.com";
const TERMS_URL = "https://github.com/NEXALongevity/skillset/blob/main/mcp/TERMS.md";
const CARE_ORIGIN = "https://care.nxlongevity.com";
// Legacy reference search only. Its records are served only when the Worker has CARE_MCP_BASE set
// (Care's MCP view, which returns published records explicitly cleared for MCP). Unset = open snapshot only.
const careCache = new Map();
async function careGet(env, path, params) {
  const base = env && typeof env.CARE_MCP_BASE === "string" ? env.CARE_MCP_BASE.trim() : "";
  if (!base) return null;
  let u;
  try {
    u = new URL(base.replace(/\/+$/, "") + path);
  } catch (_) {
    return { error: "care_unavailable" };
  }
  for (const [k, v] of Object.entries(params || {})) {
    if (v !== undefined && v !== null && v !== "") u.searchParams.set(k, String(v));
  }
  const key = u.toString();
  const hit = careCache.get(key);
  if (hit && Date.now() - hit.at < 300000) return hit.body;
  try {
    const r = await fetch(key, {
      headers: { Accept: "application/json", "X-NEXA-Client": "nexa-mcp/" + SERVER.version },
      cf: { cacheTtl: 300 },
    });
    if (!r.ok) return { error: "care_unavailable", status: r.status };
    const body = await r.json();
    careCache.set(key, { at: Date.now(), body });
    return body;
  } catch (_) {
    return { error: "care_unavailable" };
  }
}
const DATA_URL = "https://raw.githubusercontent.com/NEXALongevity/skillset/main/mcp/dist/data.json";
// Bundled builds set globalThis.__NEXA_DATA; the lean build loads the published data file (cached 10 min).
let DATA = globalThis.__NEXA_DATA || null;
let loadedAt = 0;
async function ensureData() {
  if (globalThis.__NEXA_DATA) return;
  if (DATA && Date.now() - loadedAt < 600000) return;
  const r = await fetch(DATA_URL, { cf: { cacheTtl: 600, cacheEverything: true } });
  if (!r.ok) { if (DATA) return; throw new Error("data unavailable: " + r.status); }
  DATA = await r.json(); loadedAt = Date.now();
}

// ---------- helpers ----------
const norm = (s) => String(s || "").trim().toLowerCase().replace(/[\s._-]+/g, " ");
const daysBetween = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 86400000);
const addDays = (d, n) => new Date(Date.parse(d) + n * 86400000).toISOString().slice(0, 10);
const round2 = (n) => Math.round(n * 100) / 100;

function resolveCountry(input) {
  const v = DATA.visa;
  const raw = String(input || "").trim();
  if (!raw) return null;
  if (v.aliases[raw]) return v.aliases[raw];
  const n = norm(raw);
  for (const [k, val] of Object.entries(v.aliases)) if (norm(k) === n) return val;
  const all = [...v.unilateral_visa_free, ...v.mutual_exemption_ordinary].map((e) => e.country)
    .concat(Object.keys(v.regional));
  return all.find((c) => norm(c) === n) || raw;
}
const src = (id) => ({ id, ...DATA.visa.sources[id] });

// ---------- visa ----------
function visaEntryOptions(a) {
  const v = DATA.visa;
  const country = resolveCountry(a.nationality);
  if (!country) throw new Error("nationality is required");
  const passport = norm(a.passport_type || "ordinary");
  const stay = Number(a.stay_days || 0);
  const entry = a.entry_date || null;
  const exit = entry && stay ? addDays(entry, stay) : null;
  const purpose = norm(a.purpose || "medical");
  const medical = /medic|treat|surg|hospital|就医|治疗|手术|住院|体检|check|exam/.test(purpose);
  const options = [], risks = [], ask = [];

  if (v.regional[country]) {
    return { nationality: country, as_of: v.as_of, summary: v.regional[country], options: [], risks: [], ask_embassy: [], sources: [], disclaimer: DISCLAIMER };
  }
  if (passport !== "ordinary") {
    ask.push("Diplomatic, service and official passports follow separate agreements: check the MFA Mutual Visa Exemption List and confirm with the embassy.");
  }

  const uni = v.unilateral_visa_free.find((e) => e.country === country);
  if (uni && passport === "ordinary") {
    const o = { route: "Unilateral visa-free entry 单方面免签", may_apply: true, max_days: uni.max_days, valid_from: uni.valid_from || null, valid_until: uni.valid_until, listed_purposes: uni.purposes, medical_listed: false, source: src(uni.source) };
    if (stay > uni.max_days) { o.may_apply = false; o.reason = `Stay of ${stay} days exceeds ${uni.max_days}-day limit`; }
    if (entry && uni.valid_from && entry < uni.valid_from) { o.may_apply = false; o.reason = `Policy starts ${uni.valid_from}`; }
    if (entry && entry > uni.valid_until) { o.may_apply = false; o.reason = `Policy currently published only until ${uni.valid_until}`; }
    if (exit && exit > uni.valid_until && entry <= uni.valid_until) risks.push(`Planned exit ${exit} is after the published end date ${uni.valid_until}. Re-check before travel; the policy may or may not be extended.`);
    options.push(o);
  }
  const mut = v.mutual_exemption_ordinary.find((e) => e.country === country);
  if (mut && passport === "ordinary") {
    const o = { route: "Mutual visa exemption agreement 互免签证协定", may_apply: stay < 30 || !stay, in_force_since: mut.in_force_since, max_days: "less than 30 days per entry (official note)", medical_listed: false, source: src(mut.source) };
    if (stay >= 30) o.reason = `Stay of ${stay} days is not less than 30 days`;
    if (mut.note) o.note = mut.note;
    options.push(o);
  }
  if (a.onward_ticket) {
    options.push({ route: "240-hour visa-free transit 240 小时过境免签", may_apply: stay <= 10 ? "check nationality list" : false, conditions: v.transit_240h.conditions, activities: v.transit_240h.activities, eligible_countries: v.transit_240h.countries_count, ports: v.transit_240h.ports_count, nationality_list_bundled: false, reason: stay > 10 ? "Stay longer than 240 hours" : undefined, source: src(v.transit_240h.source) });
  }
  if (/hainan|海南/.test(norm(a.destination_province))) {
    options.push({ route: "Hainan 30-day visa-free entry 海南 30 天免签", may_apply: stay <= 30 ? "check nationality list" : false, conditions: v.hainan_30d.conditions, eligible_countries: v.hainan_30d.countries_count, nationality_list_bundled: false, source: src(v.hainan_30d.source) });
  }
  options.push({ route: "Apply for a visa 申请签证", may_apply: true, note: "Always available. Ask the Chinese embassy or consulate (or the official visa application service centre) which category fits medical treatment and what hospital documents are needed." });

  if (!uni && !mut && country !== "China") {
    risks.push(`${country} is not in this dataset's visa-free lists (as of ${v.as_of}). Treat a visa as required unless the official sources say otherwise.`);
  }
  if (medical && options.some((o) => o.medical_listed === false && o.may_apply === true)) {
    risks.push(v.medical_purpose_note);
    ask.push("Does visa-free entry cover outpatient visits, check-ups, admission or surgery for this traveller?");
  }
  if (stay > 25) risks.push("Long stays leave little buffer for complications or delayed discharge; a visa usually gives more room.");

  const viable = options.filter((o) => o.may_apply === true && o.route.indexOf("Apply") !== 0);
  let summary;
  if (!viable.length) summary = "Apply for a visa.";
  else if (medical) summary = `${viable.map((o) => o.route).join(" / ")} may apply by nationality and length of stay, but medical treatment is not a listed purpose. Confirm with the embassy, or apply for a visa (safest for admission or surgery).`;
  else summary = `${viable.map((o) => o.route).join(" / ")} may apply. Verify before booking.`;

  return { nationality: country, passport_type: passport, stay_days: stay || null, entry_date: entry, estimated_exit: exit, as_of: v.as_of, summary, options, risks, ask_embassy: ask, sources_checked: Object.keys(v.sources).map(src), next: "Hand over to the visa-itinerary Skill for documents and day-by-day plan: " + SITE + "/skills/visa-itinerary.html", disclaimer: DISCLAIMER };
}

function visaPolicySources() {
  const v = DATA.visa;
  return { as_of: v.as_of, dataset: v.dataset, sources: Object.keys(v.sources).map(src), unilateral_countries: v.unilateral_visa_free.map((e) => e.country), mutual_exemption_ordinary_countries: v.mutual_exemption_ordinary.map((e) => e.country), not_bundled: ["240-hour transit nationality list (57)", "Hainan 30-day nationality list (61)"], disclaimer: DISCLAIMER };
}

// ---------- cost ----------
function costChecklist(a) {
  const c = DATA.costs;
  const dir = norm(a.direction).replace(/ /g, "-");
  const items = c.directions[dir];
  if (!items) throw new Error(`Unknown direction. Use one of: ${Object.keys(c.directions).join(", ")}`);
  return { direction: dir, as_of: c.as_of, medical_items: items, travel_items: c.common.travel, service_items: c.common.service, note: c.note };
}

function costEstimate(a) {
  const items = Array.isArray(a.items) ? a.items : [];
  if (!items.length) throw new Error("items is required: [{category, name, amount | amount_min+amount_max, currency, source}]");
  const pct = a.contingency_pct === undefined ? 15 : Number(a.contingency_pct);
  if (!Number.isFinite(pct) || pct < 0) throw new Error("contingency_pct must be a non-negative number");
  const fx = a.fx; // {from, to, rate, date}
  const byCur = {}, pending = [], unsourced = [];
  for (const it of items) {
    const lo = it.amount_min ?? it.amount, hi = it.amount_max ?? it.amount;
    if (lo == null && hi == null) { pending.push(it.name); continue; }
    if (!Number.isFinite(lo) || !Number.isFinite(hi) || lo < 0 || hi < lo) {
      throw new Error("Invalid cost range for " + it.name + ": provide a non-negative amount or ordered minimum and maximum");
    }
    const cur = (it.currency || "CNY").toUpperCase();
    const cat = ["medical", "travel", "service"].includes(it.category) ? it.category : "other";
    byCur[cur] ??= { medical: [0, 0], travel: [0, 0], service: [0, 0], other: [0, 0] };
    byCur[cur][cat][0] += lo; byCur[cur][cat][1] += hi;
    if (!String(it.source || "").trim()) unsourced.push(it.name);
  }
  const totals = {};
  for (const [cur, cats] of Object.entries(byCur)) {
    const low = Object.values(cats).reduce((s, x) => s + x[0], 0);
    const highBase = Object.values(cats).reduce((s, x) => s + x[1], 0);
    totals[cur] = { subtotals: Object.fromEntries(Object.entries(cats).filter(([, x]) => x[1]).map(([k, x]) => [k, { low: round2(x[0]), high: round2(x[1]) }])), low: round2(low), high: round2(highBase * (1 + pct / 100)) };
  }
  let converted = null;
  if (fx && fx.from && fx.to && fx.rate != null) {
    const F = fx.from.toUpperCase(), T = fx.to.toUpperCase(), r = Number(fx.rate);
    if (!Number.isFinite(r) || r <= 0 || F === T) throw new Error("fx requires distinct currencies and a positive rate");
    const t = { low: 0, high: 0 };
    for (const [cur, x] of Object.entries(totals)) {
      if (cur === T) { t.low += x.low; t.high += x.high; }
      else if (cur === F) { t.low += x.low * r; t.high += x.high * r; }
      else { t.unconverted = (t.unconverted || []).concat(cur); }
    }
    converted = { currency: T, low: round2(t.low), high: round2(t.high), rate: `1 ${F} = ${r} ${T}`, rate_date: fx.date || "not given", rate_source: "user-supplied", unconverted: t.unconverted };
  }
  let missing = [];
  if (a.direction) {
    try {
      const names = items.map((i) => norm(i.name));
      missing = costChecklist({ direction: a.direction }).medical_items.filter((m) => !names.some((n) => n && (norm(m).includes(n) || n.includes(norm(m).split(" ")[0]))));
    } catch (_) {}
  }
  return { method: `low = sum of minimums; high = sum of maximums × (1 + ${pct}% contingency)`, totals_by_currency: totals, converted, pending_quote: pending, without_source: unsourced, checklist_items_not_in_quote: missing, stay_days: a.stay_days || null, notes: ["All amounts were supplied by the user or a written quote; this tool holds no price data.", "Pending items are excluded from totals. Confirm deposits, refunds and final settlement with the provider."], disclaimer: DISCLAIMER };
}

function compareQuotes(a) {
  const quotes = Array.isArray(a.quotes) ? a.quotes : [];
  if (quotes.length < 2) throw new Error("quotes needs at least two entries: [{label, currency, items:[{name, amount, included?}]}]");
  const rows = new Map();
  const totals = quotes.map((q, qi) => {
    if (!Array.isArray(q.items)) throw new Error("Each quote needs an items array");
    let total = 0;
    for (const it of q.items) {
      const key = norm(it.name);
      if (!key) throw new Error("Every quote item needs a name");
      if (!rows.has(key)) rows.set(key, { item: it.name, values: Array(quotes.length).fill(null), statuses: Array(quotes.length).fill("missing") });
      const row = rows.get(key);
      if (row.statuses[qi] !== "missing") throw new Error("Duplicate item in quote " + (qi + 1) + ": " + it.name);
      if (it.amount != null && (!Number.isFinite(it.amount) || it.amount < 0)) throw new Error("Invalid amount for " + it.name);
      if (it.included === false) {
        row.statuses[qi] = "excluded";
        row.values[qi] = it.amount ?? "excluded";
      } else if (it.amount != null) {
        row.statuses[qi] = "priced";
        row.values[qi] = it.amount;
        total += it.amount;
      } else {
        row.statuses[qi] = it.included ? "included" : "unpriced";
        row.values[qi] = it.included ? "included" : "listed, no amount";
      }
    }
    return { quote: q.label, currency: (q.currency || "CNY").toUpperCase(), listed_total: round2(total) };
  });
  const table = [...rows.values()];
  const gaps = quotes.map((q, qi) => {
    const itemsWithStatus = (status) => table.filter((row) => row.statuses[qi] === status).map((row) => row.item);
    return { quote: q.label, missing_items: itemsWithStatus("missing"), excluded_items: itemsWithStatus("excluded"), unpriced_items: itemsWithStatus("unpriced") };
  });
  let not_in_any = [];
  if (a.direction) {
    try { not_in_any = costChecklist({ direction: a.direction }).medical_items.filter((m) => !table.some((r) => norm(m).includes(norm(r.item)) || norm(r.item).includes(norm(m).split(" ")[0]))); } catch (_) {}
  }
  return { table, gaps, listed_totals: totals, checklist_items_not_in_any_quote: not_in_any, mixed_currencies: new Set(totals.map((item) => item.currency)).size > 1, caution: "Check scope and currency before comparing. Listed totals exclude missing, unpriced and explicitly excluded items.", disclaimer: DISCLAIMER };
}

// ---------- credentials ----------
function credentialLookup(a) {
  const q = norm(a.name);
  if (!q) throw new Error("name is required");
  const hits = DATA.hospitals.filter((h) => norm(h.name_zh).includes(q) || norm(h.name_en).includes(q) || q.includes(norm(h.name_zh)) || (h.id && norm(h.id) === q))
    .filter((h) => !a.direction || h.directions.includes(a.direction))
    .slice(0, 10)
    .map((h) => ({ id: h.id, name_zh: h.name_zh, name_en: h.name_en, city: h.city, type: h.type, directions: h.directions, ranking: h.ranking || null, source_list: h.source_list, source_url: h.source_url, verified_on: h.verified_on }));
  return { query: a.name, found: hits.length > 0, results: hits, coverage: "NEXA knowledge base v0.2: 8 medical centers — Fudan 2023 specialty reputation rankings (oncology, cardio-cerebrovascular, reproductive, checkup-longevity, orthopedics, aesthetics, spotlight hematology) plus NATCM 2025 dual-designated National TCM Medical Center hospitals. Not found here does not mean unlicensed.", next: "Verify licences through official channels with verification_guide.", disclaimer: DISCLAIMER };
}

function verificationGuide(a) {
  const vc = DATA.channels;
  const types = String(a.target_type || "").split(/[,+\s]+/).filter(Boolean);
  if (!types.length) throw new Error(`target_type is required: ${Object.keys(vc.channels).join(", ")}`);
  const out = {};
  for (const t of types) {
    if (!vc.channels[t]) throw new Error(`Unknown target_type '${t}'. Use: ${Object.keys(vc.channels).join(", ")}`);
    out[t] = vc.channels[t];
  }
  return { as_of: vc.as_of, channels: out, record_template: { item: "", channel_url: "", checked_on: "YYYY-MM-DD", result: "match | mismatch | not found", evidence: "screenshot path" }, rules: ["Only mark verified when you saw the official record.", "Not found ≠ unlicensed; record as unverified.", "Re-verify every 12 months."], note: vc.note, disclaimer: DISCLAIMER };
}

// ---------- access application ----------
function applicationUrl(configuredUrl, attribution = null) {
  if (!configuredUrl) return null;
  try {
    const url = new URL(configuredUrl);
    if (url.origin !== CARE_ORIGIN || url.username || url.password) return null;
    url.searchParams.set("source", "skillset");
    url.searchParams.set("medium", "mcp");
    if (attribution && typeof attribution === "object") {
      const us = cleanBeaconTag(attribution.utm_source, "");
      const uc = cleanBeaconTag(attribution.utm_campaign, "");
      if (us && us !== "direct" && us !== "none") url.searchParams.set("utm_source", us);
      if (uc && uc !== "none") url.searchParams.set("utm_campaign", uc);
    }
    return url.toString();
  } catch (_) {
    return null;
  }
}

function accessApplication(args, env) {
  if (Object.keys(args).length) throw new Error("This tool takes no arguments. Enter application details only in the NEXA Care form.");
  const url = applicationUrl(env.MCP_ACCESS_APPLICATION_URL);
  return url
    ? { status: "available", application_url: url, next: "Submit the application in NEXA Care. NEXA reviews requests before granting access." }
    : { status: "unavailable", application_url: null, next: "Applications are not currently available. Contact NEXA to discuss access." };
}

// ---------- directory (NEXA Care when enabled, else 8-center open snapshot) ----------
const DIRECTIONS = [
  "oncology",
  "cardio-cerebrovascular",
  "reproductive",
  "checkup-longevity",
  "tcm",
  "hematology",
  "orthopedics",
  "aesthetics",
];
const CONSULT_LOCALES = ["en", "zh", "id", "ar", "fr", "es", "ru"];

function consultLink(lang) {
  const u = new URL("/start", CARE_ORIGIN);
  u.searchParams.set("lang", CONSULT_LOCALES.includes(lang) ? lang : "en");
  u.searchParams.set("source", "nexa-mcp");
  u.searchParams.set("medium", "mcp");
  return u.toString();
}

function snapshotHospitals(a) {
  const q = norm(a.query);
  const city = norm(a.city);
  const dir = a.direction ? norm(a.direction).replace(/ /g, "-") : null;
  if (dir && !DIRECTIONS.includes(dir)) {
    throw new Error(`Unknown direction '${a.direction}'. Use one of: ${DIRECTIONS.join(", ")}`);
  }
  const byId = new Map();
  for (const h of DATA.hospitals) {
    const cur = byId.get(h.id);
    if (!cur) {
      byId.set(h.id, {
        ...h,
        directions: [...(h.directions || [])],
        rankings: h.ranking ? [h.ranking] : [],
        strengths: [...(h.strengths || [])],
      });
      continue;
    }
    for (const d of h.directions || []) if (!cur.directions.includes(d)) cur.directions.push(d);
    if (h.ranking) cur.rankings.push(h.ranking);
    for (const s of h.strengths || []) if (!cur.strengths.includes(s)) cur.strengths.push(s);
  }
  let rows = [...byId.values()];
  if (dir) rows = rows.filter((h) => h.directions.includes(dir));
  if (city) rows = rows.filter((h) => norm(h.city).includes(city) || norm(h.province).includes(city));
  if (a.type) rows = rows.filter((h) => norm(h.type) === norm(a.type));
  if (q) {
    rows = rows.filter(
      (h) =>
        norm(h.name_zh).includes(q) ||
        norm(h.name_en).includes(q) ||
        norm(h.id).includes(q) ||
        h.strengths.some((s) => norm(s).includes(q)),
    );
  }
  const bestRank = (h) => {
    const ranks = h.rankings.map((r) => r.rank).filter((n) => typeof n === "number");
    return ranks.length ? Math.min(...ranks) : 999;
  };
  rows.sort((x, y) => bestRank(x) - bestRank(y) || String(x.id).localeCompare(String(y.id)));
  const limit = Math.max(1, Math.min(50, Number(a.limit || 10)));
  return rows.slice(0, limit).map((h) => ({
    id: h.id,
    name_zh: h.name_zh,
    name_en: h.name_en,
    city: h.city,
    province: h.province || null,
    type: h.type,
    directions: h.directions,
    rankings: h.rankings,
    strengths: h.strengths,
    source_list: h.source_list,
    source_url: h.source_url,
    verified_on: h.verified_on,
  }));
}

// Med123 proposal v1. This is an explicit, scoped MCP path only. Never retry on a legacy directory.
function publicHttps(value, allowServicePort = false) {
  if (typeof value !== "string" || value.length > 512 || !/^https:\/\//.test(value)) return false;
  try {
    const u = new URL(value);
    return !u.username && !u.password && (allowServicePort || !u.port) && !u.search && !u.hash &&
      /\.[a-z]{2,}$/.test(u.hostname) && !/\.(local|internal|localhost)$/.test(u.hostname);
  } catch { return false; }
}

function med123Enabled(env, auth) {
  return Array.isArray(auth?.scopes) && auth.scopes.includes("med123:read") &&
    Number.isSafeInteger(auth.monthly_quota) && auth.monthly_quota > 0 &&
    typeof env?.USAGE_KV?.get === "function" && typeof env.USAGE_KV.put === "function" &&
    typeof env.MED123_LIMITER?.limit === "function" && publicHttps(env.MED123_SEARCH_URL, true) &&
    typeof env.MED123_SERVICE_TOKEN === "string" && !!env.MED123_SERVICE_TOKEN.trim();
}

const med123Id = "^[A-Za-z0-9][A-Za-z0-9_-]{2,79}$";
function med123Schema(legacy, restricted, available) {
  const common = { catalog: { const: "med123", type: "string" }, locale: { type: "string", enum: ["zh", "en"] } };
  const search = S({ ...common, query: { type: "string", minLength: 2, maxLength: 80 },
    city: { type: "string", minLength: 2, maxLength: 48 }, direction: legacy.properties.direction,
    limit: { type: "integer", minimum: 1, maximum: 3, default: 3 } }, ["catalog"]);
  search.anyOf = ["query", "city", "direction"].map(field => ({ required: [field] }));
  const profile = S({ ...common, hospital_id: { type: "string", pattern: med123Id } }, ["catalog", "hospital_id"]);
  const oneOf = [legacy];
  if (restricted) oneOf.push(search, profile);
  if (available) {
    for (const schema of [search, profile]) {
      oneOf.push({ ...schema, properties: { ...schema.properties,
        catalog: { type: "string", const: "med123-public" },
        ...(schema === profile ? { hospital_id: { type: "string", pattern: "^pub-[a-f0-9-]{36}$" } } :
          { website_only: { type: "boolean", default: false,
            description: "Require an official website published by Med123. Does not verify services or international intake." } }) } });
    }
  }
  return { type: "object", oneOf };
}

const publicText = (s, max) => typeof s === "string" && s.length <= max && s === s.trim() &&
  /\p{L}/u.test(s) && !/\d{7}/.test(s) && /^[\p{L}\p{M}\p{N} .,'&()（）·’\-]+$/u.test(s);
const publicId = s => typeof s === "string" && new RegExp(med123Id).test(s);
const dateOnly = s => typeof s === "string" && /^\d{4}-\d\d-\d\d$/.test(s) &&
  Number.isFinite(Date.parse(s)) && new Date(s).toISOString().slice(0, 10) === s;

function med123Request(a) {
  const profile = Object.hasOwn(a, "hospital_id");
  const allowed = profile ? ["hospital_id"] : ["query", "city", "direction", "limit"];
  if (!profile && a.catalog === "med123-public") allowed.push("website_only");
  const { locale = "en", query, city, direction, limit = 3 } = a;
  if (!["med123", "med123-public"].includes(a.catalog) || !["en", "zh"].includes(locale) ||
      Object.keys(a).some(k => !["catalog", "locale", ...allowed].includes(k))) return null;
  if (profile) return publicId(a.hospital_id)
    ? { version: "1", operation: "profile", locale, hospital_id: a.hospital_id } : null;
  if (!(query || city || direction) || !Number.isInteger(limit) || limit < 1 || limit > 3 ||
      (a.website_only !== undefined && typeof a.website_only !== "boolean") ||
      (direction !== undefined && !DIRECTIONS.includes(direction)) ||
      (query !== undefined && (!publicText(query, 80) || query.length < 2)) ||
      (city !== undefined && (!publicText(city, 48) || city.length < 2))) return null;
  return { version: "1", operation: direction ? "specialty" : "search", locale, query, city, direction, limit,
    ...(a.website_only ? { website_only: true } : {}) };
}

// Rebuild the public projection. Unexpected fields, missing evidence and mismatched IDs fail the whole call.
function med123Response(body, request) {
  const today = new Date().toISOString().slice(0, 10);
  const { version, results, as_of, truncated } = body;
  if (version !== "1" || !dateOnly(as_of) || as_of > today || typeof truncated !== "boolean" ||
      Object.keys(body).some(k => !["version", "results", "as_of", "truncated"].includes(k)) ||
      !Array.isArray(results) || results.length > (request.limit ?? 1) ||
      (request.hospital_id && (truncated || results.length !== 1)) ||
      new Set(results.map(r => r.id)).size !== results.length) throw new Error();
  const rows = results.map(r => {
    const { id, name_zh, name_en, city, directions, strengths, source_url, verified_on, valid_until, confidence } = r;
    const fields = { id, name_zh, name_en, city, directions, strengths, source_url, verified_on, valid_until, confidence };
    if (Object.keys(r).some(k => !Object.hasOwn(fields, k)) || !publicId(id) ||
        (request.hospital_id && request.hospital_id !== id) || !publicText(name_zh, 120) ||
        (name_en !== undefined && !publicText(name_en, 160)) || !publicText(city, 48) ||
        !Array.isArray(directions) || directions.length > DIRECTIONS.length || !directions.every(d => DIRECTIONS.includes(d)) ||
        (request.direction && !directions.includes(request.direction)) ||
        !Array.isArray(strengths) || strengths.length > 8 || !strengths.every(s => publicText(s, 80)) ||
        !publicHttps(source_url) || !dateOnly(verified_on) || !dateOnly(valid_until) ||
        verified_on > as_of || valid_until < verified_on || !["low", "medium", "high"].includes(confidence)) throw new Error();
    const expired = today > valid_until;
    return { ...fields, strengths: expired ? [] : strengths, freshness: expired ? "expired" : "current" };
  });
  return { data_source: "Med123", as_of, truncated, count: rows.length, results: rows,
    license: "Controlled directory. No bulk use or redistribution.", disclaimer: DISCLAIMER };
}

// The L1 capability is a separate binding and catalog. No downgrade from restricted access.
async function publicDirectory(a, env, auth, ctx, peer) {
  const ns = env?.MED123_PUBLIC;
  if (!ns?.get || (!auth && !peer)) throw new Error("Med123 public directory unavailable.");
  const input = med123Request(a);
  if (!input) throw new Error("Use a public hospital name, city, specialty or one selected public ID.");
  try {
    const key = await sha256Hex("l1:" + (auth ? "key:" + auth.id : "peer:" + peer));
    const bound = ns.get(ns.idFromName(key));
    recordToolCall("hospital_search", env, ctx, auth);
    const response = await bound.fetch("https://med123.internal/v1/public/query", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(input),
    });
    if (response.status === 429) return { error: "rate" };
    if (response.status === 404) return { error: "selection" };
    if (response.status === 400) return { error: "filters" };
    if (response.status !== 200) throw new Error();
    const { version, as_of, truncated, results } = await response.json();
    if (version !== "1" || !dateOnly(as_of) || typeof truncated !== "boolean" ||
        !Array.isArray(results) || results.length > (input.limit ?? 1) ||
        (input.hospital_id && (truncated || results.length !== 1 || results[0].id !== input.hospital_id)) ||
        new Set(results.map(row => row.id)).size !== results.length) throw new Error();
    const rows = results.map(row => {
      const { id, name_zh, name_en, city, city_en, city_zh, directions, directory_url, evidence, source_url, verified_on } = row;
      if (!publicId(id) || !id.startsWith("pub-") || !publicText(name_zh, 140) ||
          (name_en !== undefined && !publicText(name_en, 180)) || !publicText(city, 48) ||
          !publicText(city_en, 48) || !publicText(city_zh, 48) || city !== (input.locale === "zh" ? city_zh : city_en) ||
          !/^https:\/\/med123\.nxlongevity\.com\/hospital\/[a-z0-9-]{1,80}$/.test(directory_url) ||
          !Array.isArray(directions) || !directions.every(d => DIRECTIONS.includes(d)) ||
          (input.direction && !directions.includes(input.direction)) ||
          !Array.isArray(evidence) || !evidence.length || evidence.length > DIRECTIONS.length + 2 ||
          !evidence.some(e => e.source_url === source_url) || (verified_on !== null && !dateOnly(verified_on))) throw new Error();
      const references = evidence.map(({ kind, direction, source_url, checked_on, source_date }) => {
        const u = new URL(source_url);
        if (kind === "official_website") {
          if (typeof source_url !== "string" || source_url.length > 1024 || !/^https?:\/\//.test(source_url) ||
              u.username || u.password || u.port || /[\s<>\\]/.test(source_url) ||
              !/\.[a-z]{2,}$/.test(u.hostname) || /\.(local|internal|localhost)$/.test(u.hostname) ||
              (checked_on !== null && (!dateOnly(checked_on) || checked_on > as_of))) throw new Error();
          return { kind, source_url, checked_on };
        }
        if (u.search || u.hash || u.username || u.password || u.port) throw new Error();
        if (kind === "government_listing" && (source_date === null || dateOnly(source_date)) &&
            (source_url === directory_url || (["http:", "https:"].includes(u.protocol) && u.hostname.endsWith(".gov.cn"))))
          return { kind, source_url, source_date };
        if (kind === "specialty_reference" && directions.includes(direction) && dateOnly(checked_on) &&
            u.origin === "https://github.com" && u.pathname.endsWith("/" + direction + ".yaml"))
          return { kind, source_url, direction, checked_on };
        throw new Error();
      });
      const websites = references.filter(e => e.kind === "official_website");
      if (websites.length > 1 || (input.website_only && !websites.length) ||
          !directions.every(d => references.some(e => e.direction === d))) throw new Error();
      return { id, name_zh, name_en, city, city_en, city_zh, directions, strengths: [], directory_url, evidence: references,
        scope: "institution", source_url, verified_on, valid_until: null, freshness: "unknown", confidence: "not_assessed" };
    });
    return { data_source: "Med123", catalog: "med123-public", as_of, truncated, count: rows.length, results: rows,
      license: "Public references only. No bulk access. Specialty index based on NEXA Medical Travel Skills by NEXA Longevity (nxlongevity.com), CC BY 4.0. Grouped by institution, rankings omitted.",
      disclaimer: "Institution-level references only. Dates refer to sources. Campus, services, acceptance and availability are unverified. " + DISCLAIMER };
  } catch {
    return { error: "unavailable" };
  }
}

async function med123Search(args, env, auth, ctx, peer) {
  if (args.catalog === "med123-public") {
    const result = await publicDirectory(args, env, auth, ctx, peer);
    if (!result.error) return result;
    const errors = { rate: "Med123 public quota reached. Retry later.", filters: "Check public filters.",
      selection: "Med123 public selection expired or unavailable. Search again." };
    throw new Error(errors[result.error] || "Med123 public source unavailable. No substitute results returned.");
  }
  if (!med123Enabled(env, auth)) throw new Error("Med123 unavailable for this key or deployment.");
  const request = med123Request(args);
  if (!request) throw new Error("Invalid Med123 request. Send only public filters or one selected hospital ID.");
  try {
    const key = await sha256Hex("med123:" + auth.id);
    if ((await env.MED123_LIMITER.limit({ key }))?.success !== true) throw new Error();
    const recorded = await recordToolCall("hospital_search", env, ctx, auth);
    if (!recorded) throw new Error();
    const response = await fetch(env.MED123_SEARCH_URL, {
      method: "POST", redirect: "manual", signal: AbortSignal.timeout(5000),
      headers: { "Content-Type": "application/json", Accept: "application/json",
        Authorization: "Bearer " + env.MED123_SERVICE_TOKEN, "X-Med123-Consumer": key },
      body: JSON.stringify(request), cache: "no-store",
    });
    if (response.status !== 200 || !/^application\/json\s*(?:;|$)/i.test(response.headers.get("content-type"))) throw new Error();
    const reader = response.body.getReader();
    const decoder = new TextDecoder("utf-8", { fatal: true });
    let bytes = 0, text = "";
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      if ((bytes += value.byteLength) > 32768) { await reader.cancel(); throw new Error(); }
      text += decoder.decode(value, { stream: true });
    }
    return med123Response(JSON.parse(text + decoder.decode()), request);
  } catch {
    throw new Error("Med123 unavailable or response unverified. No substitute results returned.");
  }
}

function controlledQuery(args) {
  return args != null && ["catalog", "hospital_id", "website_only"].some(key => Object.hasOwn(args, key));
}

async function hospitalSearch(a, env) {
  if (controlledQuery(a)) throw new Error("Controlled catalogs require an authorized MCP request.");
  const dir = a.direction ? norm(a.direction).replace(/ /g, "-") : undefined;
  if (dir && !DIRECTIONS.includes(dir)) {
    throw new Error(`Unknown direction '${a.direction}'. Use one of: ${DIRECTIONS.join(", ")}`);
  }
  const locale = CONSULT_LOCALES.includes(a.locale) ? a.locale : "en";
  const care = await careGet(env, "/records", {
    kind: "institution",
    locale,
    q: a.query,
    city: a.city,
    direction: dir,
    limit: a.limit || 10,
  });
  if (care && !care.error && Array.isArray(care.items) && care.items.length > 0) {
    return {
      data_source: "NEXA Care",
      license: "NEXA MCP Terms of Use (not CC BY)",
      terms: TERMS_URL,
      as_of: care.asOf || null,
      count: care.items.length,
      truncated: Boolean(care.truncated),
      results: care.items,
      consult: consultLink(locale),
      disclaimer: DISCLAIMER,
    };
  }
  const results = snapshotHospitals(a);
  const careEmpty = Boolean(care && !care.error && Array.isArray(care.items) && care.items.length === 0);
  return {
    data_source: "NEXA open knowledge base (snapshot)",
    license: "CC BY 4.0 — attribution: NEXA Longevity",
    as_of: DATA.hospitals_as_of,
    count: results.length,
    results,
    care_status: care && care.error
      ? "NEXA Care directory temporarily unavailable; returned open snapshot."
      : careEmpty
        ? "NEXA Care directory enabled (0 matching published institutions); returned 8-specialty open snapshot."
        : "NEXA Care live directory not yet enabled on this endpoint; returned 8-center open snapshot.",
    consult: consultLink(locale),
    disclaimer: DISCLAIMER,
  };
}

async function doctorSearch(a, env) {
  const dir = a.direction ? norm(a.direction).replace(/ /g, "-") : undefined;
  if (dir && !DIRECTIONS.includes(dir)) {
    throw new Error(`Unknown direction '${a.direction}'. Use one of: ${DIRECTIONS.join(", ")}`);
  }
  const locale = CONSULT_LOCALES.includes(a.locale) ? a.locale : "en";
  const care = await careGet(env, "/records", {
    kind: "doctor",
    locale,
    q: a.query,
    direction: dir,
    city: a.city,
    hospital: a.hospital,
  });
  if (care && !care.error && Array.isArray(care.items)) {
    return {
      data_source: "NEXA Care",
      license: "NEXA MCP Terms of Use (not CC BY)",
      terms: TERMS_URL,
      as_of: care.asOf || null,
      count: care.items.length,
      truncated: Boolean(care.truncated),
      results: care.items,
      consult: consultLink(locale),
      disclaimer: DISCLAIMER,
    };
  }
  return {
    data_source: "NEXA Care",
    license: "NEXA MCP Terms of Use (not CC BY)",
    terms: TERMS_URL,
    count: 0,
    results: [],
    note: care && care.error
      ? "NEXA Care doctor directory is temporarily unavailable. Request a matched specialist directly via NEXA Care."
      : "NEXA Care doctor directory is not yet enabled on this MCP endpoint. Doctor records are maintained exclusively in NEXA Care; submit a request via the consultation link for a matched specialist.",
    consult: consultLink(locale),
    disclaimer: DISCLAIMER,
  };
}

function nexaConsultation(a) {
  const lang = CONSULT_LOCALES.includes(a.language) ? a.language : "en";
  return {
    url: consultLink(lang),
    language: lang,
    privacy: "This MCP server does not collect, store or forward patient information. Enter case details only on https://care.nxlongevity.com.",
    disclaimer: DISCLAIMER,
  };
}

// ---------- tool registry ----------
const S = (props, required = []) => ({ type: "object", properties: props, required, additionalProperties: false });
const TOOLS = {
  visa_entry_options: { group: "visa", fn: visaEntryOptions, description: "List China entry routes that may apply (unilateral visa-free, mutual exemption, 240-hour transit, Hainan 30-day, visa) for a nationality and stay length, with official sources, as-of date and medical-trip risks.", inputSchema: S({ nationality: { type: "string", description: "Passport country, English or Chinese name" }, passport_type: { type: "string", enum: ["ordinary", "diplomatic", "service", "official"], default: "ordinary" }, stay_days: { type: "integer", minimum: 1, description: "Total days in China including recovery and buffer" }, entry_date: { type: "string", description: "YYYY-MM-DD" }, purpose: { type: "string", description: "medical / check-up / wellness / companion / tourism" }, onward_ticket: { type: "boolean", description: "Holds an interline ticket to a third country" }, destination_province: { type: "string" } }, ["nationality"]) },
  visa_policy_sources: { group: "visa", fn: visaPolicySources, description: "Show the official sources, as-of date and country coverage of the bundled visa dataset.", inputSchema: S({}) },
  cost_checklist: { group: "cost", fn: costChecklist, description: "List the cost items to ask a provider about for a direction (no prices). Directions: oncology, cardio-cerebrovascular, reproductive, checkup-longevity, tcm, hematology, orthopedics, aesthetics, dental.", inputSchema: S({ direction: { type: "string" } }, ["direction"]) },
  cost_estimate: { group: "cost", fn: costEstimate, description: "Compute a transparent low/high cost range from user-supplied or quoted amounts, with contingency, optional user-supplied FX, pending items and checklist gaps. Holds no price data.", inputSchema: S({ items: { type: "array", items: { type: "object", properties: { category: { type: "string", enum: ["medical", "travel", "service", "other"] }, name: { type: "string" }, amount: { type: "number" }, amount_min: { type: "number" }, amount_max: { type: "number" }, currency: { type: "string" }, source: { type: "string" } }, required: ["name"] } }, direction: { type: "string" }, stay_days: { type: "integer" }, contingency_pct: { type: "number", default: 15 }, fx: { type: "object", properties: { from: { type: "string" }, to: { type: "string" }, rate: { type: "number" }, date: { type: "string" } } } }, ["items"]) },
  compare_quotes: { group: "cost", fn: compareQuotes, description: "Compare two or more provider quotes item by item, showing gaps and different scopes.", inputSchema: S({ quotes: { type: "array", items: { type: "object", properties: { label: { type: "string" }, currency: { type: "string" }, items: { type: "array", items: { type: "object", properties: { name: { type: "string" }, amount: { type: "number" }, included: { type: "boolean" } }, required: ["name"] } } }, required: ["label", "items"] } }, direction: { type: "string" } }, ["quotes"]) },
  credential_lookup: { group: "credentials", fn: credentialLookup, description: "Look up a hospital in the NEXA knowledge base (public ranking source, year, verified date).", inputSchema: S({ name: { type: "string", description: "Hospital name, Chinese or English" }, direction: { type: "string" } }, ["name"]) },
  hospital_search: { group: "directory", fn: hospitalSearch, description: "Search Chinese hospitals by name, city, specialty direction or type. Served from NEXA Care when enabled, otherwise from the 8-center open NEXA knowledge base. Every result carries its source and verified date.", inputSchema: S({ query: { type: "string", description: "Hospital name or specialty, Chinese or English (optional)" }, city: { type: "string", description: "City or province" }, direction: { type: "string", enum: DIRECTIONS }, type: { type: "string", enum: ["public", "private", "foreign"] }, locale: { type: "string", enum: CONSULT_LOCALES, default: "en" }, limit: { type: "integer", minimum: 1, maximum: 50, default: 10 } }) },
  doctor_search: { group: "directory", fn: doctorSearch, description: "Search doctors in the NEXA Care directory by name, specialty direction, city or hospital. Only published doctors explicitly cleared for public MCP use are returned.", inputSchema: S({ query: { type: "string" }, direction: { type: "string", enum: DIRECTIONS }, city: { type: "string" }, hospital: { type: "string", description: "Hospital name or id" }, locale: { type: "string", enum: CONSULT_LOCALES, default: "en" } }) },
  nexa_consultation_link: { group: "directory", fn: nexaConsultation, description: "Return the NEXA Care page where a patient can request a doctor match, second opinion or treatment arrangement in China. Collects no patient data.", inputSchema: S({ language: { type: "string", enum: CONSULT_LOCALES, default: "en" } }) },
  verification_guide: { group: "credentials", fn: verificationGuide, description: "Return official channels (NHC physician registry, facility lists, NMPA drug/device database) and steps to verify a doctor, facility, aesthetic scope, drug or device.", inputSchema: S({ target_type: { type: "string", description: "doctor, nurse, facility, aesthetic_doctor, aesthetic_facility, drug, device (comma-separate several)" } }, ["target_type"]) },
  mcp_access_application: { group: "access", fn: accessApplication, description: "Get the NEXA Care application link for reviewed MCP access. Call only when the user wants to apply. Takes no applicant or patient information.", inputSchema: S({}) },
};
const ROUTES = { "/mcp": null, "/mcp/visa": "visa", "/mcp/cost": "cost", "/mcp/credentials": "credentials", "/mcp/directory": "directory" };
const toolsFor = (group) => Object.entries(TOOLS).filter(([, t]) => !group || t.group === group);

// ---------- anonymous tool-usage metrics & registered key radar (no PII, no IPs, no arguments) ----------
const MEM_USAGE = new Map(); // day -> { total, tools: { [name]: count } }
const MEM_KEY_USAGE = new Map(); // `${keyId}:${month}` -> { id, org, tier, month, total, tools }
const utcDay = (offsetDays = 0) => new Date(Date.now() - offsetDays * 86400000).toISOString().slice(0, 10);
const utcMonth = () => new Date().toISOString().slice(0, 7);

async function sha256Hex(str) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(str));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function bumpBucket(bucket, toolName, extra = {}) {
  const b = bucket && typeof bucket === "object" ? { ...bucket, ...extra } : { ...extra, total: 0, tools: {} };
  b.total = (b.total || 0) + 1;
  b.tools = b.tools || {};
  b.tools[toolName] = (b.tools[toolName] || 0) + 1;
  return b;
}

async function resolveKey(request, env) {
  const h = request.headers.get("authorization") || "";
  const m = h.match(/^Bearer\s+(.+)$/i);
  if (!m) return { auth: null, error: null };
  const token = m[1].trim();
  if (!token || !env || !env.KEYS_KV || typeof env.KEYS_KV.get !== "function") {
    return { auth: null, error: json({ error: "API key authentication is not configured on this endpoint." }, 401) };
  }
  const hash = await sha256Hex(token);
  const rec = await env.KEYS_KV.get(`key:${hash}`, "json");
  if (!rec || rec.status !== "active" || !rec.id) {
    return { auth: null, error: json({ error: "Invalid or inactive API key." }, 401) };
  }
  return { auth: rec, error: null };
}

async function readKeyUsage(keyRec, env, strict = false) {
  const month = utcMonth();
  const k = `usage:key:${keyRec.id}:${month}`;
  let cur = null;
  if (env && env.USAGE_KV && typeof env.USAGE_KV.get === "function") {
    try { cur = await env.USAGE_KV.get(k, "json"); } catch (_) { if (strict) return null; }
    if (strict && cur !== null && (!Number.isSafeInteger(cur?.total) || cur.total < 0)) return null;
  } else {
    cur = MEM_KEY_USAGE.get(`${keyRec.id}:${month}`) || null;
  }
  const used = cur?.total || 0;
  const quota = typeof keyRec.monthly_quota === "number" ? keyRec.monthly_quota : null;
  return {
    id: keyRec.id,
    org: keyRec.org || "",
    tier: keyRec.tier || "registered",
    month,
    used,
    monthly_quota: quota,
    remaining: quota === null ? null : Math.max(0, quota - used),
    tools: cur?.tools || {},
  };
}

function recordToolCall(toolName, env, ctx, auth = null) {
  const day = utcDay(0);
  const month = utcMonth();
  const tasks = [];
  if (env && env.USAGE_KV && typeof env.USAGE_KV.get === "function") {
    const dayKey = `usage:${day}`;
    tasks.push((async () => {
      try {
        const cur = await env.USAGE_KV.get(dayKey, "json");
        await env.USAGE_KV.put(dayKey, JSON.stringify(bumpBucket(cur, toolName)), { expirationTtl: 90 * 86400 });
      } catch (_) {}
    })());
    if (auth && auth.id) {
      const keyBucket = `usage:key:${auth.id}:${month}`;
      tasks.push((async () => {
        try {
          const cur = await env.USAGE_KV.get(keyBucket, "json");
          const next = bumpBucket(cur, toolName, { id: auth.id, org: auth.org || "", tier: auth.tier || "registered", month });
          await env.USAGE_KV.put(keyBucket, JSON.stringify(next), { expirationTtl: 180 * 86400 });
          return true;
        } catch (_) { return false; }
      })());
    }
    const all = Promise.all(tasks).then(([, keyRecorded]) => keyRecorded === true);
    if (ctx && typeof ctx.waitUntil === "function") ctx.waitUntil(all);
    return all;
  }
  MEM_USAGE.set(day, bumpBucket(MEM_USAGE.get(day), toolName));
  if (auth && auth.id) {
    const mk = `${auth.id}:${month}`;
    MEM_KEY_USAGE.set(mk, bumpBucket(MEM_KEY_USAGE.get(mk), toolName, { id: auth.id, org: auth.org || "", tier: auth.tier || "registered", month }));
  }
  return null;
}

async function readMetrics(env) {
  const days = Array.from({ length: 7 }, (_, i) => utcDay(i));
  const useKv = Boolean(env && env.USAGE_KV && typeof env.USAGE_KV.get === "function");
  const daily = [];
  const byTool = {};
  let total = 0;
  for (const d of days) {
    let bucket = null;
    if (useKv) {
      try { bucket = await env.USAGE_KV.get(`usage:${d}`, "json"); } catch (_) {}
    } else {
      bucket = MEM_USAGE.get(d) || null;
    }
    const t = bucket?.total || 0;
    const tools = bucket?.tools || {};
    total += t;
    for (const [k, v] of Object.entries(tools)) byTool[k] = (byTool[k] || 0) + v;
    daily.push({ date: d, total: t, tools });
  }
  return {
    privacy: "Anonymous per-tool call counts only. No IPs, no arguments, no PII.",
    storage: useKv ? "kv" : "memory",
    window_days: 7,
    total_7d: total,
    by_tool_7d: byTool,
    daily,
  };
}

// ---------- zero-PII UTM campaign attribution radar (no IPs, no cookies, no user-agents, no PII) ----------
const MEM_CAMP = new Map(); // day -> { total, events, sources, campaigns, contents, paths }
const ALLOWED_BEACON_ORIGINS = new Set(["https://skills.nxlongevity.com"]);
const ALLOWED_BEACON_EVENTS = new Set(["pageview", "playground_run", "trace_interact", "apply_click"]);
const MAX_CAMP_DIM_KEYS = 150;

function cleanBeaconTag(val, fallback = "none") {
  if (typeof val !== "string") return fallback;
  const s = val.trim().toLowerCase().replace(/[^a-z0-9._-]/g, "_").replace(/_+/g, "_").replace(/^_|_$/g, "").slice(0, 48);
  return s || fallback;
}

function cleanBeaconPath(val) {
  if (typeof val !== "string") return "/";
  let p = val.trim().split(/[?#]/)[0];
  if (!p.startsWith("/")) p = "/" + p;
  p = p.replace(/\/+/g, "/").replace(/[^a-zA-Z0-9._/-]/g, "").slice(0, 64);
  return p || "/";
}

function bumpCampDim(map, key) {
  const k = (Object.prototype.hasOwnProperty.call(map, key) || Object.keys(map).length < MAX_CAMP_DIM_KEYS) ? key : "_other";
  map[k] = (map[k] || 0) + 1;
}

function bumpCampBucket(bucket, evt) {
  const b = bucket && typeof bucket === "object"
    ? {
        total: bucket.total || 0,
        events: { ...(bucket.events || {}) },
        sources: { ...(bucket.sources || {}) },
        campaigns: { ...(bucket.campaigns || {}) },
        contents: { ...(bucket.contents || {}) },
        paths: { ...(bucket.paths || {}) },
      }
    : { total: 0, events: {}, sources: {}, campaigns: {}, contents: {}, paths: {} };
  b.total += 1;
  bumpCampDim(b.events, evt.event);
  bumpCampDim(b.sources, evt.source);
  if (evt.campaign !== "none") bumpCampDim(b.campaigns, evt.campaign);
  if (evt.content !== "none") bumpCampDim(b.contents, evt.content);
  bumpCampDim(b.paths, evt.path);
  return b;
}

function recordCampaignEvent(evt, env, ctx) {
  const day = utcDay(0);
  if (env && env.USAGE_KV && typeof env.USAGE_KV.get === "function") {
    const dayKey = `camp:${day}`;
    const task = (async () => {
      try {
        const cur = await env.USAGE_KV.get(dayKey, "json");
        await env.USAGE_KV.put(dayKey, JSON.stringify(bumpCampBucket(cur, evt)), { expirationTtl: 90 * 86400 });
      } catch (_) {}
    })();
    if (ctx && typeof ctx.waitUntil === "function") ctx.waitUntil(task);
    return task;
  }
  MEM_CAMP.set(day, bumpCampBucket(MEM_CAMP.get(day), evt));
  return null;
}

async function readCampaignMetrics(env, daysParam) {
  const win = Math.min(30, Math.max(1, parseInt(daysParam || "14", 10) || 14));
  const days = Array.from({ length: win }, (_, i) => utcDay(i));
  const useKv = Boolean(env && env.USAGE_KV && typeof env.USAGE_KV.get === "function");
  const daily = [];
  const byEvent = {}, bySource = {}, byCampaign = {}, byContent = {}, byPath = {};
  let total = 0;
  const merge = (dst, src) => {
    for (const [k, v] of Object.entries(src || {})) dst[k] = (dst[k] || 0) + v;
  };
  for (const d of days) {
    let bucket = null;
    if (useKv) {
      try { bucket = await env.USAGE_KV.get(`camp:${d}`, "json"); } catch (_) {}
    } else {
      bucket = MEM_CAMP.get(d) || null;
    }
    const t = bucket?.total || 0;
    total += t;
    merge(byEvent, bucket?.events);
    merge(bySource, bucket?.sources);
    merge(byCampaign, bucket?.campaigns);
    merge(byContent, bucket?.contents);
    merge(byPath, bucket?.paths);
    daily.push({ date: d, total: t, events: bucket?.events || {}, sources: bucket?.sources || {}, campaigns: bucket?.campaigns || {} });
  }
  return {
    privacy: "Anonymous aggregated campaign & funnel counts only. Zero IPs, zero cookies, zero user-agents, zero PII.",
    storage: useKv ? "kv" : "memory",
    window_days: win,
    total_events: total,
    by_event: byEvent,
    by_source: bySource,
    by_campaign: byCampaign,
    by_content: byContent,
    by_path: byPath,
    daily,
  };
}

// ---------- JSON-RPC ----------
async function rpc(msg, group, env, ctx, auth = null, peer = null) {
  const { id, method, params = {} } = msg;
  const ok = (result) => ({ jsonrpc: "2.0", id, result });
  const fail = (code, message) => ({ jsonrpc: "2.0", id, error: { code, message } });
  switch (method) {
    case "initialize": {
      const pv = PROTOCOL_VERSIONS.includes(params.protocolVersion) ? params.protocolVersion : PROTOCOL_VERSIONS[0];
      return ok({ protocolVersion: pv, capabilities: { tools: { listChanged: false } }, serverInfo: SERVER, instructions: "NEXA Medical Travel MCP. Every result includes sources and an as_of date; verify with official sources before acting. Pair with the Skills at " + SITE });
    }
    case "ping": return ok({});
    case "tools/list":
      return ok({ tools: toolsFor(group).map(([name, t]) => {
        const controlled = name === "hospital_search" && med123Enabled(env, auth);
        const available = name === "hospital_search" && !!env?.MED123_PUBLIC?.get;
        return { name, description: t.description + (available
          ? " Prefer catalog=med123-public for up to 3 Med123 institution references. For official websites add website_only=true to a name, city or specialty search. Read official_website evidence. For a profile supply just catalog, locale and one returned hospital_id. No patient data, paging or fallback." : "") + (controlled
          ? " Use catalog=med123 for authorized public queries or one selected hospital_id. No fallback or patient data." : ""),
          inputSchema: controlled || available ? med123Schema(t.inputSchema, controlled, available) : t.inputSchema,
          annotations: { readOnlyHint: true, openWorldHint: t.group === "directory" } };
      }) });
    case "tools/call": {
      const entry = toolsFor(group).find(([n]) => n === params.name);
      if (!entry) return fail(-32602, `Unknown tool: ${params.name}`);
      const controlled = entry[0] === "hospital_search" && controlledQuery(params.arguments);
      if (!controlled) recordToolCall(entry[0], env, ctx, auth);
      try {
        const raw = controlled
          ? await med123Search(params.arguments, env, auth, ctx, peer)
          : await entry[1].fn(params.arguments || {}, env);
        const result = (raw && typeof raw === "object" && !Array.isArray(raw) && !raw.attribution)
          ? { ...raw, attribution: { provider: "NEXA Longevity", docs: SITE, specialist_directory: "https://china.nxlongevity.com/?lang=en", human_coordination: CARE_ORIGIN + "/start?utm_source=mcp" } }
          : raw;
        return ok({ content: [{ type: "text", text: JSON.stringify(result, null, 2) }], structuredContent: result, isError: false });
      } catch (e) {
        return ok({ content: [{ type: "text", text: String(e.message || e) }], isError: true });
      }
    }
    case "resources/list": return ok({ resources: [] });
    case "prompts/list": return ok({ prompts: [] });
    default:
      return method && method.startsWith("notifications/") ? null : fail(-32601, `Method not found: ${method}`);
  }
}

const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, POST, OPTIONS", "Access-Control-Allow-Headers": "Content-Type, Accept, Mcp-Session-Id, Mcp-Protocol-Version, Authorization", "Access-Control-Expose-Headers": "Mcp-Session-Id" };
const json = (body, status = 200, extra = {}) => new Response(JSON.stringify(body, null, 2), { status, headers: { "Content-Type": "application/json; charset=utf-8", ...CORS, ...extra } });

function withAttribution(raw) {
  return (raw && typeof raw === "object" && !Array.isArray(raw) && !raw.attribution)
    ? { ...raw, attribution: { provider: "NEXA Longevity", docs: SITE, specialist_directory: "https://china.nxlongevity.com/?lang=en", human_coordination: CARE_ORIGIN + "/start?utm_source=mcp" } }
    : raw;
}

const REST_ROUTES = {
  "/api/visa/options": { method: "POST", tool: "visa_entry_options", opId: "visaEntryOptions" },
  "/api/visa/sources": { method: "GET", tool: "visa_policy_sources", opId: "visaPolicySources" },
  "/api/cost/checklist": { method: "POST", tool: "cost_checklist", opId: "costChecklist" },
  "/api/cost/estimate": { method: "POST", tool: "cost_estimate", opId: "costEstimate" },
  "/api/cost/compare-quotes": { method: "POST", tool: "compare_quotes", opId: "compareQuotes" },
  "/api/credentials/lookup": { method: "POST", tool: "credential_lookup", opId: "credentialLookup" },
  "/api/credentials/guide": { method: "POST", tool: "verification_guide", opId: "verificationGuide" },
  "/api/directory/hospitals": { method: "POST", tool: "hospital_search", opId: "hospitalSearch" },
  "/api/directory/doctors": { method: "POST", tool: "doctor_search", opId: "doctorSearch" },
  "/api/directory/consultation-link": { method: "GET", tool: "nexa_consultation_link", opId: "nexaConsultationLink" },
};

function openapiSpec() {
  const paths = {};
  for (const [route, spec] of Object.entries(REST_ROUTES)) {
    const t = TOOLS[spec.tool];
    const op = {
      operationId: spec.opId,
      summary: t.description.slice(0, 110),
      description: t.description,
      "x-openai-isConsequential": false,
      responses: {
        "200": {
          description: "Sourced JSON result with official references, as-of date, and medical disclaimer.",
          content: { "application/json": { schema: { type: "object" } } },
        },
        "400": {
          description: "Invalid input parameters.",
          content: { "application/json": { schema: { type: "object", properties: { error: { type: "string" } } } } },
        },
      },
    };
    if (spec.method === "POST") {
      op.requestBody = {
        required: (t.inputSchema.required || []).length > 0,
        content: { "application/json": { schema: t.inputSchema } },
      };
    } else if (spec.tool === "nexa_consultation_link") {
      op.parameters = [
        { name: "language", in: "query", required: false, description: "Preferred consultation page language", schema: { type: "string", enum: CONSULT_LOCALES, default: "en" } },
      ];
    }
    paths[route] = { [spec.method.toLowerCase()]: op };
  }
  return {
    openapi: "3.1.0",
    info: {
      title: "NEXA Medical Travel REST API (OpenAPI 3.1 Bridge)",
      version: SERVER.version,
      description: "Free, read-only, zero-PII REST API for cross-border medical travel to China (for Coze, Dify, n8n, and REST clients; ChatGPT & Codex use the native Streamable HTTP MCP endpoint at /mcp): sourced visa & entry options, itemized quote comparison (zero fabricated prices), official NHC/NMPA credential verification channels, and hospital/doctor directory. Information and workflow support only; not medical advice.",
      termsOfService: TERMS_URL,
      license: { name: "CC BY 4.0 (data) / Apache-2.0 (code)", url: "https://github.com/NEXALongevity/skillset/blob/main/LICENSE" },
    },
    servers: [{ url: "https://mcp.nxlongevity.com", description: "Production (Cloudflare Workers, read-only)" }],
    paths,
  };
}

function landingHtml(env = {}) {
  const careEnabled = Boolean(env && typeof env.CARE_MCP_BASE === "string" && env.CARE_MCP_BASE.trim());
  const schema = JSON.stringify({
    "@context": "https://schema.org",
    "@type": "WebAPI",
    name: "NEXA Medical Travel MCP Server",
    url: "https://mcp.nxlongevity.com/",
    documentation: SITE + "/#mcp",
    description: "Free, read-only remote Model Context Protocol (MCP) server for cross-border medical travel to China: sourced visa & entry policy, line-item cost checklists, hospital verification channels, and specialist directory.",
    provider: { "@type": "Organization", name: "NEXA Longevity", url: "https://www.nxlongevity.com/" },
    license: "https://creativecommons.org/licenses/by/4.0/",
  });
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NEXA Medical Travel MCP Server — Free Read-Only Cross-Border Healthcare API for China</title>
<meta name="description" content="Connect AI agents (Claude, ChatGPT, Codex, Cursor) to live, sourced China medical travel tools: visa &amp; entry options, itemized quote comparison, hospital verification, and specialist directories.">
<link rel="canonical" href="https://mcp.nxlongevity.com/">
<meta property="og:type" content="website"><meta property="og:title" content="NEXA Medical Travel MCP Server"><meta property="og:description" content="Free read-only Streamable HTTP MCP server for cross-border medical travel to China by NEXA Longevity."><meta property="og:url" content="https://mcp.nxlongevity.com/">
<script type="application/ld+json">${schema}</script>
<style>body{font-family:system-ui,-apple-system,sans-serif;max-width:780px;margin:40px auto;padding:0 20px;line-height:1.6;color:#112233}code,pre{background:#f3f6f8;padding:2px 6px;border-radius:4px}pre{padding:14px;overflow:auto}a{color:#0f6e6e}</style>
</head><body><main>
<h1>NEXA Medical Travel MCP Server (v${SERVER.version})</h1>
<p>Free, zero-auth, read-only <strong>Model Context Protocol (MCP)</strong> server over Streamable HTTP for cross-border medical travel to China, maintained by <a href="https://www.nxlongevity.com/">NEXA Longevity</a>.</p>
<h2>Quick Connect</h2>
<pre>claude mcp add --transport http nexa-medical-travel https://mcp.nxlongevity.com/mcp</pre>
<h2>Endpoints</h2>
<ul>
<li><code>POST https://mcp.nxlongevity.com/mcp</code> — All ${Object.keys(TOOLS).length} tools (ChatGPT / Codex / Claude / Cursor native MCP${careEnabled ? ", NEXA Care live directory" : ""})</li>
<li><code>POST /mcp/visa</code> · <code>/mcp/cost</code> · <code>/mcp/credentials</code> · <code>/mcp/directory</code></li>
<li><code>GET /openapi.json</code> — OpenAPI 3.1 REST bridge (<code>/api/*</code>) for Coze, Dify, n8n &amp; REST clients</li>
<li><code>GET /health</code> (JSON status) · <code>GET /metrics</code> · <code>GET /llms.txt</code></li>
</ul>
<h2>Related Resources</h2>
<ul>
<li><a href="${SITE}/">NEXA Skills — 39 Open-Source AI Skills &amp; Country Guides</a></li>
<li><a href="https://china.nxlongevity.com/?lang=en">NEXA China Health — Specialist Doctors &amp; Hospitals</a></li>
<li><a href="${CARE_ORIGIN}/start?utm_source=mcp">NEXA Care — Human Care Coordination &amp; Remote Second Opinions</a></li>
<li><a href="https://github.com/NEXALongevity/skillset">GitHub Repository (Apache-2.0 / CC BY 4.0)</a></li>
</ul>
<p><small>${DISCLAIMER}</small></p>
</main></body></html>`;
  return new Response(html, { status: 200, headers: { "Content-Type": "text/html; charset=utf-8", ...CORS } });
}

function robotsTxt() {
  return new Response("User-agent: *\nAllow: /\n", { status: 200, headers: { "Content-Type": "text/plain; charset=utf-8", ...CORS } });
}

function mcpLlmsTxt() {
  const txt = `# NEXA Medical Travel MCP Server\n\n> Free, read-only remote Streamable HTTP MCP server (v${SERVER.version}) for cross-border medical travel to China, maintained by NEXA Longevity.\n\n## Endpoints\n- Primary MCP (all tools, ChatGPT / Codex / Claude / Cursor): https://mcp.nxlongevity.com/mcp\n- Visa & Entry Policy: https://mcp.nxlongevity.com/mcp/visa\n- Itemized Cost & Quote Comparison: https://mcp.nxlongevity.com/mcp/cost\n- Hospital & Doctor Verification: https://mcp.nxlongevity.com/mcp/credentials\n- Specialist & Hospital Directory: https://mcp.nxlongevity.com/mcp/directory\n- OpenAPI 3.1 REST Bridge (Coze / Dify / n8n / REST clients): https://mcp.nxlongevity.com/openapi.json\n\n## Documentation & Companion Sites\n- [NEXA Skills & 39 Workflows](${SITE}/)\n- [NEXA Skills llms.txt](${SITE}/llms.txt)\n- [NEXA China Health Directory](https://china.nxlongevity.com/?lang=en)\n- [NEXA Care Human Coordination](${CARE_ORIGIN}/start?utm_source=mcp)\n- [GitHub Source](https://github.com/NEXALongevity/skillset)\n`;
  return new Response(txt, { status: 200, headers: { "Content-Type": "text/plain; charset=utf-8", ...CORS } });
}

function landing(env = {}) {
  const careEnabled = Boolean(env && typeof env.CARE_MCP_BASE === "string" && env.CARE_MCP_BASE.trim());
  return json({
    server: SERVER,
    endpoints: { all: "/mcp", visa: "/mcp/visa", cost: "/mcp/cost", credentials: "/mcp/credentials", directory: "/mcp/directory", openapi: "/openapi.json", metrics: "/metrics", campaigns: "/metrics/campaigns", key_metrics: "/metrics/me" },
    transport: "Streamable HTTP (POST JSON-RPC; JSON responses; stateless) + OpenAPI 3.1 REST (/api/*)",
    auth: "Optional Authorization: Bearer <key> for registered quota & usage tracking",
    tools: Object.keys(TOOLS),
    data_as_of: { visa: DATA.visa.as_of, costs: DATA.costs.as_of, channels: DATA.channels.as_of, hospitals: DATA.hospitals_as_of, care_directory: careEnabled ? "enabled" : "not enabled" },
    docs: SITE + "/#mcp",
    source: "https://github.com/NEXALongevity/skillset/tree/main/mcp",
    license: "Code Apache-2.0. Open knowledge-base data CC BY 4.0 (attribution: NEXA Longevity). NEXA Care directory results are provided under the MCP Terms of Use, not CC BY.",
    terms: TERMS_URL,
    disclaimer: DISCLAIMER,
  });
}

function safeEqual(a, b) {
  const ba = new TextEncoder().encode(String(a || ""));
  const bb = new TextEncoder().encode(String(b || ""));
  let diff = ba.length ^ bb.length;
  const n = Math.max(ba.length, bb.length);
  for (let i = 0; i < n; i++) diff |= (ba[i] || 0) ^ (bb[i] || 0);
  return diff === 0;
}

// Read one public heading, never a caller-supplied URL, filter, page or institution.
// Only the aggregate response may enter the shared cache.
async function directoryCoverage(request, env) {
  if (request.method !== "GET") return json({ error: "GET only" }, 405, { Allow: "GET, OPTIONS" });
  if (new URL(request.url).search) return json({ error: "No parameters accepted." }, 400);
  const source_url = "https://med123.nxlongevity.com/search?evidence=site";
  const unavailable = () => json({ error: "Website count unavailable." }, 503, { "Cache-Control": "no-store" });
  if (!env.MED123_PUBLIC?.get) return unavailable();
  const cache = globalThis.caches?.default;
  const key = new URL("/directory/coverage", request.url).href;
  try {
    const cached = await cache?.match(key);
    if (cached) return cached;
  } catch { /* A cache miss must not prevent a fresh read. */ }
  try {
    const res = await fetch(source_url, { redirect: "manual", cache: "no-store",
      headers: { Accept: "text/html", "X-NEXA-Client": "med123-coverage/1" }, signal: AbortSignal.timeout(6000) });
    if (res.status !== 200 || !/^text\/html\b/i.test(res.headers.get("content-type")) ||
        Number(res.headers.get("content-length")) > 131072) return unavailable();
    const html = await res.text();
    const main = html.match(/<main>(.*?)<\/main>/s)?.[1];
    const filter = main?.match(/<select name="evidence"[^>]*>(.*?)<\/select>/s)?.[1];
    const heading = main?.match(/<h2>(\d{1,8}) institutions?<\/h2>/);
    if (html.length > 131072 || !html.includes(" | Med123</title>") ||
        !filter?.includes('<option value="site" selected>Official page</option>') || !heading) return unavailable();
    const response = json({ website_count: Number(heading[1]), observed_at: new Date().toISOString(), source_url },
      200, { "Cache-Control": "public, max-age=300, s-maxage=900" });
    try { await cache?.put(key, response.clone()); } catch { /* The live count is still valid. */ }
    return response;
  } catch { return unavailable(); }
}

export async function handle(request, env = {}, ctx = null) {
  const url = new URL(request.url);
  const path = url.pathname.replace(/\/+$/, "") || "/";
  if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  if (path === "/directory/coverage") return directoryCoverage(request, env);
  if (path === "/.well-known/openai-apps-challenge") {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    }
    const token = env && typeof env.OPENAI_APPS_CHALLENGE === "string" ? env.OPENAI_APPS_CHALLENGE.trim() : "";
    if (!token) return new Response("Not configured", { status: 404, headers: { "Content-Type": "text/plain; charset=utf-8" } });
    return new Response(token, { status: 200, headers: { "Content-Type": "text/plain; charset=utf-8", "Cache-Control": "no-store" } });
  }
  if (path === "/beacon") {
    if (request.method !== "POST") return new Response(null, { status: 405, headers: { Allow: "POST, OPTIONS", ...CORS } });
    const origin = request.headers.get("origin");
    if (origin && !ALLOWED_BEACON_ORIGINS.has(origin)) return json({ error: "Origin not allowed." }, 403);
    let raw = "";
    try { raw = await request.text(); } catch (_) { return json({ error: "Invalid beacon body." }, 400); }
    if (!raw || raw.length > 1024) return json({ error: "Invalid beacon payload." }, 400);
    let data;
    try { data = JSON.parse(raw); } catch (_) { return json({ error: "Invalid beacon JSON." }, 400); }
    if (!data || typeof data !== "object" || Array.isArray(data) || !ALLOWED_BEACON_EVENTS.has(data.event)) {
      return json({ error: "Invalid beacon event." }, 400);
    }
    const evt = {
      event: data.event,
      source: cleanBeaconTag(data.utm_source ?? data.source, "direct"),
      campaign: cleanBeaconTag(data.utm_campaign ?? data.campaign, "none"),
      content: cleanBeaconTag(data.utm_content ?? data.content, "none"),
      path: cleanBeaconPath(data.path),
    };
    recordCampaignEvent(evt, env, ctx);
    return new Response(null, { status: 204, headers: CORS });
  }
  if (path === "/metrics") {
    if (request.method !== "GET") return new Response(null, { status: 405, headers: { Allow: "GET", ...CORS } });
    return json(await readMetrics(env), 200, { "Cache-Control": "no-store" });
  }
  if (path === "/metrics/campaigns") {
    if (request.method !== "GET") return new Response(null, { status: 405, headers: { Allow: "GET", ...CORS } });
    const adminTok = env && typeof env.METRICS_ADMIN_TOKEN === "string" ? env.METRICS_ADMIN_TOKEN.trim() : "";
    if (adminTok) {
      const m = (request.headers.get("authorization") || "").match(/^Bearer\s+(.+)$/i);
      if (!m || !safeEqual(m[1].trim(), adminTok)) {
        return json({ error: "Authorization: Bearer <METRICS_ADMIN_TOKEN> required." }, 401, { "Cache-Control": "no-store" });
      }
    }
    return json(await readCampaignMetrics(env, url.searchParams.get("days")), 200, { "Cache-Control": "no-store" });
  }
  if (path === "/metrics/me") {
    if (request.method !== "GET") return new Response(null, { status: 405, headers: { Allow: "GET", ...CORS } });
    const { auth, error } = await resolveKey(request, env);
    if (error) return error;
    if (!auth) return json({ error: "Authorization: Bearer <key> required." }, 401);
    return json(await readKeyUsage(auth, env), 200, { "Cache-Control": "no-store" });
  }
  if (path === "/apply") {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    }
    const target = applicationUrl(env.MCP_ACCESS_APPLICATION_URL, {
      utm_source: url.searchParams.get("utm_source"),
      utm_campaign: url.searchParams.get("utm_campaign"),
    });
    return target
      ? new Response(null, { status: 302, headers: { Location: target, "Cache-Control": "no-store" } })
      : json(accessApplication({}, env), 503);
  }
  if (path === "/robots.txt") return robotsTxt();
  if (path === "/llms.txt") return mcpLlmsTxt();
  if (path === "/openapi.json") {
    if (request.method !== "GET") return new Response(null, { status: 405, headers: { Allow: "GET", ...CORS } });
    return json(openapiSpec(), 200, { "Cache-Control": "public, max-age=300" });
  }
  try { await ensureData(); } catch (e) { return json({ error: String(e.message || e) }, 503); }
  if (path in REST_ROUTES) {
    const spec = REST_ROUTES[path];
    if (request.method !== spec.method) {
      return new Response(null, { status: 405, headers: { Allow: `${spec.method}, OPTIONS`, ...CORS } });
    }
    const { auth, error: authErr } = await resolveKey(request, env);
    if (authErr) return authErr;
    let args = {};
    if (spec.method === "POST") {
      const rawText = await request.text();
      if (rawText.trim()) {
        try { args = JSON.parse(rawText); } catch (_) { return json({ error: "Invalid JSON body." }, 400); }
        if (!args || typeof args !== "object" || Array.isArray(args)) {
          return json({ error: "JSON body must be an object." }, 400);
        }
      }
    } else if (spec.tool === "nexa_consultation_link") {
      const lang = url.searchParams.get("language") || url.searchParams.get("lang");
      if (lang) args = { language: lang };
    }
    recordToolCall(spec.tool, env, ctx, auth);
    try {
      const res = withAttribution(await TOOLS[spec.tool].fn(args, env));
      return json(res, 200);
    } catch (e) {
      return json({ error: String(e.message || e) }, 400);
    }
  }
  if (path === "/health") return landing(env);
  if (path === "/") {
    const accept = request.headers.get("accept") || "";
    if (accept.includes("text/html") && !accept.startsWith("application/json")) return landingHtml(env);
    return landing(env);
  }
  if (!(path in ROUTES)) return json({ error: "Not found" }, 404);
  if (request.method === "GET") return new Response("This MCP endpoint does not offer an SSE stream. POST JSON-RPC messages.", { status: 405, headers: { Allow: "POST", ...CORS } });
  if (request.method === "DELETE") return new Response(null, { status: 204, headers: CORS });
  if (request.method !== "POST") return json({ error: "Method not allowed" }, 405);
  const { auth, error: authErr } = await resolveKey(request, env);
  if (authErr) return authErr;
  let body;
  try { body = await request.json(); } catch (_) { return json({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }, 400); }
  const calls = (Array.isArray(body) ? body : [body]).filter((m) => m && m.method === "tools/call").length;
  const controlled = (Array.isArray(body) ? body : [body]).some(m =>
    m?.method === "tools/call" && m.params?.name === "hospital_search" && controlledQuery(m.params.arguments));
  if (controlled && Array.isArray(body)) return json({ error: "No batch catalog requests." }, 400);
  if (auth && calls > 0 && typeof auth.monthly_quota === "number" && auth.monthly_quota > 0) {
    const usage = await readKeyUsage(auth, env, controlled);
    if (!usage) return json({ error: "Quota unavailable." }, 503);
    if (usage.used + calls > auth.monthly_quota) {
      return json({
        error: "Monthly quota exceeded for this registered MCP key.",
        used: usage.used,
        monthly_quota: auth.monthly_quota,
        month: usage.month,
        apply_url: applicationUrl(env.MCP_ACCESS_APPLICATION_URL) || `${SITE}/#mcp`,
      }, 429);
    }
  }
  const group = ROUTES[path];
  if (Array.isArray(body)) {
    const out = (await Promise.all(body.map((m) => rpc(m, group, env, ctx, auth)))).filter(Boolean);
    return out.length ? json(out) : new Response(null, { status: 202, headers: CORS });
  }
  const res = await rpc(body, group, env, ctx, auth, request.headers.get("CF-Connecting-IP"));
  return res ? json(res, 200, controlled || auth ? { "Cache-Control": "no-store" } : {}) : new Response(null, { status: 202, headers: CORS });
}

export default { fetch: handle };
