/**
 * First-run seed: sync recently onboarded campaigns into the real vault and print
 * the resulting inventory. Also exercises the live CSV write path (local file
 * only — never pushes to Smartlead).
 */
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const DAYS = Number(process.env.DAYS || 14);
const MAX_CAMPAIGNS = Number(process.env.MAX_CAMPAIGNS || 12);
const MAX_LEADS = Number(process.env.MAX_LEADS || 500);

const transport = new StdioClientTransport({
  command: process.execPath,
  args: ['--experimental-sqlite', path.join(HERE, '..', 'src', 'index.js')],
  stderr: 'inherit',
});
const client = new Client({ name: 'seed', version: '1.0.0' });
await client.connect(transport);

const call = async (name, args = {}) => {
  const res = await client.callTool({ name, arguments: args });
  const body = (res.content || []).map((c) => c.text).join('\n');
  console.log(`\n${'='.repeat(72)}\n>> ${name} ${JSON.stringify(args)}\n${'='.repeat(72)}\n${body}`);
  if (res.isError) throw new Error(`${name} failed`);
  return body;
};

await call('sync_campaigns', {
  days: DAYS, max_campaigns: MAX_CAMPAIGNS, max_leads_per_campaign: MAX_LEADS,
});
await call('vault_stats');
await call('browse_verticals', {});
await call('browse_geos', { level: 'state', limit: 15 });
await call('browse_geos', { level: 'city', limit: 12 });

// Real write, local file only.
await call('export_leads', {
  require_geo: true, require_name: true, limit: 50,
  csv_path: 'sample_export.csv', dry_run: false,
});

await client.close();
