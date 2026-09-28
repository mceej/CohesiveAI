#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { CallToolRequestSchema, ListToolsRequestSchema } from '@modelcontextprotocol/sdk/types.js';

import { resolveApiKey, redact, DB_PATH } from './config.js';
import { Smartlead } from './smartlead.js';
import {
  openDb, nowIso, upsertCampaign, upsertLead, linkCampaignLead, buildFilter,
  countLeads, selectLeads, rollup, recordExport, refreshCampaignCounts, CONTACTED_STATUSES,
} from './db.js';
import {
  VERTICALS, UNKNOWN, verticalLabel, isKnownVertical, classifyText,
  parseCampaignName, classifyLead,
} from './classify.js';

const log = (...a) => console.error('[lead-vault]', ...a);

const { key: API_KEY, source: KEY_SOURCE } = resolveApiKey();
const sl = new Smartlead(API_KEY, { minIntervalMs: Number(process.env.LEAD_VAULT_MIN_INTERVAL_MS || 260) });
const db = openDb();

// ---------------------------------------------------------------- helpers

let campaignCache = { at: 0, rows: null };
const CACHE_TTL_MS = 10 * 60 * 1000;

async function allCampaigns({ force = false } = {}) {
  if (!force && campaignCache.rows && Date.now() - campaignCache.at < CACHE_TTL_MS) return campaignCache.rows;
  const rows = await sl.listCampaigns();
  if (!Array.isArray(rows)) throw new Error('unexpected /campaigns payload');
  campaignCache = { at: Date.now(), rows };
  return rows;
}

function campaignMeta(c) {
  const { client, clientBase, verticalRaw } = parseCampaignName(c.name);
  const vertical = classifyText(verticalRaw) || classifyText(c.name) || UNKNOWN.slug;
  return {
    id: c.id, name: c.name, client, clientBase, verticalRaw, vertical,
    status: c.status, createdAt: c.created_at, updatedAt: c.updated_at,
  };
}

function sinceIso(days) {
  return new Date(Date.now() - Number(days) * 86400_000).toISOString();
}

function filterCampaignList(rows, { days, statuses, client_contains, name_contains, vertical, campaign_ids }) {
  let out = rows.map(campaignMeta);
  if (campaign_ids?.length) {
    const want = new Set(campaign_ids.map(Number));
    return out.filter((c) => want.has(Number(c.id)));
  }
  if (days) { const cut = sinceIso(days); out = out.filter((c) => (c.createdAt || '') >= cut); }
  if (statuses?.length) { const s = new Set(statuses.map((x) => x.toUpperCase())); out = out.filter((c) => s.has(String(c.status).toUpperCase())); }
  if (client_contains) { const q = client_contains.toLowerCase(); out = out.filter((c) => c.clientBase.toLowerCase().includes(q)); }
  if (name_contains) { const q = name_contains.toLowerCase(); out = out.filter((c) => c.name.toLowerCase().includes(q)); }
  if (vertical) out = out.filter((c) => c.vertical === vertical);
  out.sort((a, b) => String(b.createdAt).localeCompare(String(a.createdAt)));
  return out;
}

function text(s) { return { content: [{ type: 'text', text: s }] }; }

function table(rows, cols) {
  if (!rows.length) return '(none)';
  const head = cols.map((c) => c.label ?? c.key);
  const body = rows.map((r) => cols.map((c) => {
    const v = c.get ? c.get(r) : r[c.key];
    return v === null || v === undefined ? '' : String(v);
  }));
  const widths = head.map((h, i) => Math.max(h.length, ...body.map((b) => b[i].length)));
  const line = (cells) => cells.map((c, i) => c.padEnd(widths[i])).join('  ').trimEnd();
  return [line(head), line(widths.map((w) => '-'.repeat(w))), ...body.map(line)].join('\n');
}

function csvCell(v) {
  const s = v === null || v === undefined ? '' : String(v);
  return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
}

const CSV_COLS = ['email', 'first_name', 'last_name', 'company_name', 'website', 'phone',
  'city', 'state', 'zip', 'location_raw', 'vertical', 'industry_raw'];

function toCsv(rows) {
  return [CSV_COLS.join(','), ...rows.map((r) => CSV_COLS.map((c) => csvCell(r[c])).join(','))].join('\n') + '\n';
}

/** Vault row -> Smartlead add-leads payload. */
function toSmartleadLead(r) {
  const cf = {};
  if (r.industry_raw) cf.informalIndustry = r.industry_raw;
  if (r.city) cf.informalAddress = r.city;
  if (r.state) cf.state = r.state;
  if (r.zip) cf.Zipcode = r.zip;
  if (r.location_raw) cf.businessAddress = r.location_raw;
  cf.source = 'lead_vault';
  return {
    first_name: r.first_name || '',
    last_name: r.last_name || '',
    email: r.email,
    phone_number: r.phone || '',
    company_name: r.company_name || '',
    website: r.website || r.company_url || '',
    location: r.location_raw || '',
    linkedin_profile: r.linkedin || '',
    company_url: r.company_url || r.website || '',
    custom_fields: cf,
  };
}

function chunk(arr, n) {
  const out = [];
  for (let i = 0; i < arr.length; i += n) out.push(arr.slice(i, i + n));
  return out;
}

/** Pull leads for one campaign into the vault. Returns a per-campaign report. */
async function syncOneCampaign(meta, { maxLeads, resume }) {
  upsertCampaign(db, meta);
  const row = db.prepare('SELECT sync_offset FROM campaigns WHERE id = ?').all(meta.id)[0];
  const startOffset = resume ? (row?.sync_offset ?? 0) : 0;

  let pulled = 0, newLeads = 0, total = null;
  let offset = startOffset;
  const seenAt = nowIso();

  for await (const page of sl.iterateLeads(meta.id, { startOffset, max: maxLeads })) {
    total = page.total ?? total;
    for (const row2 of page.rows) {
      const lead = row2.lead || {};
      if (!lead.email) continue;
      const existed = db.prepare('SELECT 1 AS x FROM leads WHERE id = ?').all(lead.id).length > 0;
      const cls = classifyLead(lead, meta.vertical);
      upsertLead(db, {
        id: lead.id,
        email: String(lead.email).trim(),
        firstName: lead.first_name, lastName: lead.last_name,
        companyName: lead.company_name, website: lead.website, companyUrl: lead.company_url,
        phone: lead.phone_number, linkedin: lead.linkedin_profile,
        locationRaw: cls.locationRaw,
        street: cls.street, city: cls.city, state: cls.state, zip: cls.zip,
        industryRaw: cls.industryRaw, vertical: cls.vertical, verticalSource: cls.verticalSource,
        leadType: (lead.custom_fields || {}).type,
        emailType: (lead.custom_fields || {}).emailType || (lead.custom_fields || {}).EmailType,
        source: (lead.custom_fields || {}).source,
        isUnsubscribed: lead.is_unsubscribed ? 1 : 0,
        customFields: JSON.stringify(lead.custom_fields || {}),
        seenAt,
      });
      if (!existed) newLeads++;
      linkCampaignLead(db, meta.id, lead.id, row2.status, row2.lead_category_id, row2.created_at);
      pulled++;
    }
    offset = page.offset;
    db.prepare('UPDATE campaigns SET sync_offset = ?, total_leads = ?, synced_at = ? WHERE id = ?')
      .run(offset, total ?? null, seenAt, meta.id);
  }

  return { id: meta.id, name: meta.name, client: meta.clientBase, vertical: meta.vertical,
    status: meta.status, created: (meta.createdAt || '').slice(0, 10),
    total_in_smartlead: total, pulled, new_leads: newLeads, offset,
    remaining: total !== null ? Math.max(0, total - offset) : null };
}

// ---------------------------------------------------------------- tool schemas

const FILTER_PROPS = {
  verticals: { type: 'array', items: { type: 'string' }, description: 'Taxonomy slugs (see `taxonomy` tool), e.g. ["hvac","re_pm"].' },
  states: { type: 'array', items: { type: 'string' }, description: '2-letter state codes.' },
  cities: { type: 'array', items: { type: 'string' }, description: 'City names (case-insensitive, exact match).' },
  zips: { type: 'array', items: { type: 'string' }, description: '5-digit ZIPs.' },
  industry_contains: { type: 'string', description: 'Substring match on the raw industry label or company name.' },
  email_type: { type: 'string', description: 'e.g. "personal" or "generic".' },
  source_campaign_ids: { type: 'array', items: { type: 'number' }, description: 'Only leads that came from these campaigns.' },
  source_clients: { type: 'array', items: { type: 'string' }, description: 'Only leads sourced from campaigns of these clients (substring).' },
  synced_since: { type: 'string', description: 'ISO date — only leads from campaigns created on/after this date.' },
  exclude_campaign_ids: { type: 'array', items: { type: 'number' }, description: 'Drop leads already in these campaigns.' },
  exclude_clients: { type: 'array', items: { type: 'string' }, description: 'Drop leads already touched by these clients (substring).' },
  exclude_contacted: { type: 'boolean', description: `Drop leads already worked in any sequence (status in ${CONTACTED_STATUSES.join('/')}).` },
  exclude_replied: { type: 'boolean', description: 'Drop leads that have a reply category assigned anywhere.' },
  exclude_unsubscribed: { type: 'boolean', description: 'Default true.' },
  require_geo: { type: 'boolean', description: 'Only leads with a resolved state.' },
  require_zip: { type: 'boolean', description: 'Only leads with a resolved ZIP.' },
  require_name: { type: 'boolean', description: 'Only leads with a first name (needed for personalised copy).' },
};

const TOOLS = [
  {
    name: 'vault_stats',
    description: 'What is in the local lead vault: totals, verticals, geo coverage, synced campaigns, recent exports.',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'taxonomy',
    description: 'List the canonical vertical slugs the vault sorts into, with lead counts currently held for each.',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'list_campaigns',
    description: 'List campaigns from Smartlead (source="smartlead", the onboarding feed) or from the vault (source="vault", already synced). Use this to pick what to sync.',
    inputSchema: {
      type: 'object',
      properties: {
        source: { type: 'string', enum: ['smartlead', 'vault'], description: 'Default "smartlead".' },
        days: { type: 'number', description: 'Only campaigns created in the last N days. Default 30 for smartlead.' },
        statuses: { type: 'array', items: { type: 'string' }, description: 'ACTIVE / PAUSED / DRAFTED / COMPLETED / STOPPED.' },
        client_contains: { type: 'string' },
        name_contains: { type: 'string' },
        vertical: { type: 'string' },
        limit: { type: 'number', description: 'Default 50.' },
      },
    },
  },
  {
    name: 'sync_campaigns',
    description: 'Pull leads from recently onboarded Smartlead campaigns into the vault, classifying each lead by vertical and geo. Resumable: call again with the same filter to continue where it stopped.',
    inputSchema: {
      type: 'object',
      properties: {
        campaign_ids: { type: 'array', items: { type: 'number' }, description: 'Explicit campaigns to sync (overrides the other filters).' },
        days: { type: 'number', description: 'Campaigns created in the last N days. Default 14.' },
        statuses: { type: 'array', items: { type: 'string' } },
        client_contains: { type: 'string' },
        name_contains: { type: 'string' },
        max_campaigns: { type: 'number', description: 'Default 10. Each campaign costs 1 API call per 100 leads.' },
        max_leads_per_campaign: { type: 'number', description: 'Default 1000.' },
        resume: { type: 'boolean', description: 'Continue from the stored offset instead of restarting at 0. Default true.' },
      },
    },
  },
  {
    name: 'browse_verticals',
    description: 'Vertical rollup of vault leads, optionally narrowed by geo — "what verticals do I have inventory in, and how much".',
    inputSchema: {
      type: 'object',
      properties: { ...FILTER_PROPS, min_leads: { type: 'number' }, limit: { type: 'number' } },
    },
  },
  {
    name: 'browse_geos',
    description: 'Geographic rollup of vault leads by state, city or zip — optionally narrowed to specific verticals.',
    inputSchema: {
      type: 'object',
      properties: {
        ...FILTER_PROPS,
        level: { type: 'string', enum: ['state', 'city', 'zip'], description: 'Default "state".' },
        limit: { type: 'number', description: 'Default 40.' },
      },
    },
  },
  {
    name: 'search_leads',
    description: 'Count and preview vault leads matching a vertical + geo filter. Run this before export_leads — it uses the identical filter logic, so the count you see is the count that would be exported.',
    inputSchema: {
      type: 'object',
      properties: {
        ...FILTER_PROPS,
        limit: { type: 'number', description: 'Preview rows to return. Default 15.' },
        offset: { type: 'number' },
        order: { type: 'string', enum: ['state', 'vertical', 'recent', 'id'] },
      },
    },
  },
  {
    name: 'export_leads',
    description: 'Export matching vault leads to a CSV file and/or push them into another Smartlead campaign. DRY RUN BY DEFAULT — it reports what would happen and writes nothing to Smartlead until dry_run is set to false.',
    inputSchema: {
      type: 'object',
      properties: {
        ...FILTER_PROPS,
        target_campaign_id: { type: 'number', description: 'Smartlead campaign to add the leads to.' },
        csv_path: { type: 'string', description: 'Write matching leads to this CSV path (absolute, or relative to the vault data dir).' },
        limit: { type: 'number', description: 'Max leads to export. Default 500.' },
        dry_run: { type: 'boolean', description: 'Default TRUE. Set false to actually upload to Smartlead.' },
        verify_target_live: { type: 'boolean', description: 'Fetch the target campaign\'s current leads to dedupe against. Default true.' },
        max_verify_leads: { type: 'number', description: 'Cap on the live dedupe fetch. Default 5000.' },
        exclude_target_client: { type: 'boolean', description: 'Also drop leads already touched by any campaign of the target\'s client. Default true — stops the same business hearing from one client twice.' },
        ignore_duplicate_leads_in_other_campaign: { type: 'boolean', description: 'Passed through to Smartlead\'s add-leads settings. Default false.' },
      },
    },
  },
  {
    name: 'set_campaign_vertical',
    description: 'Override the auto-detected vertical for a campaign (sticky across re-syncs), then optionally reclassify its leads that fell back to the campaign vertical.',
    inputSchema: {
      type: 'object',
      properties: {
        campaign_id: { type: 'number' },
        vertical: { type: 'string', description: 'A taxonomy slug, or "unclassified" to clear.' },
        reclassify_leads: { type: 'boolean', description: 'Default true.' },
      },
      required: ['campaign_id', 'vertical'],
    },
  },
  {
    name: 'reclassify_vault',
    description: 'Re-run vertical + geo classification over every stored lead using the current taxonomy. Use after editing classify.js.',
    inputSchema: { type: 'object', properties: { dry_run: { type: 'boolean', description: 'Default false.' } } },
  },
];

// ---------------------------------------------------------------- handlers

const handlers = {
  async vault_stats() {
    refreshCampaignCounts(db);
    const g = db.prepare(`
      SELECT COUNT(*) AS leads,
             SUM(CASE WHEN state IS NOT NULL THEN 1 ELSE 0 END) AS with_state,
             SUM(CASE WHEN zip   IS NOT NULL THEN 1 ELSE 0 END) AS with_zip,
             SUM(CASE WHEN vertical = 'unclassified' THEN 1 ELSE 0 END) AS unclassified,
             SUM(is_unsubscribed) AS unsubscribed
      FROM leads`).all()[0];
    const camps = db.prepare('SELECT COUNT(*) AS n, MIN(created_at) AS oldest, MAX(created_at) AS newest FROM campaigns').all()[0];
    const links = db.prepare('SELECT COUNT(*) AS n FROM campaign_leads').all()[0].n;
    const topV = rollup(db, {}, 'vertical').slice(0, 12);
    const topS = rollup(db, {}, 'state').slice(0, 12);
    const clients = db.prepare('SELECT client_base, COUNT(*) AS campaigns FROM campaigns GROUP BY client_base ORDER BY campaigns DESC LIMIT 10').all();
    const exps = db.prepare('SELECT created_at, target_campaign_name, matched, uploaded, dry_run FROM exports ORDER BY id DESC LIMIT 5').all();

    return text([
      `# Lead vault`,
      `db: ${DB_PATH}`,
      `api key source: ${KEY_SOURCE}`,
      ``,
      `leads: ${g.leads ?? 0}  |  with state: ${g.with_state ?? 0}  |  with zip: ${g.with_zip ?? 0}  |  unclassified: ${g.unclassified ?? 0}  |  unsubscribed: ${g.unsubscribed ?? 0}`,
      `campaigns synced: ${camps.n}  |  campaign-lead links: ${links}`,
      `campaign created range: ${(camps.oldest || '?').slice(0, 10)} → ${(camps.newest || '?').slice(0, 10)}`,
      ``,
      `## Top verticals`,
      table(topV, [{ key: 'key', label: 'vertical' }, { key: 'leads' }, { label: 'label', get: (r) => verticalLabel(r.key) }]),
      ``,
      `## Top states`,
      table(topS, [{ key: 'key', label: 'state' }, { key: 'leads' }]),
      ``,
      `## Clients in vault`,
      table(clients, [{ key: 'client_base', label: 'client' }, { key: 'campaigns' }]),
      ``,
      `## Recent exports`,
      table(exps, [{ key: 'created_at', label: 'when' }, { key: 'target_campaign_name', label: 'target' },
        { key: 'matched' }, { key: 'uploaded' }, { label: 'dry_run', get: (r) => (r.dry_run ? 'yes' : 'no') }]),
    ].join('\n'));
  },

  async taxonomy() {
    const counts = new Map(rollup(db, {}, 'vertical').map((r) => [r.key, r.leads]));
    const rows = [...VERTICALS, UNKNOWN].map((v) => ({
      slug: v.slug, label: v.label ?? verticalLabel(v.slug), leads: counts.get(v.slug) ?? 0,
    }));
    return text(`# Vertical taxonomy (${rows.length} slugs)\n\n`
      + table(rows, [{ key: 'slug' }, { key: 'leads' }, { key: 'label' }]));
  },

  async list_campaigns(a = {}) {
    const limit = a.limit ?? 50;
    if ((a.source ?? 'smartlead') === 'vault') {
      const w = [];
      const p = [];
      if (a.days) { w.push('created_at >= ?'); p.push(sinceIso(a.days)); }
      if (a.statuses?.length) { w.push(`status IN (${a.statuses.map(() => '?').join(',')})`); p.push(...a.statuses.map((s) => s.toUpperCase())); }
      if (a.client_contains) { w.push('lower(client_base) LIKE ?'); p.push(`%${a.client_contains.toLowerCase()}%`); }
      if (a.name_contains) { w.push('lower(name) LIKE ?'); p.push(`%${a.name_contains.toLowerCase()}%`); }
      if (a.vertical) { w.push('vertical = ?'); p.push(a.vertical); }
      refreshCampaignCounts(db);
      const rows = db.prepare(`SELECT * FROM campaigns ${w.length ? 'WHERE ' + w.join(' AND ') : ''}
        ORDER BY created_at DESC LIMIT ?`).all(...p, limit);
      return text(`# Vault campaigns (${rows.length})\n\n` + table(rows, [
        { key: 'id' }, { label: 'created', get: (r) => (r.created_at || '').slice(0, 10) },
        { key: 'status' }, { key: 'vertical' },
        { label: 'stored/total', get: (r) => `${r.leads_stored}/${r.total_leads ?? '?'}` },
        { key: 'client_base', label: 'client' }, { key: 'vertical_raw', label: 'name tail' },
      ]));
    }

    const rows = filterCampaignList(await allCampaigns(), { days: a.days ?? 30, ...a });
    const shown = rows.slice(0, limit);
    const stored = new Set(db.prepare('SELECT id FROM campaigns').all().map((r) => r.id));
    return text([
      `# Smartlead campaigns — ${rows.length} match${rows.length === 1 ? '' : 'es'}${a.days === undefined ? ' (last 30 days)' : a.days ? ` (last ${a.days} days)` : ''}, showing ${shown.length}`,
      ``,
      table(shown, [
        { key: 'id' }, { label: 'created', get: (r) => (r.createdAt || '').slice(0, 10) },
        { key: 'status' }, { key: 'vertical' },
        { label: 'synced', get: (r) => (stored.has(r.id) ? 'yes' : '') },
        { key: 'clientBase', label: 'client' }, { key: 'verticalRaw', label: 'name tail' },
      ]),
      ``,
      `Sync these with: sync_campaigns { campaign_ids: [...] }  or  sync_campaigns { days: N }`,
    ].join('\n'));
  },

  async sync_campaigns(a = {}) {
    const maxCampaigns = a.max_campaigns ?? 10;
    const maxLeads = a.max_leads_per_campaign ?? 1000;
    const resume = a.resume !== false;

    const matched = filterCampaignList(await allCampaigns(), {
      days: a.campaign_ids?.length ? undefined : (a.days ?? 14),
      statuses: a.statuses, client_contains: a.client_contains,
      name_contains: a.name_contains, campaign_ids: a.campaign_ids,
    });
    if (!matched.length) return text('No campaigns matched that filter — nothing to sync.');

    const picked = matched.slice(0, maxCampaigns);
    const reports = [];
    const startCalls = sl.calls;
    for (const meta of picked) {
      try {
        reports.push(await syncOneCampaign(meta, { maxLeads, resume }));
      } catch (err) {
        reports.push({ id: meta.id, name: meta.name, client: meta.clientBase, vertical: meta.vertical,
          status: meta.status, created: (meta.createdAt || '').slice(0, 10),
          total_in_smartlead: null, pulled: 0, new_leads: 0, offset: null, remaining: null,
          error: redact(err.message, API_KEY) });
      }
    }
    refreshCampaignCounts(db);

    const totals = reports.reduce((t, r) => ({
      pulled: t.pulled + (r.pulled || 0), fresh: t.fresh + (r.new_leads || 0),
      remaining: t.remaining + (r.remaining || 0),
    }), { pulled: 0, fresh: 0, remaining: 0 });

    return text([
      `# Synced ${picked.length} of ${matched.length} matching campaigns`,
      `${totals.pulled} leads pulled (${totals.fresh} new to the vault), ${sl.calls - startCalls} API calls.`,
      totals.remaining ? `${totals.remaining} leads still unsynced in these campaigns — call sync_campaigns again with the same filter to continue.` : '',
      matched.length > picked.length ? `${matched.length - picked.length} campaigns not touched (max_campaigns=${maxCampaigns}).` : '',
      ``,
      table(reports, [
        { key: 'id' }, { key: 'created' }, { key: 'status' }, { key: 'vertical' },
        { key: 'pulled' }, { key: 'new_leads', label: 'new' },
        { label: 'total', get: (r) => r.total_in_smartlead ?? '?' },
        { key: 'remaining' }, { key: 'client' }, { key: 'error' },
      ]),
    ].filter(Boolean).join('\n'));
  },

  async browse_verticals(a = {}) {
    const rows = rollup(db, a, 'vertical')
      .filter((r) => (a.min_leads ? r.leads >= a.min_leads : true))
      .slice(0, a.limit ?? 40);
    const total = rows.reduce((n, r) => n + r.leads, 0);
    return text([
      `# Verticals in vault — ${rows.length} groups, ${total} leads matching the filter`,
      ``,
      table(rows, [
        { key: 'key', label: 'vertical' }, { key: 'leads' },
        { label: 'with geo', get: (r) => r.with_geo },
        { label: 'label', get: (r) => verticalLabel(r.key) },
      ]),
    ].join('\n'));
  },

  async browse_geos(a = {}) {
    const level = a.level ?? 'state';
    const rows = rollup(db, a, level).slice(0, a.limit ?? 40);
    const total = rows.reduce((n, r) => n + r.leads, 0);
    return text([
      `# Geo rollup by ${level} — ${rows.length} groups, ${total} leads matching the filter`,
      ``,
      table(rows, [{ key: 'key', label: level }, { key: 'leads' }]),
    ].join('\n'));
  },

  async search_leads(a = {}) {
    const limit = a.limit ?? 15;
    const n = countLeads(db, a);
    const rows = selectLeads(db, a, { limit, offset: a.offset ?? 0, order: a.order });
    const byV = rollup(db, a, 'vertical').slice(0, 8);
    const byS = rollup(db, a, 'state').slice(0, 8);
    return text([
      `# ${n} leads match`,
      ``,
      `by vertical: ${byV.map((r) => `${r.key}=${r.leads}`).join(', ') || '(none)'}`,
      `by state:    ${byS.map((r) => `${r.key ?? '(none)'}=${r.leads}`).join(', ') || '(none)'}`,
      ``,
      `## Preview (${rows.length} of ${n})`,
      table(rows, [
        { key: 'email' }, { key: 'company_name', label: 'company' },
        { key: 'city' }, { key: 'state' }, { key: 'zip' },
        { key: 'vertical' }, { key: 'industry_raw', label: 'industry' },
      ]),
      ``,
      `Export these with export_leads using the same filter (dry_run defaults to true).`,
    ].join('\n'));
  },

  async export_leads(a = {}) {
    const dryRun = a.dry_run !== false;
    const limit = a.limit ?? 500;
    const filter = { ...a };
    delete filter.target_campaign_id; delete filter.csv_path; delete filter.limit;
    delete filter.dry_run; delete filter.verify_target_live; delete filter.max_verify_leads;
    delete filter.exclude_target_client; delete filter.ignore_duplicate_leads_in_other_campaign;

    let target = null;
    const notes = [];

    if (a.target_campaign_id) {
      const all = await allCampaigns();
      const raw = all.find((c) => Number(c.id) === Number(a.target_campaign_id));
      if (!raw) return text(`Campaign ${a.target_campaign_id} not found on this Smartlead account.`);
      target = campaignMeta(raw);
      upsertCampaign(db, target);

      // Never send a lead the target already holds.
      filter.exclude_campaign_ids = [...(filter.exclude_campaign_ids || []), target.id];
      if (a.exclude_target_client !== false) {
        filter.exclude_clients = [...(filter.exclude_clients || []), target.clientBase];
        notes.push(`Excluding leads already touched by "${target.clientBase}" (exclude_target_client).`);
      }

      if (a.verify_target_live !== false) {
        const cap = a.max_verify_leads ?? 5000;
        let seen = 0;
        for await (const page of sl.iterateLeads(target.id, { startOffset: 0, max: cap })) {
          for (const r of page.rows) {
            const lead = r.lead || {};
            if (!lead.email) continue;
            const cls = classifyLead(lead, target.vertical);
            upsertLead(db, {
              id: lead.id, email: String(lead.email).trim(),
              firstName: lead.first_name, lastName: lead.last_name, companyName: lead.company_name,
              website: lead.website, companyUrl: lead.company_url, phone: lead.phone_number,
              linkedin: lead.linkedin_profile, locationRaw: cls.locationRaw,
              street: cls.street, city: cls.city, state: cls.state, zip: cls.zip,
              industryRaw: cls.industryRaw, vertical: cls.vertical, verticalSource: cls.verticalSource,
              leadType: (lead.custom_fields || {}).type,
              emailType: (lead.custom_fields || {}).emailType,
              source: (lead.custom_fields || {}).source,
              isUnsubscribed: lead.is_unsubscribed ? 1 : 0,
              customFields: JSON.stringify(lead.custom_fields || {}), seenAt: nowIso(),
            });
            linkCampaignLead(db, target.id, lead.id, r.status, r.lead_category_id, r.created_at);
            seen++;
          }
          if (page.total && page.total > cap) {
            notes.push(`Target holds ${page.total} leads; live dedupe check capped at ${cap}. Raise max_verify_leads for a complete check.`);
            break;
          }
        }
        notes.push(`Verified ${seen} existing leads in the target campaign for dedupe.`);
      }
    }

    const matched = countLeads(db, filter);
    const rows = selectLeads(db, filter, { limit, order: a.order ?? 'state' });

    let csvPath = null;
    if (a.csv_path) {
      csvPath = path.isAbsolute(a.csv_path) ? a.csv_path : path.join(path.dirname(DB_PATH), a.csv_path);
      if (!dryRun) {
        fs.mkdirSync(path.dirname(csvPath), { recursive: true });
        fs.writeFileSync(csvPath, toCsv(rows), 'utf8');
      }
    }

    let uploaded = 0;
    const batchResults = [];
    if (target && !dryRun && rows.length) {
      for (const batch of chunk(rows, 100)) {
        try {
          const res = await sl.addLeads(target.id, batch.map(toSmartleadLead), {
            ignore_duplicate_leads_in_other_campaign: a.ignore_duplicate_leads_in_other_campaign === true,
          });
          uploaded += res?.upload_count ?? batch.length;
          batchResults.push({ size: batch.length, upload_count: res?.upload_count ?? null,
            already_added: res?.already_added_to_campaign ?? null,
            blocked: res?.total_leads_blocked ?? null, error: null });
          // Only record membership for batches Smartlead actually accepted, so a
          // failed batch stays eligible for a retry instead of being deduped out.
          for (const r of batch) {
            linkCampaignLead(db, target.id, r.id, 'PENDING_VAULT_EXPORT', null, nowIso());
          }
        } catch (err) {
          batchResults.push({ size: batch.length, upload_count: 0, already_added: null, error: redact(err.message, API_KEY) });
        }
      }
    }

    recordExport(db, {
      targetCampaignId: target?.id ?? null, targetCampaignName: target?.name ?? null,
      filter, matched, uploaded, skipped: Math.max(0, matched - rows.length),
      dryRun: dryRun ? 1 : 0, csvPath, notes: notes.join(' '),
    });

    const byV = rollup(db, filter, 'vertical').slice(0, 8);
    const byS = rollup(db, filter, 'state').slice(0, 8);

    return text([
      dryRun ? `# DRY RUN — nothing was written` : `# EXPORT EXECUTED`,
      ``,
      `matched:  ${matched} leads`,
      `selected: ${rows.length} (limit ${limit})`,
      target ? `target:   ${target.id} — ${target.name} [${target.status}]` : `target:   (no Smartlead campaign given)`,
      csvPath ? `csv:      ${csvPath}${dryRun ? ' (would be written)' : ' (written)'}` : '',
      target ? `upload:   ${dryRun ? 'would push in ' + chunk(rows, 100).length + ' batch(es) of ≤100' : uploaded + ' leads accepted by Smartlead'}` : '',
      ``,
      `by vertical: ${byV.map((r) => `${r.key}=${r.leads}`).join(', ') || '(none)'}`,
      `by state:    ${byS.map((r) => `${r.key ?? '(none)'}=${r.leads}`).join(', ') || '(none)'}`,
      notes.length ? `\n${notes.map((n) => `- ${n}`).join('\n')}` : '',
      batchResults.length ? `\n## Batches\n${table(batchResults, [{ key: 'size' }, { key: 'upload_count' }, { key: 'already_added' }, { key: 'error' }])}` : '',
      ``,
      `## Sample of what ${dryRun ? 'would go' : 'went'} out`,
      table(rows.slice(0, 10), [
        { key: 'email' }, { key: 'company_name', label: 'company' }, { key: 'city' },
        { key: 'state' }, { key: 'zip' }, { key: 'vertical' },
      ]),
      dryRun && (target || csvPath) ? `\nRe-run with dry_run: false to ${[csvPath && 'write the CSV', target && 'push to Smartlead'].filter(Boolean).join(' and ')}.` : '',
    ].filter(Boolean).join('\n'));
  },

  async set_campaign_vertical(a) {
    if (!isKnownVertical(a.vertical)) {
      return text(`"${a.vertical}" is not a taxonomy slug. Run the taxonomy tool for valid values.`);
    }
    const c = db.prepare('SELECT * FROM campaigns WHERE id = ?').all(a.campaign_id)[0];
    if (!c) return text(`Campaign ${a.campaign_id} is not in the vault — sync it first.`);
    db.prepare('UPDATE campaigns SET vertical = ?, vertical_override = ? WHERE id = ?')
      .run(a.vertical, a.vertical, a.campaign_id);
    let moved = 0;
    if (a.reclassify_leads !== false) {
      const r = db.prepare(`
        UPDATE leads SET vertical = ?
        WHERE vertical_source = 'campaign'
          AND id IN (SELECT lead_id FROM campaign_leads WHERE campaign_id = ?)`).run(a.vertical, a.campaign_id);
      moved = Number(r.changes ?? 0);
    }
    return text(`Campaign ${a.campaign_id} ("${c.name}") vertical set to ${a.vertical} (${verticalLabel(a.vertical)}). `
      + `${moved} leads that inherited the campaign vertical were moved. The override survives future syncs.`);
  },

  async reclassify_vault(a = {}) {
    const dryRun = a.dry_run === true;

    // Campaign name parsing feeds client attribution (which dedupe relies on),
    // so refresh it from the stored names before touching leads.
    let campChanged = 0;
    const campUpd = db.prepare('UPDATE campaigns SET client=?, client_base=?, vertical_raw=?, vertical=COALESCE(vertical_override, ?) WHERE id=?');
    for (const c of db.prepare('SELECT id, name, client, client_base, vertical_raw, vertical, vertical_override FROM campaigns').all()) {
      const { client, clientBase, verticalRaw } = parseCampaignName(c.name);
      const vertical = classifyText(verticalRaw) || classifyText(c.name) || UNKNOWN.slug;
      if (clientBase !== c.client_base || verticalRaw !== c.vertical_raw
          || (c.vertical_override ?? vertical) !== c.vertical) {
        campChanged++;
        if (!dryRun) campUpd.run(client, clientBase, verticalRaw, vertical, c.id);
      }
    }

    const campVert = new Map(db.prepare('SELECT id, COALESCE(vertical_override, vertical) AS vertical FROM campaigns').all().map((r) => [r.id, r.vertical]));
    const leadCamp = new Map();
    for (const r of db.prepare('SELECT lead_id, campaign_id FROM campaign_leads').all()) {
      if (!leadCamp.has(r.lead_id)) leadCamp.set(r.lead_id, r.campaign_id);
    }
    const rows = db.prepare('SELECT id, company_name, location_raw, custom_fields, vertical, city, state, zip FROM leads').all();
    let changedVert = 0, changedGeo = 0;
    const upd = db.prepare('UPDATE leads SET vertical=?, vertical_source=?, industry_raw=?, street=?, city=?, state=?, zip=? WHERE id=?');
    for (const r of rows) {
      let cf = {};
      try { cf = JSON.parse(r.custom_fields || '{}'); } catch { /* keep {} */ }
      const cls = classifyLead(
        { company_name: r.company_name, location: r.location_raw, custom_fields: cf },
        campVert.get(leadCamp.get(r.id)) ?? UNKNOWN.slug,
      );
      if (cls.vertical !== r.vertical) changedVert++;
      if (cls.state !== r.state || cls.city !== r.city || cls.zip !== r.zip) changedGeo++;
      if (!dryRun) {
        upd.run(cls.vertical, cls.verticalSource, cls.industryRaw ?? null,
          cls.street ?? null, cls.city ?? null, cls.state ?? null, cls.zip ?? null, r.id);
      }
    }
    return text(`${dryRun ? 'Would reclassify' : 'Reclassified'} ${rows.length} leads: `
      + `${changedVert} vertical changes, ${changedGeo} geo changes. `
      + `${campChanged} campaign name/client re-parses.`);
  },
};

// ---------------------------------------------------------------- wiring

const server = new Server(
  { name: 'lead-vault', version: '1.0.0' },
  { capabilities: { tools: {} } },
);

server.setRequestHandler(ListToolsRequestSchema, async () => ({ tools: TOOLS }));

server.setRequestHandler(CallToolRequestSchema, async (req) => {
  const fn = handlers[req.params.name];
  if (!fn) return { content: [{ type: 'text', text: `Unknown tool: ${req.params.name}` }], isError: true };
  try {
    return await fn(req.params.arguments ?? {});
  } catch (err) {
    log('tool error', req.params.name, err);
    return {
      content: [{ type: 'text', text: `${req.params.name} failed: ${redact(err.message, API_KEY)}` }],
      isError: true,
    };
  }
});

const transport = new StdioServerTransport();
await server.connect(transport);
log(`ready — db ${DB_PATH}, key from ${KEY_SOURCE}`);
