import { redact } from './config.js';

const BASE = 'https://server.smartlead.ai/api/v1';

/** Smartlead's public API tolerates ~10 req / 2s. Stay well under it. */
class Throttle {
  constructor(minIntervalMs) {
    this.minIntervalMs = minIntervalMs;
    this.last = 0;
    this.chain = Promise.resolve();
  }
  run(fn) {
    this.chain = this.chain.then(async () => {
      const wait = this.minIntervalMs - (Date.now() - this.last);
      if (wait > 0) await new Promise((r) => setTimeout(r, wait));
      this.last = Date.now();
      return fn();
    }, async () => {
      // A prior rejection must not poison the queue.
      const wait = this.minIntervalMs - (Date.now() - this.last);
      if (wait > 0) await new Promise((r) => setTimeout(r, wait));
      this.last = Date.now();
      return fn();
    });
    return this.chain;
  }
}

export class SmartleadError extends Error {
  constructor(message, status, body) {
    super(message);
    this.status = status;
    this.body = body;
  }
}

export class Smartlead {
  constructor(apiKey, { minIntervalMs = 260, maxRetries = 5 } = {}) {
    this.apiKey = apiKey;
    this.throttle = new Throttle(minIntervalMs);
    this.maxRetries = maxRetries;
    this.calls = 0;
  }

  #url(endpoint, params = {}) {
    const u = new URL(BASE + endpoint);
    u.searchParams.set('api_key', this.apiKey);
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== null) u.searchParams.set(k, String(v));
    }
    return u;
  }

  async request(method, endpoint, { params, body } = {}) {
    const u = this.#url(endpoint, params);
    let lastErr;
    for (let attempt = 0; attempt <= this.maxRetries; attempt++) {
      if (attempt > 0) {
        await new Promise((r) => setTimeout(r, Math.min(500 * 2 ** (attempt - 1), 8000)));
      }
      try {
        const res = await this.throttle.run(() => {
          this.calls++;
          return fetch(u, {
            method,
            headers: body ? { 'content-type': 'application/json' } : undefined,
            body: body ? JSON.stringify(body) : undefined,
          });
        });
        const text = await res.text();
        let json;
        try { json = text ? JSON.parse(text) : null; } catch { json = { raw: text }; }

        if (res.ok) return json;
        if (res.status === 429 || res.status >= 500) {
          lastErr = new SmartleadError(`HTTP ${res.status} on ${method} ${endpoint}`, res.status, json);
          continue; // retryable
        }
        const msg = json?.message || json?.error || text.slice(0, 200);
        throw new SmartleadError(
          redact(`HTTP ${res.status} on ${method} ${endpoint}: ${msg}`, this.apiKey),
          res.status, json,
        );
      } catch (err) {
        if (err instanceof SmartleadError && err.status && err.status < 500 && err.status !== 429) throw err;
        lastErr = err;
      }
    }
    throw lastErr ?? new SmartleadError(`${method} ${endpoint} failed`, 0, null);
  }

  get(endpoint, params) { return this.request('GET', endpoint, { params }); }
  post(endpoint, body, params) { return this.request('POST', endpoint, { body, params }); }

  /** Every campaign on the account (single unpaginated payload, ~3MB / 4.6k rows). */
  listCampaigns() { return this.get('/campaigns'); }

  getCampaign(id) { return this.get(`/campaigns/${id}`); }

  /** One page of campaign leads. Smartlead caps limit at 100 (400s above that). */
  getLeadsPage(campaignId, offset, limit = 100) {
    return this.get(`/campaigns/${campaignId}/leads`, { offset, limit: Math.min(limit, 100) });
  }

  /** Yields {rows, offset, total} pages until `max` leads or the campaign is exhausted. */
  async *iterateLeads(campaignId, { startOffset = 0, max = Infinity, pageSize = 100 } = {}) {
    let offset = startOffset;
    let total = null;
    let pulled = 0;
    while (pulled < max) {
      const want = Math.min(pageSize, max - pulled);
      const page = await this.getLeadsPage(campaignId, offset, want);
      total = page?.total_leads ?? total;
      const rows = page?.data ?? [];
      if (!rows.length) break;
      pulled += rows.length;
      offset += rows.length;
      yield { rows, offset, total };
      if (rows.length < want) break; // short page = end of list
    }
  }

  /** Smartlead accepts max 100 leads per add-leads call. */
  addLeads(campaignId, leadList, settings = {}) {
    return this.post(`/campaigns/${campaignId}/leads`, {
      lead_list: leadList,
      settings: {
        ignore_global_block_list: false,
        ignore_unsubscribe_list: false,
        ignore_duplicate_leads_in_other_campaign: false,
        ...settings,
      },
    });
  }
}
