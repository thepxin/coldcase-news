// Reader votes for the AI compare tool (19 Dec 2026).
//
// GET  /api/vote?pair=<a>__<b>          -> the tally for one pair (anyone can read it)
// POST /api/vote {pair, pick, reason}   -> count one vote
//
// Storage: a Cloudflare D1 database bound to this Pages project as VOTES_DB (set up once in the Cloudflare dashboard;
// see STEPS.md). Without it, both calls answer 503 and the page says "Reader voting opens soon".
//
// Privacy: no account, no cookie, no IP address stored. To allow one vote per person per pair per day, we keep a
// scrambled one-day code made from the IP address, the date and a secret word. It cannot be turned back into the
// address, it changes every day, and it is deleted after two days. The tally itself holds only counts.
//
// Abuse: only pairs of models that are on our own list (/ai/models/index.json) can be voted on; only our own pages may post;
// at most 60 votes per person per day; only the fixed reasons below.

const REASONS = new Set(["", "coding", "accuracy", "writing", "speed", "price", "open", "privacy"]);
const PAIR_RE = /^([a-z0-9-]{1,60})__([a-z0-9-]{1,60})$/;
const MAX_PER_DAY = 60;

const json = (body, status = 200, extra = {}) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...extra },
  });

let modelSlugs = null; // cached per worker instance
async function knownSlugs(env, request) {
  if (modelSlugs) return modelSlugs;
  try {
    const url = new URL("/ai/models/index.json", request.url);
    const r = env.ASSETS ? await env.ASSETS.fetch(url) : await fetch(url);
    const list = await r.json();
    modelSlugs = new Set(Array.isArray(list.slugs) ? list.slugs : []);
  } catch (e) {
    modelSlugs = new Set();
  }
  return modelSlugs;
}

async function ensureTables(db) {
  await db.batch([
    db.prepare("CREATE TABLE IF NOT EXISTS tally (pair TEXT NOT NULL, pick TEXT NOT NULL, reason TEXT NOT NULL, n INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (pair, pick, reason))"),
    db.prepare("CREATE TABLE IF NOT EXISTS seen (pair TEXT NOT NULL, day TEXT NOT NULL, voter TEXT NOT NULL, PRIMARY KEY (pair, day, voter))"),
    db.prepare("CREATE INDEX IF NOT EXISTS seen_voter ON seen (day, voter)"),
  ]);
}

async function tally(db, pair) {
  let rows = [];
  try {
    rows = (await db.prepare("SELECT pick, reason, n FROM tally WHERE pair = ?").bind(pair).all()).results || [];
  } catch (e) {
    rows = []; // the tables do not exist yet: no votes
  }
  const out = { pair, total: 0, picks: {}, reasons: {} };
  for (const r of rows) {
    out.total += r.n;
    out.picks[r.pick] = (out.picks[r.pick] || 0) + r.n;
    (out.reasons[r.pick] = out.reasons[r.pick] || {})[r.reason] = ((out.reasons[r.pick] || {})[r.reason] || 0) + r.n;
  }
  return out;
}

async function voterCode(request, env, day) {
  const ip = request.headers.get("CF-Connecting-IP") || "";
  const data = new TextEncoder().encode(`${ip}|${day}|${env.VOTE_SALT || "coldcasetech-votes"}`);
  const hash = await crypto.subtle.digest("SHA-256", data);
  return [...new Uint8Array(hash)].slice(0, 16).map((b) => b.toString(16).padStart(2, "0")).join("");
}

export async function onRequestGet({ request, env }) {
  if (!env.VOTES_DB) return json({ error: "voting is not set up yet" }, 503);
  const pair = new URL(request.url).searchParams.get("pair") || "";
  const m = PAIR_RE.exec(pair);
  if (!m || !(m[1] < m[2])) return json({ error: "bad pair" }, 400);
  return json(await tally(env.VOTES_DB, pair), 200, { "Cache-Control": "public, max-age=20" });
}

export async function onRequestPost({ request, env }) {
  if (!env.VOTES_DB) return json({ error: "voting is not set up yet" }, 503);
  // only our own pages may vote
  const origin = request.headers.get("Origin") || "";
  if (origin && new URL(origin).host !== new URL(request.url).host) return json({ error: "not allowed" }, 403);
  let body;
  try {
    body = await request.json();
  } catch (e) {
    return json({ error: "bad request" }, 400);
  }
  const pair = String(body.pair || ""), pick = String(body.pick || ""), reason = String(body.reason || "");
  const m = PAIR_RE.exec(pair);
  if (!m || !(m[1] < m[2]) || (pick !== m[1] && pick !== m[2]) || !REASONS.has(reason))
    return json({ error: "bad vote" }, 400);
  const slugs = await knownSlugs(env, request);
  if (!slugs.has(m[1]) || !slugs.has(m[2])) return json({ error: "unknown model" }, 400);

  const db = env.VOTES_DB;
  await ensureTables(db);
  const day = new Date().toISOString().slice(0, 10);
  const voter = await voterCode(request, env, day);

  const already = await db.prepare("SELECT COUNT(*) AS c FROM seen WHERE day = ? AND voter = ?").bind(day, voter).first();
  if (already && already.c >= MAX_PER_DAY) return json({ error: "daily limit reached", ...(await tally(db, pair)) }, 429);

  const ins = await db.prepare("INSERT OR IGNORE INTO seen (pair, day, voter) VALUES (?, ?, ?)").bind(pair, day, voter).run();
  if (!ins.meta || !ins.meta.changes) return json({ already: true, ...(await tally(db, pair)) }, 409);

  await db.prepare("INSERT INTO tally (pair, pick, reason, n) VALUES (?, ?, ?, 1) ON CONFLICT (pair, pick, reason) DO UPDATE SET n = n + 1")
    .bind(pair, pick, reason).run();

  // forget the one-day codes from before yesterday (about one vote in twenty does the clean-up)
  if (Math.random() < 0.05) {
    const old = new Date(Date.now() - 2 * 86400000).toISOString().slice(0, 10);
    await db.prepare("DELETE FROM seen WHERE day < ?").bind(old).run();
  }
  return json({ counted: true, ...(await tally(db, pair)) }, 200);
}
