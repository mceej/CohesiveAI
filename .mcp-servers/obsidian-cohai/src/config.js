import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

export const SERVER_DIR = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');

const DEFAULT_VAULT = path.join(os.homedir(), 'Documents', 'Obsidian Vault');
const SCOPE_FOLDER = process.env.OBSIDIAN_COHAI_FOLDER || 'COHAI';

/** Ask Obsidian itself where the vaults are, so a moved vault still resolves. */
function vaultsFromObsidian() {
  const p = path.join(os.homedir(), 'Library', 'Application Support', 'obsidian', 'obsidian.json');
  try {
    const d = JSON.parse(fs.readFileSync(p, 'utf8'));
    return Object.values(d.vaults ?? {}).map((v) => v.path).filter(Boolean);
  } catch { return []; }
}

/**
 * Resolution order:
 *   1. OBSIDIAN_COHAI_ROOT  (points straight at the scoped folder)
 *   2. OBSIDIAN_VAULT       + folder
 *   3. ~/Documents/Obsidian Vault + folder
 *   4. any vault registered with Obsidian that contains the folder
 */
export function resolveRoot() {
  const direct = process.env.OBSIDIAN_COHAI_ROOT?.trim();
  if (direct) return { root: path.resolve(direct), source: 'env:OBSIDIAN_COHAI_ROOT' };

  const candidates = [];
  if (process.env.OBSIDIAN_VAULT?.trim()) candidates.push([process.env.OBSIDIAN_VAULT.trim(), 'env:OBSIDIAN_VAULT']);
  candidates.push([DEFAULT_VAULT, 'default vault path']);
  for (const v of vaultsFromObsidian()) candidates.push([v, 'obsidian.json']);

  for (const [vault, source] of candidates) {
    const root = path.join(vault, SCOPE_FOLDER);
    if (fs.existsSync(root) && fs.statSync(root).isDirectory()) return { root: path.resolve(root), source };
  }
  throw new Error(
    `Could not find a "${SCOPE_FOLDER}" folder in any known Obsidian vault. `
    + 'Set OBSIDIAN_COHAI_ROOT to the folder you want exposed.'
  );
}

/** Everything this server can touch lives under root — nothing above it, ever. */
export function makeResolver(root) {
  const realRoot = fs.realpathSync(root);
  return function resolveInside(rel, { mustExist = false } = {}) {
    const cleaned = String(rel ?? '').replace(/^[/\\]+/, '').trim();
    if (!cleaned) throw new Error('path is required');
    if (cleaned.split(/[/\\]/).some((seg) => seg === '..')) {
      throw new Error(`path escapes the scoped folder: ${rel}`);
    }
    const abs = path.resolve(realRoot, cleaned);
    // Re-check after symlink resolution where the target already exists.
    const probe = fs.existsSync(abs) ? fs.realpathSync(abs) : abs;
    if (probe !== realRoot && !probe.startsWith(realRoot + path.sep)) {
      throw new Error(`path escapes the scoped folder: ${rel}`);
    }
    if (mustExist && !fs.existsSync(abs)) throw new Error(`no such note: ${cleaned}`);
    return abs;
  };
}
