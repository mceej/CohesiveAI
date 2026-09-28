/**
 * Execute data/push_plan.json through the MCP export_leads tool.
 *
 * Territory is passed as an explicit ZIP set (city territories are resolved to the
 * ZIPs those cities actually hold in the vault) so a city name can never match the
 * same-named city in another state.
 *
 * Every push goes through export_leads, which keeps its own guards on:
 *   - leads already in the target campaign are excluded
 *   - exclude_target_client drops anyone already touched by that client
 *   - verify_target_live re-checks the target before diffing
 *
 *   node --experimental-sqlite scripts/push_execute.js            # dry run
 *   node --experimental-sqlite scripts/push_execute.js --execute
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { DatabaseSync } from 'node:sqlite';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { DB_PATH } from '../src/config.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const PLAN = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'data', 'push_plan.json'), 'utf8'));
const EXECUTE = process.argv.includes('--execute');

const db = new DatabaseSync(DB_PATH);
const ph = (n) => Array.from({ length: n }, () => '?').join(',');

/** city|ST keys -> the ZIPs the vault actually holds for those cities. */
function zipsForCities(cityKeys) {
  if (!cityKeys.length) return [];
  return db.prepare(`
    SELECT DISTINCT zip FROM leads
    WHERE zip IS NOT NULL AND (lower(city) || '|' || state) IN (${ph(cityKeys.length)})
  `).all(...cityKeys).map((r) => r.zip);
}

const transport = new StdioClientTransport({
  command: process.execPath,
  args: ['--experimental-sqlite', path.join(HERE, '..', 'src', 'index.js')],
  stderr: 'inherit',
});
const client = new Client({ name: 'push-execute', version: '1.0.0' });
await client.connect(transport);

const call = async (name, args) => {
  const r = await client.callTool({ name, arguments: args });
  const body = (r.content || []).map((c) => c.text).join('\n');
  return { body, isError: !!r.isError };
};

const results = [];
console.log(`# ${EXECUTE ? 'EXECUTING' : 'DRY RUN'} push plan\n`);

for (const t of PLAN.plan) {
  const targets = (t.targets || []).filter((x) => x.to_push > 0);
  if (!targets.length) {
    results.push({ ticket: t.ticket, client: t.client, pushed: 0, targets: 0, note: t.note || 'nothing available in territory' });
    console.log(`## ${t.ticket} — skipped (${t.note || 'nothing available in territory'})\n`);
    continue;
  }
  console.log(`## ${t.ticket} — ${t.client}`);
  let pushed = 0;
  let attempted = 0;
  for (const g of targets) {
    const zips = g.zips?.length ? g.zips : zipsForCities(g.cityKeys || []);
    if (!zips.length) { console.log(`   ${g.campaign_id}: no resolvable ZIP territory — skip`); continue; }

    const args = {
      verticals: g.accepts || [g.vertical],
      zips,
      require_name: true,
      require_geo: true,
      exclude_unsubscribed: true,
      target_campaign_id: g.campaign_id,
      limit: g.to_push,
      verify_target_live: true,
      max_verify_leads: 2000,
      dry_run: !EXECUTE,
    };
    const { body, isError } = await call('export_leads', args);
    const matched = Number(body.match(/matched:\s+(\d+)/)?.[1] ?? 0);
    const accepted = Number(body.match(/upload:\s+(\d+) leads accepted/)?.[1] ?? 0);
    const wouldPush = Number(body.match(/would push in (\d+) batch/)?.[1] ?? 0);
    const selected = Number(body.match(/selected:\s+(\d+)/)?.[1] ?? 0);
    attempted += selected;
    pushed += EXECUTE ? accepted : selected;
    const errLine = body.match(/^.*failed.*$/m)?.[0];
    console.log(`   ${g.campaign_id} [${g.status}] ${g.vertical}: matched=${matched} selected=${selected}`
      + `${EXECUTE ? ` accepted=${accepted}` : ` (dry, ${wouldPush} batch)`}${isError ? '  ERROR' : ''}`
      + `${errLine && isError ? ` :: ${errLine.slice(0, 120)}` : ''}`);
  }
  results.push({ ticket: t.ticket, client: t.client, pushed, attempted, targets: targets.length });
  console.log(`   -> ${EXECUTE ? 'pushed' : 'would push'} ${pushed} leads\n`);
}

console.log('#'.repeat(78));
console.log(`# RESULT — ${EXECUTE ? 'leads pushed' : 'dry run'} per ticket`);
console.log('#'.repeat(78));
console.log('ticket        pushed  targets  client / note');
console.log('------------  ------  -------  -------------');
for (const r of results.sort((a, b) => b.pushed - a.pushed)) {
  console.log(`${r.ticket.padEnd(12)}  ${String(r.pushed).padStart(6)}  ${String(r.targets).padStart(7)}  `
    + `${r.client || ''}${r.note ? ` — ${r.note}` : ''}`);
}
const total = results.reduce((s, r) => s + r.pushed, 0);
console.log(`\nTOTAL ${EXECUTE ? 'pushed' : 'would push'}: ${total} leads`);

const LOW = 50;
const low = results.filter((r) => r.pushed < LOW);
console.log(`\n## Tickets with LOW leads pushed (< ${LOW}) — ${low.length} of ${results.length}`);
for (const r of low) {
  console.log(`  ${r.ticket.padEnd(12)} ${String(r.pushed).padStart(4)}  ${r.client || ''}${r.note ? ` — ${r.note}` : ''}`);
}

fs.writeFileSync(path.join(HERE, '..', 'data', 'push_results.json'),
  JSON.stringify({ executed: EXECUTE, total, results }, null, 2));
await client.close();
