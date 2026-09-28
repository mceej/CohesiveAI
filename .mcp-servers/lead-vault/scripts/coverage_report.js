/**
 * Per-ticket coverage: for each scrape-flagged Linear ticket, how much vault
 * inventory now exists in the verticals it asked for — in total, and inside the
 * territory the ticket actually specifies.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { DatabaseSync } from 'node:sqlite';
import { DB_PATH } from '../src/config.js';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REQ = JSON.parse(fs.readFileSync(path.join(HERE, '..', 'data', 'scrape_requirements.json'), 'utf8'));
const db = new DatabaseSync(DB_PATH);

const ph = (n) => Array.from({ length: n }, () => '?').join(',');

function count(slugs, { states = [], zips = [] } = {}) {
  if (!slugs.length) return 0;
  const w = [`vertical IN (${ph(slugs.length)})`, 'is_unsubscribed = 0'];
  const p = [...slugs];
  if (zips.length) { w.push(`zip IN (${ph(zips.length)})`); p.push(...zips); }
  else if (states.length) { w.push(`state IN (${ph(states.length)})`); p.push(...states); }
  return db.prepare(`SELECT COUNT(*) n FROM leads WHERE ${w.join(' AND ')}`).all(...p)[0].n;
}

function perSlug(slugs, geo) {
  return slugs.map((s) => `${s}=${count([s], geo)}`).join(', ');
}

console.log('# Vault coverage vs. scrape-flagged tickets\n');
const total = db.prepare('SELECT COUNT(*) n FROM leads').all()[0].n;
console.log(`Vault holds ${total} leads across `
  + `${db.prepare('SELECT COUNT(DISTINCT vertical) n FROM leads').all()[0].n} verticals, `
  + `${db.prepare('SELECT COUNT(DISTINCT state) n FROM leads WHERE state IS NOT NULL').all()[0].n} states.\n`);

const rows = [];
for (const t of REQ.tickets) {
  const geo = { states: t.geo?.states ?? [], zips: t.geo?.zips ?? [] };
  const anyGeo = count(t.slugs);
  const inGeo = (geo.states.length || geo.zips.length) ? count(t.slugs, geo) : null;
  rows.push({ t, anyGeo, inGeo, geo });
}

for (const { t, anyGeo, inGeo, geo } of rows) {
  const geoLabel = geo.zips.length ? `${geo.zips.length} ZIPs` : (geo.states.length ? geo.states.join('/') : 'unscoped');
  console.log(`## ${t.id} — ${t.client}`);
  console.log(`   flag:      ${t.flag}`);
  console.log(`   slugs:     ${t.slugs.join(', ')}`);
  console.log(`   territory: ${geoLabel}${t.geo?.note ? ` (${t.geo.note})` : ''}`);
  console.log(`   inventory: ${anyGeo} leads in these verticals nationwide`);
  if (inGeo !== null) {
    const verdict = inGeo === 0 ? 'NO USABLE INVENTORY — needs a fresh scrape'
      : inGeo < 200 ? 'thin — supplement with a scrape'
      : 'usable';
    console.log(`              ${inGeo} inside the territory  -> ${verdict}`);
    if (inGeo > 0) console.log(`              breakdown: ${perSlug(t.slugs, geo)}`);
  } else {
    console.log(`              (no territory in ticket — nationwide pool applies)`);
  }
  console.log('');
}

console.log('# Where the vault is strong, by vertical x state\n');
console.log('vertical            state  leads');
console.log('------------------  -----  -----');
for (const r of db.prepare(`
  SELECT vertical, state, COUNT(*) n FROM leads
  WHERE state IS NOT NULL AND vertical IN (${ph(REQ.union_slugs.length)})
  GROUP BY vertical, state HAVING n >= 100 ORDER BY vertical, n DESC
`).all(...REQ.union_slugs)) {
  console.log(`${r.vertical.padEnd(18)}  ${r.state}     ${String(r.n).padStart(5)}`);
}
