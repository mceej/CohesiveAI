/**
 * Build (and optionally execute) a plan for pushing vault leads into the live
 * Smartlead campaigns that belong to each scrape-flagged ticket's client.
 *
 * Territory is NEVER taken from the ticket's state alone — a state-wide match is
 * how out-of-territory leads end up in a local operator's campaign. Resolution
 * order per target campaign:
 *   1. ZIPs explicitly listed in the ticket
 *   2. cities observed in the target campaign's own existing leads
 *   3. cities observed in sibling campaigns of the same client
 * If none of those resolve, the target is SKIPPED rather than filled state-wide.
 *
 *   node --experimental-sqlite scripts/push_plan.js                # dry run
 *   node --experimental-sqlite scripts/push_plan.js --execute      # real push
 *   node --experimental-sqlite scripts/push_plan.js --cap 300
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { DatabaseSync } from 'node:sqlite';
import { resolveApiKey, DB_PATH } from '../src/config.js';
import { Smartlead } from '../src/smartlead.js';
import { parseCampaignName, classifyText, parseLocation, UNKNOWN } from '../src/classify.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REQ = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'data', 'scrape_requirements.json'), 'utf8'));
const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i > -1 ? process.argv[i + 1] : d; };
const EXECUTE = process.argv.includes('--execute');
const CAP = Number(arg('cap', 500));
const TERRITORY_PROBE = Number(arg('probe', 300));

/** Ticket -> the client's name as it appears in Smartlead campaign names. */
const CLIENT_HINT = {
  'COH2-172119': 'bliss cleaning',
  'COH2-172821': 'w&s quality cleaning',
  'COH2-167747': 'task force',
  'COH2-173349': 'rolling suds of san diego',
  'COH2-173347': 'stratus clean',
  'COH2-173083': 'master seal craft',
  'COH2-171248': 'allred',
  'COH2-171824': 'rolling suds of greensboro',
  'COH2-173075': 'anago',
  'COH2-171873': 'we tidy toledo',
};

/** Verticals whose campaigns are catch-alls by convention (see memory note on
 *  Cohesive campaign naming: "Direct Commercial" means ANY commercial business). */
const CATCH_ALL = new Set(['commercial_general']);

const db = new DatabaseSync(DB_PATH);
const { key } = resolveApiKey();
const sl = new Smartlead(key);
const all = await sl.listCampaigns();

const meta = all.map((c) => {
  const { client, clientBase, verticalRaw } = parseCampaignName(c.name);
  return {
    id: c.id, name: c.name, client, clientBase, verticalRaw,
    vertical: classifyText(verticalRaw) || classifyText(c.name) || UNKNOWN.slug,
    status: String(c.status || '').toUpperCase(), created: (c.created_at || '').slice(0, 10),
  };
});

/** Cities present in a campaign's existing leads — its real operating footprint. */
const territoryCache = new Map();
async function citiesOf(campaignId) {
  if (territoryCache.has(campaignId)) return territoryCache.get(campaignId);
  const cities = new Map();
  try {
    for await (const page of sl.iterateLeads(campaignId, { max: TERRITORY_PROBE })) {
      for (const r of page.rows) {
        const g = parseLocation(r.lead?.location);
        if (g.city && g.state) {
          const k = `${g.city.toLowerCase()}|${g.state}`;
          cities.set(k, (cities.get(k) || 0) + 1);
        }
      }
    }
  } catch { /* treat as no signal */ }
  territoryCache.set(campaignId, cities);
  return cities;
}

const ph = (n) => Array.from({ length: n }, () => '?').join(',');

function vaultCount(slugs, { zips = [], cityKeys = [] }, excludeCampaignIds = []) {
  if (!slugs.length) return { n: 0, sample: [] };
  const w = [`l.vertical IN (${ph(slugs.length)})`, 'l.is_unsubscribed = 0',
    "l.first_name IS NOT NULL AND trim(l.first_name) <> ''"];
  const p = [...slugs];
  if (zips.length) { w.push(`l.zip IN (${ph(zips.length)})`); p.push(...zips); }
  else if (cityKeys.length) {
    w.push(`(lower(l.city) || '|' || l.state) IN (${ph(cityKeys.length)})`);
    p.push(...cityKeys);
  } else return { n: 0, sample: [] };
  if (excludeCampaignIds.length) {
    w.push(`NOT EXISTS (SELECT 1 FROM campaign_leads cl WHERE cl.lead_id = l.id
             AND cl.campaign_id IN (${ph(excludeCampaignIds.length)}))`);
    p.push(...excludeCampaignIds);
  }
  const n = db.prepare(`SELECT COUNT(*) n FROM leads l WHERE ${w.join(' AND ')}`).all(...p)[0].n;
  const sample = db.prepare(`SELECT l.vertical, COUNT(*) c FROM leads l WHERE ${w.join(' AND ')}
    GROUP BY l.vertical ORDER BY c DESC`).all(...p);
  return { n, sample };
}

const plan = [];
console.log(`# Push plan  (${EXECUTE ? 'EXECUTE' : 'DRY RUN'}, cap ${CAP}/campaign)\n`);

for (const t of REQ.tickets) {
  const hint = CLIENT_HINT[t.id];
  const owned = meta.filter((c) => c.clientBase.toLowerCase().includes(hint)
    || c.name.toLowerCase().includes(hint));
  const excludeSlugs = new Set(t.exclude_slugs || []);
  const wanted = t.slugs.filter((s) => !excludeSlugs.has(s));

  console.log(`## ${t.id} — ${t.client}`);
  if (!owned.length) {
    console.log(`   no Smartlead campaign found matching "${hint}" — SKIP (nothing to push into)\n`);
    plan.push({ ticket: t.id, targets: [], note: `no campaign matches "${hint}"` });
    continue;
  }

  // Only push into campaigns whose own vertical the ticket actually asked for.
  const targets = owned.filter((c) => wanted.includes(c.vertical));
  console.log(`   client campaigns: ${owned.length} (${targets.length} match wanted verticals `
    + `[${wanted.join(', ')}]${excludeSlugs.size ? `, excluding ${[...excludeSlugs].join('/')}` : ''})`);

  if (!targets.length) {
    for (const c of owned.slice(0, 6)) console.log(`      - ${c.id} ${c.status.padEnd(9)} ${c.vertical.padEnd(18)} ${c.verticalRaw}`);
    console.log(`   -> no vertical-aligned target campaign — SKIP\n`);
    plan.push({ ticket: t.id, targets: [], note: 'no vertical-aligned campaign' });
    continue;
  }

  const ticketZips = t.geo?.zips ?? [];
  const entries = [];
  for (const c of targets) {
    let zips = ticketZips;
    let cityKeys = [];
    let source = zips.length ? 'ticket ZIPs' : null;

    if (!zips.length) {
      const own = await citiesOf(c.id);
      if (own.size) { cityKeys = [...own.keys()]; source = `own leads (${own.size} cities)`; }
      else {
        // DRAFTED / empty target: borrow the footprint from the client's siblings.
        const sibCities = new Map();
        for (const sib of owned.filter((s) => s.id !== c.id).slice(0, 3)) {
          for (const [k, v] of await citiesOf(sib.id)) sibCities.set(k, (sibCities.get(k) || 0) + v);
        }
        if (sibCities.size) { cityKeys = [...sibCities.keys()]; source = `sibling campaigns (${sibCities.size} cities)`; }
      }
    }

    if (!zips.length && !cityKeys.length) {
      console.log(`      ${c.id} ${c.vertical.padEnd(18)} -> NO TERRITORY SIGNAL, skipping (won't fill state-wide)`);
      continue;
    }

    // A "Commercial Businesses" / "Direct Commercial" campaign is an intentional
    // catch-all — its scrape query is broad on purpose, so it takes any vertical
    // the ticket asked for. A named-vertical campaign takes only its own.
    const acceptSlugs = CATCH_ALL.has(c.vertical) ? wanted : [c.vertical];
    const { n, sample } = vaultCount(acceptSlugs, { zips, cityKeys }, [c.id]);
    const push = Math.min(n, CAP);
    entries.push({ campaign_id: c.id, name: c.name, vertical: c.vertical, status: c.status,
      accepts: acceptSlugs, territory_source: source, zips, cityKeys, available: n, to_push: push });
    console.log(`      ${c.id} ${c.status.padEnd(9)} ${c.vertical.padEnd(18)} territory=${source}`
      + `${CATCH_ALL.has(c.vertical) ? `  [catch-all, accepts ${acceptSlugs.length} verticals]` : ''}`);
    console.log(`         available in vault: ${n}${n ? `  (${sample.map((s) => `${s.vertical}=${s.c}`).join(', ')})` : ''}  -> would push ${push}`);
  }
  plan.push({ ticket: t.id, client: t.client, targets: entries });
  console.log('');
}

const planPath = path.join(HERE, '..', 'data', 'push_plan.json');
fs.writeFileSync(planPath, JSON.stringify({ cap: CAP, execute: EXECUTE, plan }, null, 2));

const totalPush = plan.reduce((s, p) => s + (p.targets || []).reduce((a, t) => a + t.to_push, 0), 0);
console.log(`Plan: ${totalPush} leads across `
  + `${plan.reduce((s, p) => s + (p.targets || []).filter((t) => t.to_push > 0).length, 0)} campaigns.`);
console.log(`Written to ${planPath}`);
console.log(`${sl.calls} API calls.`);
if (!EXECUTE) console.log(`\nRe-run with --execute to push.`);
