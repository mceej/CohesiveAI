/**
 * Classifier accuracy probe. Pulls live leads from a spread of recent campaigns
 * (single-vertical AND catch-all) and reports how the taxonomy resolved them,
 * plus every industry label it could NOT classify — that list is the to-do for
 * taxonomy gaps.
 */
import { resolveApiKey } from '../src/config.js';
import { Smartlead } from '../src/smartlead.js';
import { classifyLead, parseCampaignName, classifyText, UNKNOWN } from '../src/classify.js';

const PER_CAMPAIGN = Number(process.env.N || 200);
const CAMPAIGNS = [
  3732813, // Clover Cleaning Services - Commercial          (catch-all)
  3733069, // Charlie's Cleaning Company - RE/PM
  3734169, // EnviroMaster North Orange County - senior living/hospice
  3735197, // Brothers that just do Gutters Hudson Valley - PM/RE
  3738380, // CreativeTech IT Services - Medical & Dental
  3736625, // Redbird Services - Painting
  3735947, // EnviroMaster Central Coast - Restaurants
];

const { key } = resolveApiKey();
const sl = new Smartlead(key);
const all = await sl.listCampaigns();
const byId = new Map(all.map((c) => [Number(c.id), c]));

const unmatched = new Map();
let grand = { leads: 0, geo: 0, zip: 0, fromLead: 0, fromCampaign: 0, fromCompany: 0, unclassified: 0 };

for (const id of CAMPAIGNS) {
  const c = byId.get(id);
  if (!c) { console.log(`\n### ${id} — NOT FOUND on account`); continue; }
  const { clientBase, verticalRaw } = parseCampaignName(c.name);
  const campVert = classifyText(verticalRaw) || classifyText(c.name) || UNKNOWN.slug;

  const dist = new Map();
  const srcDist = new Map();
  const examples = new Map();
  let n = 0, geo = 0, zip = 0;

  for await (const page of sl.iterateLeads(id, { max: PER_CAMPAIGN })) {
    for (const row of page.rows) {
      const lead = row.lead || {};
      if (!lead.email) continue;
      const cls = classifyLead(lead, campVert);
      n++;
      if (cls.state) geo++;
      if (cls.zip) zip++;
      dist.set(cls.vertical, (dist.get(cls.vertical) || 0) + 1);
      srcDist.set(cls.verticalSource, (srcDist.get(cls.verticalSource) || 0) + 1);
      if (cls.industryRaw && !examples.has(cls.industryRaw)) examples.set(cls.industryRaw, cls.vertical);
      if (cls.vertical === UNKNOWN.slug && cls.industryRaw) {
        unmatched.set(cls.industryRaw, (unmatched.get(cls.industryRaw) || 0) + 1);
      }
    }
  }

  grand.leads += n; grand.geo += geo; grand.zip += zip;
  grand.fromLead += srcDist.get('lead_industry') || 0;
  grand.fromCompany += srcDist.get('company_name') || 0;
  grand.fromCampaign += srcDist.get('campaign') || 0;
  grand.unclassified += dist.get(UNKNOWN.slug) || 0;

  console.log(`\n### ${id} — ${c.name}`);
  console.log(`client="${clientBase}"  name-tail="${verticalRaw}"  -> campaign vertical: ${campVert}`);
  console.log(`${n} leads | geo ${geo} (${Math.round(100 * geo / (n || 1))}%) | zip ${zip} | signal: ${[...srcDist].map(([k, v]) => `${k}=${v}`).join(' ')}`);
  console.log('verticals: ' + [...dist].sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k}=${v}`).join(', '));
  const sample = [...examples].slice(0, 8).map(([ind, v]) => `    "${ind}" -> ${v}`).join('\n');
  if (sample) console.log('industry -> slug:\n' + sample);
}

console.log(`\n${'='.repeat(70)}`);
console.log(`TOTAL ${grand.leads} leads`);
console.log(`  geo resolved:      ${grand.geo} (${Math.round(100 * grand.geo / grand.leads)}%)`);
console.log(`  zip resolved:      ${grand.zip} (${Math.round(100 * grand.zip / grand.leads)}%)`);
console.log(`  vertical from lead industry: ${grand.fromLead} (${Math.round(100 * grand.fromLead / grand.leads)}%)`);
console.log(`  from company name:          ${grand.fromCompany}`);
console.log(`  fell back to campaign:      ${grand.fromCampaign}`);
console.log(`  unclassified:               ${grand.unclassified} (${Math.round(100 * grand.unclassified / grand.leads)}%)`);

if (unmatched.size) {
  console.log(`\nUNMATCHED industry labels (${unmatched.size} distinct) — taxonomy gaps:`);
  for (const [k, v] of [...unmatched].sort((a, b) => b[1] - a[1]).slice(0, 40)) console.log(`  ${String(v).padStart(4)}  ${k}`);
} else {
  console.log('\nNo unmatched industry labels.');
}
console.log(`\n${sl.calls} API calls.`);
