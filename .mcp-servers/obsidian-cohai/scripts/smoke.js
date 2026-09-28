#!/usr/bin/env node
/**
 * Drives the server over real stdio JSON-RPC.
 * Destructive tools run against a throwaway scope; the live COHAI folder is only read.
 */
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const SERVER = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'src', 'index.js');

function client(env) {
  const p = spawn('node', [SERVER], { env: { ...process.env, ...env }, stdio: ['pipe', 'pipe', 'pipe'] });
  let buf = '';
  const waiters = new Map();
  p.stdout.on('data', (d) => {
    buf += d.toString();
    let i;
    while ((i = buf.indexOf('\n')) >= 0) {
      const line = buf.slice(0, i).trim();
      buf = buf.slice(i + 1);
      if (!line) continue;
      let msg;
      try { msg = JSON.parse(line); } catch { continue; }
      const w = waiters.get(msg.id);
      if (w) { waiters.delete(msg.id); w(msg); }
    }
  });
  let id = 0;
  const call = (method, params) => new Promise((res, rej) => {
    const myId = ++id;
    waiters.set(myId, res);
    p.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: myId, method, params }) + '\n');
    setTimeout(() => { if (waiters.has(myId)) { waiters.delete(myId); rej(new Error(`timeout: ${method}`)); } }, 10000);
  });
  return { proc: p, call, stderr: () => p.stderr };
}

const out = (m) => m?.result?.content?.[0]?.text ?? JSON.stringify(m?.error ?? m);
const isErr = (m) => Boolean(m?.result?.isError);

let pass = 0, fail = 0;
function check(name, cond, detail = '') {
  if (cond) { pass++; console.log(`  ok    ${name}`); }
  else { fail++; console.log(`  FAIL  ${name}${detail ? ' -- ' + detail : ''}`); }
}

async function main() {
  // ---------- destructive suite, throwaway scope ----------
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'cohai-smoke-'));
  fs.mkdirSync(path.join(tmp, 'Onboarding'), { recursive: true });
  fs.writeFileSync(path.join(tmp, 'Onboarding', 'Seed.md'), '---\ntags: [seed]\n---\n# Seed\n\n## Log\n\nfirst\n');
  fs.writeFileSync(path.join(tmp, 'Linked.md'), 'points at [[Seed]]\n');
  // a file the server must never reach
  fs.writeFileSync(path.join(path.dirname(tmp), 'OUTSIDE-SECRET.md'), 'do not read me');

  const c = client({ OBSIDIAN_COHAI_ROOT: tmp });
  await c.call('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'smoke', version: '1' } });

  const tools = await c.call('tools/list', {});
  const names = (tools.result?.tools ?? []).map((t) => t.name);
  console.log('\ntools/list');
  check('10 tools exposed', names.length === 10, names.join(','));

  const t = (n, args) => c.call('tools/call', { name: n, arguments: args });

  console.log('\nread paths');
  check('vault_stats finds seeds', out(await t('vault_stats', {})).includes('notes:    2'));
  check('list_notes lists Seed', out(await t('list_notes', {})).includes('Onboarding/Seed.md'));
  check('list_notes subfolder filter', !out(await t('list_notes', { subfolder: 'Onboarding' })).includes('Linked.md'));
  check('list_notes glob', out(await t('list_notes', { pattern: '**/Seed*' })).includes('Seed.md'));
  check('read_note returns body', out(await t('read_note', { path: 'Onboarding/Seed' })).includes('# Seed'));
  check('read_note without .md works', !isErr(await t('read_note', { path: 'Onboarding/Seed' })));

  console.log('\nsearch + metadata');
  check('search finds text', out(await t('search_notes', { query: 'first' })).includes('Seed.md'));
  check('search regex', out(await t('search_notes', { query: '^fir', regex: true })).includes('first'));
  check('search miss is clean', out(await t('search_notes', { query: 'zzzznope' })).includes('No matches'));
  const info = out(await t('note_info', { path: 'Onboarding/Seed' }));
  check('note_info tags', info.includes('seed'));
  check('note_info backlinks', info.includes('Linked.md'));
  check('list_tags counts', out(await t('list_tags', {})).includes('seed'));

  console.log('\nwrites');
  check('create_note', !isErr(await t('create_note', { path: 'Clients/Acme.md', content: '# Acme\n' })));
  check('create_note refuses clobber', isErr(await t('create_note', { path: 'Clients/Acme.md', content: 'x' })));
  check('create_note overwrite ok', !isErr(await t('create_note', { path: 'Clients/Acme.md', content: '# Acme\n\n## Log\n', overwrite: true })));
  check('append_note end', !isErr(await t('append_note', { path: 'Clients/Acme', content: 'tail line' })));
  check('append_note under heading', !isErr(await t('append_note', { path: 'Onboarding/Seed', content: 'second', heading: 'Log' })));
  const seed = out(await t('read_note', { path: 'Onboarding/Seed' }));
  check('heading append landed in section', /## Log[\s\S]*first[\s\S]*second/.test(seed), JSON.stringify(seed.slice(-80)));
  check('append_note bad heading errors', isErr(await t('append_note', { path: 'Onboarding/Seed', content: 'x', heading: 'Nope' })));
  check('edit_note', !isErr(await t('edit_note', { path: 'Clients/Acme', old_string: '# Acme', new_string: '# Acme Corp' })));
  check('edit_note missing string errors', isErr(await t('edit_note', { path: 'Clients/Acme', old_string: 'nope', new_string: 'x' })));

  console.log('\nambiguity guard');
  await t('create_note', { path: 'Dup.md', content: 'aa\naa\n', overwrite: true });
  check('edit_note ambiguous errors', isErr(await t('edit_note', { path: 'Dup', old_string: 'aa', new_string: 'bb' })));
  check('edit_note replace_all ok', !isErr(await t('edit_note', { path: 'Dup', old_string: 'aa', new_string: 'bb', replace_all: true })));

  console.log('\npath safety');
  for (const bad of ['../OUTSIDE-SECRET.md', '../../etc/hosts', '/etc/hosts', 'Onboarding/../../OUTSIDE-SECRET.md']) {
    check(`blocked: ${bad}`, isErr(await t('read_note', { path: bad })));
  }
  check('blocked write escape', isErr(await t('create_note', { path: '../escaped.md', content: 'x' })));
  check('outside file untouched', fs.existsSync(path.join(path.dirname(tmp), 'OUTSIDE-SECRET.md')));
  check('no escaped.md created', !fs.existsSync(path.join(path.dirname(tmp), 'escaped.md')));

  console.log('\ndelete is recoverable');
  check('delete_note', !isErr(await t('delete_note', { path: 'Dup' })));
  check('gone from vault', !fs.existsSync(path.join(tmp, 'Dup.md')));
  check('present in .trash', fs.readdirSync(path.join(tmp, '.trash')).some((f) => f.startsWith('Dup (')));
  check('trash excluded from listing', !out(await t('list_notes', {})).includes('.trash'));

  c.proc.kill();

  // ---------- read-only sanity against the real COHAI folder ----------
  console.log('\nlive COHAI folder (read-only)');
  const live = client({});
  await live.call('initialize', { protocolVersion: '2024-11-05', capabilities: {}, clientInfo: { name: 'smoke', version: '1' } });
  const stats = out(await live.call('tools/call', { name: 'vault_stats', arguments: {} }));
  check('resolves real scope', stats.includes('COHAI'), stats.split('\n')[0]);
  check('finds onboarding notes', stats.includes('Onboarding'));
  live.proc.kill();

  fs.rmSync(tmp, { recursive: true, force: true });
  fs.rmSync(path.join(path.dirname(tmp), 'OUTSIDE-SECRET.md'), { force: true });

  console.log(`\n${pass} passed, ${fail} failed`);
  process.exit(fail ? 1 : 0);
}

main().catch((e) => { console.error(e); process.exit(1); });
