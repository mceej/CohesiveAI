/**
 * Diagnose a campaign performance dip: send volume over time, reply categories,
 * and whether "interested" counts are being suppressed by auto-response
 * misclassification (the known reply-classifier issue).
 *
 *   node --experimental-sqlite scripts/diagnose_dip.js 3358960 3358958 3358951
 */
import { resolveApiKey } from '../src/config.js';
import { Smartlead } from '../src/smartlead.js';

const IDS = process.argv.slice(2).filter((a) => /^\d+$/.test(a)).map(Number);
if (!IDS.length) { console.error('give campaign ids'); process.exit(1); }

const { key } = resolveApiKey();
const sl = new Smartlead(key);

for (const id of IDS) {
  console.log(`\n${'='.repeat(78)}\n# campaign ${id}\n${'='.repeat(78)}`);

  let a = null;
  try { a = await sl.get(`/campaigns/${id}/analytics`); } catch (e) { console.log(`analytics: ${e.message}`); }
  if (a) {
    console.log(`name: ${a.name || '?'}   status: ${a.status || '?'}`);
    console.log(`sent=${a.sent_count} replies=${a.reply_count} bounces=${a.bounce_count} `
      + `unsub=${a.unsubscribed_count} interested=${a.campaign_lead_stats?.interested ?? '?'}`);
    if (a.started_at || a.end_date) console.log(`window: ${a.started_at || '?'} -> ${a.end_date || 'ongoing'}`);
  }

  // Per-sequence breakdown shows whether follow-ups are firing at all.
  try {
    const seq = await sl.get(`/campaigns/${id}/sequences`);
    if (Array.isArray(seq)) {
      console.log(`sequence steps: ${seq.length}`);
      for (const s of seq) {
        const variants = s.seq_variants?.length ?? (s.seq_delay_details ? 1 : 0);
        console.log(`  step ${s.seq_number}: delay=${s.seq_delay_details?.delay_in_days ?? '?'}d `
          + `variants=${variants} subject="${String(s.subject || s.seq_variants?.[0]?.subject || '').slice(0, 60)}"`);
      }
    }
  } catch (e) { console.log(`sequences: ${e.message}`); }

  // Reply categories across the lead list: is anything being marked interested?
  const cats = new Map();
  const statuses = new Map();
  let scanned = 0;
  try {
    for await (const page of sl.iterateLeads(id, { max: 1500 })) {
      for (const r of page.rows) {
        scanned++;
        statuses.set(r.status, (statuses.get(r.status) || 0) + 1);
        const c = r.lead_category_id;
        if (c !== null && c !== undefined) cats.set(c, (cats.get(c) || 0) + 1);
      }
    }
  } catch (e) { console.log(`leads: ${e.message}`); }
  console.log(`scanned ${scanned} leads`);
  console.log(`  statuses:   ${[...statuses].sort((x, y) => y[1] - x[1]).map(([k, v]) => `${k}=${v}`).join(' ')}`);
  console.log(`  categories: ${cats.size ? [...cats].sort((x, y) => y[1] - x[1]).map(([k, v]) => `id${k}=${v}`).join(' ') : '(none assigned)'}`);
}
console.log(`\n${sl.calls} API calls.`);
