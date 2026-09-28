/** Re-run classification + campaign-name re-parse over the stored vault. */
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const transport = new StdioClientTransport({
  command: process.execPath,
  args: ['--experimental-sqlite', path.join(HERE, '..', 'src', 'index.js')],
  stderr: 'inherit',
});
const client = new Client({ name: 'reclassify', version: '1.0.0' });
await client.connect(transport);

const call = async (name, args = {}) => {
  const r = await client.callTool({ name, arguments: args });
  console.log(`\n>> ${name} ${JSON.stringify(args)}\n${(r.content || []).map((c) => c.text).join('\n')}`);
};

await call('reclassify_vault', { dry_run: true });
if (!process.argv.includes('--dry-run')) await call('reclassify_vault', {});
await call('list_campaigns', { source: 'vault' });
await client.close();
