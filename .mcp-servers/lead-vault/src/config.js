import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const SERVER_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const DATA_DIR = process.env.LEAD_VAULT_DATA_DIR || path.join(SERVER_DIR, 'data');
export const DB_PATH = process.env.LEAD_VAULT_DB || path.join(DATA_DIR, 'leads.db');

// Source of truth for the Smartlead public key, per the project memory note.
const KEY_NOTE = process.env.SMARTLEAD_KEY_NOTE
  || '/Users/johncarlomorre/Desktop/Clode COHAI/memory/reference_smartlead_public_api_key.md';

/**
 * Resolution order:
 *   1. SMARTLEAD_API_KEY env var
 *   2. <server>/.smartlead_key  (gitignored, one line)
 *   3. the memory reference note (stable prefix + "Suffix as of <date>")
 * The note is last-but-reliable: when the key rotates, only that note changes.
 */
export function resolveApiKey() {
  const env = process.env.SMARTLEAD_API_KEY?.trim();
  if (env) return { key: env, source: 'env:SMARTLEAD_API_KEY' };

  const keyfile = path.join(SERVER_DIR, '.smartlead_key');
  if (fs.existsSync(keyfile)) {
    const k = fs.readFileSync(keyfile, 'utf8').trim();
    if (k) return { key: k, source: '.smartlead_key' };
  }

  if (fs.existsSync(KEY_NOTE)) {
    const note = fs.readFileSync(KEY_NOTE, 'utf8');
    const prefix = note.match(/Stable prefix:\s*`([^`]+)`/)?.[1];
    // Anchor on the date so the trailing "(previous: `...`)" value is never picked up.
    const suffix = note.match(/Suffix as of\s+[\d-]+:\s*`([^`]+)`/)?.[1];
    if (prefix && suffix) return { key: prefix + suffix, source: 'memory note' };
  }

  throw new Error(
    'No Smartlead API key found. Set SMARTLEAD_API_KEY, write .smartlead_key in the '
    + 'server dir, or make sure the memory reference note is readable.'
  );
}

/** Never let the key reach a tool response or log line. */
export function redact(text, key) {
  if (!key || !text) return text;
  return String(text).split(key).join('<api_key>');
}

export function ensureDataDir() {
  fs.mkdirSync(DATA_DIR, { recursive: true });
}
