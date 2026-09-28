/**
 * Import the campaigns in data/import_plan.json into the vault, in bounded
 * chunks so each MCP call stays short and progress is visible.
 *
 *   node --experimental-sqlite scripts/import_plan.js [--leads 500] [--chunk 7]
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const plan = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'data', 'import_plan.json'), 'utf8'));
const arg = (n, d) => { const i = process.argv.indexOf(`--${n}`); return i > -1 ? Number(process.argv[i + 1]) : d; };
const LEADS = arg('leads', 500);
const CHUNK = arg('chunk', 7);

const transport = new StdioClientTransport({
  command: process.execPath,
  args: ['--experimental-sqlite', path.join(HERE, '..', 'src', 'index.js')],
  stderr: 'inherit',
});
const client = new Client({ name: 'import-plan', version: '1.0.0' });
await client.connect(transport);

const call = async (name, args = {}) => {
  const r = await client.callTool({ name, arguments: args });
  const body = (r.content || []).map((c) => c.text).join('\n');
  if (r.isError) throw new Error(body);
  return body;
};

const ids = plan.campaign_ids;
console.log(`Importing ${ids.length} campaigns, up to ${LEADS} leads each, ${CHUNK} per call.\n`);

for (let i = 0; i < ids.length; i += CHUNK) {
  const batch = ids.slice(i, i + CHUNK);
  const label = `chunk ${Math.floor(i / CHUNK) + 1}/${Math.ceil(ids.length / CHUNK)}`;
  console.log(`${'='.repeat(72)}\n${label}: campaigns ${batch.join(', ')}\n${'='.repeat(72)}`);
  const out = await call('sync_campaigns', {
    campaign_ids: batch, max_campaigns: batch.length, max_leads_per_campaign: LEADS,
  });
  console.log(out);
}

console.log(`\n${'#'.repeat(72)}\n# FINAL INVENTORY\n${'#'.repeat(72)}`);
console.log(await call('vault_stats'));
console.log(await call('browse_verticals', {}));
await client.close();
