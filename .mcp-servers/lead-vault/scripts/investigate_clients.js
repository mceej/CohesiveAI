/**
 * Read-only investigation for a set of client name hints: find their campaigns,
 * pull analytics, and summarise the health signals the tickets need.
 *
 *   node --experimental-sqlite scripts/investigate_clients.js "abbott animation" "stuart industries"
 */
import { resolveApiKey } from '../src/config.js';
import { Smartlead } from '../src/smartlead.js';
import { parseCampaignName, classifyText, UNKNOWN } from '../src/classify.js';

const HINTS = process.argv.slice(2).filter((a) => !a.startsWith('--')).map((h) => h.toLowerCase());
if (!HINTS.length) { console.error('give at least one client hint'); process.exit(1); }

const { key } = resolveApiKey();
const sl = new Smartlead(key);
const all = await sl.listCampaigns();

const pct = (a, b) => (b ? `${((100 * a) / b).toFixed(1)}%` : '—');

for (const hint of HINTS) {
  const owned = all.filter((c) => String(c.name).toLowerCase().includes(hint));
  console.log(`\n${'='.repeat(78)}\n# "${hint}" -> ${owned.length} campaign(s)\n${'='.repeat(78)}`);
  if (!owned.length) { console.log('NONE FOUND on this Smartlead account.'); continue; }

  for (const c of owned.sort((a, b) => String(b.created_at).localeCompare(String(a.created_at)))) {
    const { clientBase, verticalRaw } = parseCampaignName(c.name);
    const vertical = classifyText(verticalRaw) || classifyText(c.name) || UNKNOWN.slug;
    console.log(`\n-- ${c.id}  ${c.status}  created ${String(c.created_at).slice(0, 10)}`);
    console.log(`   name: ${c.name}`);
    console.log(`   client="${clientBase}"  tail="${verticalRaw}"  vertical=${vertical}`);
    console.log(`   max_leads_per_day=${c.max_leads_per_day}  min_time_btwn=${c.min_time_btwn_emails}  `
      + `follow_up_pct=${c.follow_up_percentage}  plain_text=${c.send_as_plain_text}`);
    const cron = c.scheduler_cron_value || {};
    console.log(`   schedule: ${cron.startHour}-${cron.endHour} ${cron.tz} days=${(cron.days || []).join('')}`);

    let stats = null;
    try { stats = await sl.get(`/campaigns/${c.id}/analytics`); } catch (e) { console.log(`   analytics failed: ${e.message}`); }
    if (stats) {
      const sent = Number(stats.sent_count || 0);
      const uniqOpen = Number(stats.unique_open_count || 0);
      const reply = Number(stats.reply_count || 0);
      const bounce = Number(stats.bounce_count || 0);
      const unsub = Number(stats.unsubscribed_count || 0);
      const total = Number(stats.campaign_lead_stats?.total ?? stats.total_count ?? 0);
      console.log(`   leads: total=${total} sent=${sent} | opens=${uniqOpen} (${pct(uniqOpen, sent)}) `
        + `replies=${reply} (${pct(reply, sent)}) bounces=${bounce} (${pct(bounce, sent)}) unsub=${unsub}`);
      if (stats.campaign_lead_stats) {
        const s = stats.campaign_lead_stats;
        console.log(`   lead states: ${Object.entries(s).filter(([, v]) => v).map(([k, v]) => `${k}=${v}`).join(' ')}`);
      }
      if (stats.client_name || stats.client_email) {
        console.log(`   client acct: ${stats.client_name || ''} ${stats.client_email || ''}`);
      }
    }
  }
}
console.log(`\n${sl.calls} API calls.`);
