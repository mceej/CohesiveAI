import { DatabaseSync } from 'node:sqlite';
import { DB_PATH, ensureDataDir } from './config.js';

const SCHEMA = `
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;

CREATE TABLE IF NOT EXISTS campaigns (
  id              INTEGER PRIMARY KEY,
  name            TEXT NOT NULL,
  client          TEXT,
  client_base     TEXT,
  vertical_raw    TEXT,
  vertical        TEXT,
  vertical_override TEXT,
  status          TEXT,
  created_at      TEXT,
  updated_at      TEXT,
  total_leads     INTEGER,
  leads_stored    INTEGER DEFAULT 0,
  sync_offset     INTEGER DEFAULT 0,
  synced_at       TEXT
);
CREATE INDEX IF NOT EXISTS campaigns_created  ON campaigns(created_at);
CREATE INDEX IF NOT EXISTS campaigns_client   ON campaigns(client_base);
CREATE INDEX IF NOT EXISTS campaigns_vertical ON campaigns(vertical);

CREATE TABLE IF NOT EXISTS leads (
  id              INTEGER PRIMARY KEY,
  email           TEXT NOT NULL COLLATE NOCASE UNIQUE,
  first_name      TEXT,
  last_name       TEXT,
  company_name    TEXT,
  website         TEXT,
  company_url     TEXT,
  phone           TEXT,
  linkedin        TEXT,
  location_raw    TEXT,
  street          TEXT,
  city            TEXT,
  state           TEXT,
  zip             TEXT,
  industry_raw    TEXT,
  vertical        TEXT,
  vertical_source TEXT,
  lead_type       TEXT,
  email_type      TEXT,
  source          TEXT,
  is_unsubscribed INTEGER DEFAULT 0,
  custom_fields   TEXT,
  first_seen_at   TEXT,
  last_seen_at    TEXT
);
CREATE INDEX IF NOT EXISTS leads_vertical  ON leads(vertical);
CREATE INDEX IF NOT EXISTS leads_state     ON leads(state);
CREATE INDEX IF NOT EXISTS leads_zip       ON leads(zip);
CREATE INDEX IF NOT EXISTS leads_city_low  ON leads(lower(city));
CREATE INDEX IF NOT EXISTS leads_vert_state ON leads(vertical, state);

CREATE TABLE IF NOT EXISTS campaign_leads (
  campaign_id      INTEGER NOT NULL,
  lead_id          INTEGER NOT NULL,
  status           TEXT,
  lead_category_id INTEGER,
  added_at         TEXT,
  PRIMARY KEY (campaign_id, lead_id)
);
CREATE INDEX IF NOT EXISTS cl_lead ON campaign_leads(lead_id);

CREATE TABLE IF NOT EXISTS exports (
  id                   INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at           TEXT,
  target_campaign_id   INTEGER,
  target_campaign_name TEXT,
  filter_json          TEXT,
  matched              INTEGER,
  uploaded             INTEGER,
  skipped              INTEGER,
  dry_run              INTEGER,
  csv_path             TEXT,
  notes                TEXT
);

CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT);
`;

/** node:sqlite only binds null/number/bigint/string/Uint8Array. */
function bindable(v) {
  if (v === undefined || v === null) return null;
  if (typeof v === 'boolean') return v ? 1 : 0;
  if (typeof v === 'number' || typeof v === 'bigint' || typeof v === 'string') return v;
  return JSON.stringify(v);
}

export function openDb() {
  ensureDataDir();
  const db = new DatabaseSync(DB_PATH);
  db.exec(SCHEMA);
  return db;
}

export function nowIso() {
  return new Date().toISOString();
}

export function upsertCampaign(db, c) {
  db.prepare(`
    INSERT INTO campaigns (id, name, client, client_base, vertical_raw, vertical, status,
                           created_at, updated_at, total_leads)
    VALUES (?,?,?,?,?,?,?,?,?,?)
    ON CONFLICT(id) DO UPDATE SET
      name=excluded.name, client=excluded.client, client_base=excluded.client_base,
      vertical_raw=excluded.vertical_raw,
      vertical=COALESCE(campaigns.vertical_override, excluded.vertical),
      status=excluded.status, updated_at=excluded.updated_at,
      total_leads=COALESCE(excluded.total_leads, campaigns.total_leads)
  `).run(
    bindable(c.id), bindable(c.name), bindable(c.client), bindable(c.clientBase),
    bindable(c.verticalRaw), bindable(c.vertical), bindable(c.status),
    bindable(c.createdAt), bindable(c.updatedAt), bindable(c.totalLeads),
  );
}

export function upsertLead(db, l) {
  db.prepare(`
    INSERT INTO leads (id, email, first_name, last_name, company_name, website, company_url,
                       phone, linkedin, location_raw, street, city, state, zip,
                       industry_raw, vertical, vertical_source, lead_type, email_type, source,
                       is_unsubscribed, custom_fields, first_seen_at, last_seen_at)
    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
    ON CONFLICT(id) DO UPDATE SET
      email=excluded.email, first_name=excluded.first_name, last_name=excluded.last_name,
      company_name=excluded.company_name, website=excluded.website, company_url=excluded.company_url,
      phone=excluded.phone, linkedin=excluded.linkedin, location_raw=excluded.location_raw,
      street=excluded.street, city=excluded.city, state=excluded.state, zip=excluded.zip,
      industry_raw=COALESCE(excluded.industry_raw, leads.industry_raw),
      vertical=excluded.vertical, vertical_source=excluded.vertical_source,
      lead_type=excluded.lead_type, email_type=excluded.email_type, source=excluded.source,
      is_unsubscribed=MAX(excluded.is_unsubscribed, leads.is_unsubscribed),
      custom_fields=excluded.custom_fields, last_seen_at=excluded.last_seen_at
  `).run(
    bindable(l.id), bindable(l.email), bindable(l.firstName), bindable(l.lastName),
    bindable(l.companyName), bindable(l.website), bindable(l.companyUrl),
    bindable(l.phone), bindable(l.linkedin), bindable(l.locationRaw),
    bindable(l.street), bindable(l.city), bindable(l.state), bindable(l.zip),
    bindable(l.industryRaw), bindable(l.vertical), bindable(l.verticalSource),
    bindable(l.leadType), bindable(l.emailType), bindable(l.source),
    bindable(l.isUnsubscribed), bindable(l.customFields),
    bindable(l.seenAt), bindable(l.seenAt),
  );
}

export function linkCampaignLead(db, campaignId, leadId, status, categoryId, addedAt) {
  db.prepare(`
    INSERT INTO campaign_leads (campaign_id, lead_id, status, lead_category_id, added_at)
    VALUES (?,?,?,?,?)
    ON CONFLICT(campaign_id, lead_id) DO UPDATE SET
      status=excluded.status,
      lead_category_id=COALESCE(excluded.lead_category_id, campaign_leads.lead_category_id)
  `).run(bindable(campaignId), bindable(leadId), bindable(status), bindable(categoryId), bindable(addedAt));
}

/** Statuses that mean "this lead has already been worked in a sequence". */
export const CONTACTED_STATUSES = ['STARTED', 'INPROGRESS', 'COMPLETED', 'PAUSED', 'STOPPED', 'BLOCKED'];

/**
 * Turn a filter object into a WHERE clause + params, shared by search and export
 * so a dry-run export and a search can never disagree about what matches.
 */
export function buildFilter(f = {}) {
  const w = [];
  const p = [];
  const inList = (col, vals, transform = (x) => x) => {
    const arr = (vals || []).filter((v) => v !== null && v !== undefined && String(v).trim() !== '');
    if (!arr.length) return;
    w.push(`${col} IN (${arr.map(() => '?').join(',')})`);
    p.push(...arr.map((v) => transform(String(v).trim())));
  };

  inList('l.vertical', f.verticals);
  inList('l.state', f.states, (v) => v.toUpperCase());
  inList('lower(l.city)', f.cities, (v) => v.toLowerCase());
  inList('l.zip', f.zips, (v) => v.padStart(5, '0').slice(0, 5));

  if (f.industry_contains) {
    w.push('(l.industry_raw LIKE ? OR l.company_name LIKE ?)');
    p.push(`%${f.industry_contains}%`, `%${f.industry_contains}%`);
  }
  if (f.email_type) { w.push('l.email_type = ?'); p.push(f.email_type); }
  if (f.exclude_unsubscribed !== false) w.push('l.is_unsubscribed = 0');
  if (f.require_geo) w.push('l.state IS NOT NULL');
  if (f.require_zip) w.push('l.zip IS NOT NULL');
  if (f.require_name) w.push("(l.first_name IS NOT NULL AND trim(l.first_name) <> '')");

  // Source scoping: which campaigns/clients the lead may come FROM.
  const srcIds = (f.source_campaign_ids || []).map(Number).filter(Number.isFinite);
  if (srcIds.length) {
    w.push(`EXISTS (SELECT 1 FROM campaign_leads cl WHERE cl.lead_id = l.id
              AND cl.campaign_id IN (${srcIds.map(() => '?').join(',')}))`);
    p.push(...srcIds);
  }
  const srcClients = (f.source_clients || []).filter(Boolean);
  if (srcClients.length) {
    w.push(`EXISTS (SELECT 1 FROM campaign_leads cl JOIN campaigns c ON c.id = cl.campaign_id
              WHERE cl.lead_id = l.id AND (${srcClients.map(() => 'lower(c.client_base) LIKE ?').join(' OR ')}))`);
    p.push(...srcClients.map((c) => `%${String(c).toLowerCase()}%`));
  }
  if (f.synced_since) {
    w.push(`EXISTS (SELECT 1 FROM campaign_leads cl JOIN campaigns c ON c.id = cl.campaign_id
              WHERE cl.lead_id = l.id AND c.created_at >= ?)`);
    p.push(f.synced_since);
  }

  // Exclusions.
  const exIds = (f.exclude_campaign_ids || []).map(Number).filter(Number.isFinite);
  if (exIds.length) {
    w.push(`NOT EXISTS (SELECT 1 FROM campaign_leads cl WHERE cl.lead_id = l.id
              AND cl.campaign_id IN (${exIds.map(() => '?').join(',')}))`);
    p.push(...exIds);
  }
  const exClients = (f.exclude_clients || []).filter(Boolean);
  if (exClients.length) {
    w.push(`NOT EXISTS (SELECT 1 FROM campaign_leads cl JOIN campaigns c ON c.id = cl.campaign_id
              WHERE cl.lead_id = l.id AND (${exClients.map(() => 'lower(c.client_base) LIKE ?').join(' OR ')}))`);
    p.push(...exClients.map((c) => `%${String(c).toLowerCase()}%`));
  }
  if (f.exclude_contacted) {
    w.push(`NOT EXISTS (SELECT 1 FROM campaign_leads cl WHERE cl.lead_id = l.id
              AND cl.status IN (${CONTACTED_STATUSES.map(() => '?').join(',')}))`);
    p.push(...CONTACTED_STATUSES);
  }
  if (f.exclude_replied) {
    w.push('NOT EXISTS (SELECT 1 FROM campaign_leads cl WHERE cl.lead_id = l.id AND cl.lead_category_id IS NOT NULL)');
  }

  return { where: w.length ? `WHERE ${w.join('\n  AND ')}` : '', params: p };
}

export function countLeads(db, filter) {
  const { where, params } = buildFilter(filter);
  return db.prepare(`SELECT COUNT(*) AS n FROM leads l ${where}`).all(...params)[0].n;
}

export function selectLeads(db, filter, { limit = 100, offset = 0, order = 'state' } = {}) {
  const { where, params } = buildFilter(filter);
  const orderSql = {
    state: 'l.state, lower(l.city), l.zip, l.id',
    vertical: 'l.vertical, l.state, lower(l.city), l.id',
    recent: 'l.last_seen_at DESC, l.id DESC',
    id: 'l.id',
  }[order] || 'l.state, lower(l.city), l.id';
  return db.prepare(
    `SELECT l.* FROM leads l ${where} ORDER BY ${orderSql} LIMIT ? OFFSET ?`,
  ).all(...params, limit, offset);
}

export function rollup(db, filter, dimension) {
  const { where, params } = buildFilter(filter);
  const dim = {
    vertical: 'l.vertical',
    state: 'l.state',
    city: "COALESCE(l.city,'(unknown)') || ', ' || COALESCE(l.state,'??')",
    zip: 'l.zip',
    industry: 'l.industry_raw',
  }[dimension];
  if (!dim) throw new Error(`unknown dimension: ${dimension}`);
  return db.prepare(`
    SELECT ${dim} AS key, COUNT(*) AS leads,
           SUM(CASE WHEN l.state IS NOT NULL THEN 1 ELSE 0 END) AS with_geo
    FROM leads l ${where}
    GROUP BY ${dim} ORDER BY leads DESC
  `).all(...params);
}

export function recordExport(db, row) {
  db.prepare(`
    INSERT INTO exports (created_at, target_campaign_id, target_campaign_name, filter_json,
                         matched, uploaded, skipped, dry_run, csv_path, notes)
    VALUES (?,?,?,?,?,?,?,?,?,?)
  `).run(
    bindable(nowIso()), bindable(row.targetCampaignId), bindable(row.targetCampaignName),
    bindable(JSON.stringify(row.filter ?? {})), bindable(row.matched), bindable(row.uploaded),
    bindable(row.skipped), bindable(row.dryRun), bindable(row.csvPath), bindable(row.notes),
  );
}

export function refreshCampaignCounts(db) {
  db.exec(`
    UPDATE campaigns SET leads_stored = (
      SELECT COUNT(*) FROM campaign_leads cl WHERE cl.campaign_id = campaigns.id
    )
  `);
}
