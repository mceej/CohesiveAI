/**
 * Survey the whole Smartlead account for campaigns matching the verticals that
 * John's scrape-flagged tickets need, and propose the best source campaigns to
 * import. Read-only — prints a plan, imports nothing.
 *
 *   node --experimental-sqlite scripts/survey_verticals.js [--days 120] [--per-vertical 2]
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { resolveApiKey } from '../src/config.js';
import { Smartlead } from '../src/smartlead.js';
import { parseCampaignName, classifyText, verticalLabel, UNKNOWN } from '../src/classify.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REQ = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'data', 'scrape_requirements.json'), 'utf8'));
const NEEDED = REQ.union_slugs;

const arg = (name, def) => {
  const i = process.argv.indexOf(`--${name}`);
  return i > -1 ? process.argv[i + 1] : def;
};
const DAYS = Number(arg('days', 120));
const PER_VERTICAL = Number(arg('per-vertical', 2));

// DRAFTED campaigns are frequently still empty; prefer ones that have run.
const GOOD_STATUS = new Set(['ACTIVE', 'PAUSED', 'COMPLETED', 'STOPPED']);

const { key } = resolveApiKey();
const sl = new Smartlead(key);
const all = await sl.listCampaigns();
const cut = new Date(Date.now() - DAYS * 86400_000).toISOString();

const rows = all.map((c) => {
  const { client, clientBase, verticalRaw } = parseCampaignName(c.name);
  return {
    id: c.id, name: c.name, client, clientBase, verticalRaw,
    vertical: classifyText(verticalRaw) || classifyText(c.name) || UNKNOWN.slug,
    status: String(c.status || '').toUpperCase(),
    created: (c.created_at || '').slice(0, 10),
    createdAt: c.created_at || '',
  };
});

console.log(`Account: ${rows.length} campaigns. Window: created >= ${cut.slice(0, 10)} (${DAYS}d).`);
console.log(`Needed verticals (${NEEDED.length}): ${NEEDED.join(', ')}\n`);

const byVertical = new Map(NEEDED.map((s) => [s, []]));
for (const r of rows) {
  if (!byVertical.has(r.vertical)) continue;
  byVertical.get(r.vertical).push(r);
}

/** Newest-first, one campaign per client so an import spans customers. */
function pick(candidates, want) {
  const seenClients = new Set();
  const out = [];
  for (const r of [...candidates].sort((a, b) => b.createdAt.localeCompare(a.createdAt))) {
    if (seenClients.has(r.clientBase)) continue;
    seenClients.add(r.clientBase);
    out.push(r);
    if (out.length >= want) break;
  }
  return out;
}

const plan = [];
const widened = [];
console.log('vertical             total  in-window  runnable  picked  note');
console.log('-------------------  -----  ---------  --------  ------  ----');
for (const slug of NEEDED) {
  const list = byVertical.get(slug);
  const inWindow = list.filter((r) => r.createdAt >= cut);
  const runnable = inWindow.filter((r) => GOOD_STATUS.has(r.status));
  let picked = pick(runnable, PER_VERTICAL);
  let note = '';
  // A needed vertical with nothing in the window would silently go uncovered.
  // Fall back to all-time for that vertical only, rather than widening globally.
  if (!picked.length) {
    picked = pick(list.filter((r) => GOOD_STATUS.has(r.status)), PER_VERTICAL);
    if (picked.length) { note = `widened to all-time (${picked[0].created})`; widened.push(slug); }
    else note = 'NO SOURCE ON ACCOUNT';
  }
  plan.push(...picked);
  console.log(
    `${slug.padEnd(19)}  ${String(list.length).padStart(5)}  ${String(inWindow.length).padStart(9)}  `
    + `${String(runnable.length).padStart(8)}  ${String(picked.length).padStart(6)}  ${note}`,
  );
}
if (widened.length) console.log(`\nWidened past the ${DAYS}d window for: ${widened.join(', ')}`);

// De-dupe: one campaign can only be imported once.
const uniq = [...new Map(plan.map((r) => [r.id, r])).values()];
console.log(`\nProposed import: ${uniq.length} campaigns\n`);
console.log('id       created     status     vertical            client — name tail');
console.log('-------  ----------  ---------  ------------------  -------------------');
for (const r of uniq.sort((a, b) => a.vertical.localeCompare(b.vertical) || b.createdAt.localeCompare(a.createdAt))) {
  console.log(`${r.id}  ${r.created}  ${r.status.padEnd(9)}  ${r.vertical.padEnd(18)}  ${r.clientBase} — ${r.verticalRaw}`);
}

const outPath = path.join(HERE, '..', 'data', 'import_plan.json');
fs.writeFileSync(outPath, JSON.stringify({
  generated: REQ.generated, days: DAYS, perVertical: PER_VERTICAL,
  campaign_ids: uniq.map((r) => r.id),
  campaigns: uniq.map((r) => ({ id: r.id, name: r.name, vertical: r.vertical, status: r.status, created: r.created })),
}, null, 2));
console.log(`\nPlan written to ${outPath}`);
console.log(`${sl.calls} API calls.`);
