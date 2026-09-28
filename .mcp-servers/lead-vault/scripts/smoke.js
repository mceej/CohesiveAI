/**
 * End-to-end smoke test: spawns the server over real stdio MCP and exercises
 * every tool against the live Smartlead account. Read-only apart from writes to
 * a throwaway SQLite file — export_leads is only ever called with dry_run.
 */
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SERVER = path.join(HERE, '..', 'src', 'index.js');
const TMP_DB = path.join(HERE, '..', 'data', 'smoke.db');

for (const f of [TMP_DB, `${TMP_DB}-wal`, `${TMP_DB}-shm`]) fs.rmSync(f, { force: true });

const SYNC_CAMPAIGN = Number(process.env.SMOKE_CAMPAIGN_ID || 3736626); // ModernEdge - HVAC
const TARGET_CAMPAIGN = Number(process.env.SMOKE_TARGET_ID || 3739666); // Rolling Suds SD La Jolla (DRAFTED)

const transport = new StdioClientTransport({
  command: process.execPath,
  args: ['--experimental-sqlite', SERVER],
  env: { ...process.env, LEAD_VAULT_DB: TMP_DB },
  stderr: 'inherit',
});
const client = new Client({ name: 'smoke', version: '1.0.0' });

let failures = 0;
async function step(label, fn) {
  process.stdout.write(`\n===== ${label}\n`);
  try {
    const out = await fn();
    if (out) process.stdout.write(String(out).split('\n').slice(0, 22).join('\n') + '\n');
    console.log(`-- PASS: ${label}`);
  } catch (err) {
    failures++;
    console.log(`-- FAIL: ${label}: ${err.message}`);
  }
}

const callText = async (name, args = {}) => {
  const res = await client.callTool({ name, arguments: args });
  const body = (res.content || []).map((c) => c.text).join('\n');
  if (res.isError) throw new Error(body);
  return body;
};

await client.connect(transport);

await step('tools/list', async () => {
  const { tools } = await client.listTools();
  const names = tools.map((t) => t.name).sort();
  const expected = ['browse_geos', 'browse_verticals', 'export_leads', 'list_campaigns',
    'reclassify_vault', 'search_leads', 'set_campaign_vertical', 'sync_campaigns',
    'taxonomy', 'vault_stats'];
  const missing = expected.filter((e) => !names.includes(e));
  if (missing.length) throw new Error(`missing tools: ${missing.join(',')}`);
  return `${tools.length} tools: ${names.join(', ')}`;
});

await step('taxonomy (empty vault)', () => callText('taxonomy'));
await step('vault_stats (empty vault)', () => callText('vault_stats'));
await step('list_campaigns source=smartlead days=3', () => callText('list_campaigns', { source: 'smartlead', days: 3, limit: 12 }));
await step('sync_campaigns (600 leads from one campaign)', () => callText('sync_campaigns', {
  campaign_ids: [SYNC_CAMPAIGN], max_leads_per_campaign: 600,
}));
await step('sync_campaigns resume (next 200)', () => callText('sync_campaigns', {
  campaign_ids: [SYNC_CAMPAIGN], max_leads_per_campaign: 200, resume: true,
}));
await step('vault_stats (after sync)', () => callText('vault_stats'));
await step('browse_verticals', () => callText('browse_verticals'));
await step('browse_geos level=state', () => callText('browse_geos', { level: 'state' }));
await step('browse_geos level=city', () => callText('browse_geos', { level: 'city', limit: 10 }));
await step('search_leads hvac', () => callText('search_leads', { verticals: ['hvac'], limit: 5 }));
await step('search_leads hvac + geo + require_name', () => callText('search_leads', {
  verticals: ['hvac'], require_geo: true, require_name: true, exclude_contacted: false, limit: 5,
}));
await step('search_leads exclude_contacted (should shrink)', async () => {
  const a = await callText('search_leads', { verticals: ['hvac'], limit: 1 });
  const b = await callText('search_leads', { verticals: ['hvac'], exclude_contacted: true, limit: 1 });
  const na = Number(a.match(/# (\d+) leads match/)?.[1]);
  const nb = Number(b.match(/# (\d+) leads match/)?.[1]);
  if (!(nb <= na)) throw new Error(`exclude_contacted grew the set: ${na} -> ${nb}`);
  return `all=${na}, uncontacted=${nb}`;
});
await step('list_campaigns source=vault', () => callText('list_campaigns', { source: 'vault' }));
await step('set_campaign_vertical override', () => callText('set_campaign_vertical', {
  campaign_id: SYNC_CAMPAIGN, vertical: 'hvac',
}));
await step('set_campaign_vertical rejects bad slug', async () => {
  const out = await callText('set_campaign_vertical', { campaign_id: SYNC_CAMPAIGN, vertical: 'not_a_vertical' });
  if (!/not a taxonomy slug/i.test(out)) throw new Error('bad slug was accepted');
  return out;
});
await step('export_leads DRY RUN to csv (no target)', () => callText('export_leads', {
  verticals: ['hvac'], require_geo: true, limit: 25, csv_path: 'smoke_export.csv',
}));
await step('export_leads DRY RUN with live target dedupe', () => callText('export_leads', {
  verticals: ['hvac'], require_geo: true, limit: 25,
  target_campaign_id: TARGET_CAMPAIGN, max_verify_leads: 200,
}));
await step('csv was NOT written during dry run', async () => {
  const p = path.join(HERE, '..', 'data', 'smoke_export.csv');
  if (fs.existsSync(p)) throw new Error('dry run wrote a CSV — it must not');
  return 'confirmed: no file on disk';
});
await step('reclassify_vault dry_run', () => callText('reclassify_vault', { dry_run: true }));
await step('vault_stats (final)', () => callText('vault_stats'));

await client.close();
console.log(`\n${failures === 0 ? 'ALL STEPS PASSED' : `${failures} STEP(S) FAILED`}`);
process.exit(failures === 0 ? 0 : 1);
