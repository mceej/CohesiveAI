/**
 * Find campaigns likely to hold leads in a target territory, for a given set of
 * verticals — used when a ticket's territory has no vault coverage yet and we
 * need to know whether that's a sampling gap or a genuine absence.
 *
 *   node --experimental-sqlite scripts/find_geo_source.js \
 *     --slugs restaurant_food,retail --hints Stockton,Sacramento,Modesto,CA
 */
import { resolveApiKey } from '../src/config.js';
import { Smartlead } from '../src/smartlead.js';
import { parseCampaignName, classifyText, UNKNOWN } from '../src/classify.js';

const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i > -1 ? process.argv[i + 1] : d; };
const SLUGS = new Set(arg('slugs', '').split(',').filter(Boolean));
const HINTS = arg('hints', '').split(',').map((h) => h.trim().toLowerCase()).filter(Boolean);
const PROBE = Number(arg('probe', 100));
const ZIPS = new Set(arg('zips', '').split(',').map((z) => z.trim()).filter(Boolean));

const { key } = resolveApiKey();
const sl = new Smartlead(key);
const all = await sl.listCampaigns();

const candidates = all.map((c) => {
  const { clientBase, verticalRaw } = parseCampaignName(c.name);
  return {
    id: c.id, name: c.name, clientBase, verticalRaw,
    vertical: classifyText(verticalRaw) || classifyText(c.name) || UNKNOWN.slug,
    status: String(c.status || '').toUpperCase(), created: (c.created_at || '').slice(0, 10),
  };
}).filter((c) => (SLUGS.size ? SLUGS.has(c.vertical) : true))
  .filter((c) => (HINTS.length ? HINTS.some((h) => c.name.toLowerCase().includes(h)) : true))
  .filter((c) => c.status !== 'DRAFTED')
  .sort((a, b) => b.created.localeCompare(a.created));

console.log(`${candidates.length} candidates: slugs=[${[...SLUGS].join(',')}] hints=[${HINTS.join(',')}]\n`);

for (const c of candidates) {
  // Probe the first page only — enough to see what geography the list covers.
  const states = new Map();
  let zipHits = 0;
  let n = 0;
  try {
    for await (const page of sl.iterateLeads(c.id, { max: PROBE })) {
      for (const r of page.rows) {
        n++;
        const m = String(r.lead?.location || '').match(/\b([A-Z]{2})\s+(\d{5})\b/);
        if (!m) continue;
        states.set(m[1], (states.get(m[1]) || 0) + 1);
        if (ZIPS.has(m[2])) zipHits++;
      }
    }
  } catch (err) { console.log(`${c.id}  PROBE FAILED: ${err.message}`); continue; }
  const top = [...states].sort((a, b) => b[1] - a[1]).slice(0, 5).map(([s, v]) => `${s}=${v}`).join(' ');
  console.log(`${c.id}  ${c.created}  ${c.status.padEnd(9)}  ${c.vertical.padEnd(16)}  n=${String(n).padStart(3)}  `
    + `${ZIPS.size ? `zipHits=${String(zipHits).padStart(3)}  ` : ''}${top}   | ${c.clientBase} — ${c.verticalRaw}`);
}
console.log(`\n${sl.calls} API calls.`);
