import fs from 'node:fs';
import path from 'node:path';

export const MD = '.md';

/** Walk the scoped folder, skipping Obsidian's own bookkeeping. */
export function walk(root, { dir = root, out = [] } = {}) {
  for (const ent of fs.readdirSync(dir, { withFileTypes: true })) {
    if (ent.name.startsWith('.')) continue;           // .obsidian, .trash, .git
    const abs = path.join(dir, ent.name);
    if (ent.isDirectory()) walk(root, { dir: abs, out });
    else if (ent.isFile() && ent.name.toLowerCase().endsWith(MD)) out.push(abs);
  }
  return out;
}

export function rel(root, abs) {
  return path.relative(root, abs).split(path.sep).join('/');
}

export function noteName(relPath) {
  return path.basename(relPath, path.extname(relPath));
}

/** YAML-ish frontmatter: enough for tags/aliases/scalars, not a full parser. */
export function parseFrontmatter(src) {
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?/.exec(src);
  if (!m) return { frontmatter: null, body: src };
  const fm = {};
  let key = null;
  for (const raw of m[1].split(/\r?\n/)) {
    if (!raw.trim()) continue;
    const item = /^\s*-\s+(.*)$/.exec(raw);
    if (item && key) {
      (fm[key] = Array.isArray(fm[key]) ? fm[key] : []).push(strip(item[1]));
      continue;
    }
    const kv = /^([A-Za-z0-9_-]+)\s*:\s*(.*)$/.exec(raw);
    if (!kv) continue;
    key = kv[1];
    const v = kv[2].trim();
    if (!v) { fm[key] = []; continue; }
    fm[key] = v.startsWith('[') && v.endsWith(']')
      ? v.slice(1, -1).split(',').map((s) => strip(s)).filter(Boolean)
      : strip(v);
  }
  return { frontmatter: fm, body: src.slice(m[0].length) };
}

function strip(s) { return String(s).trim().replace(/^["']|["']$/g, ''); }

/** #tags in body plus whatever frontmatter declares. */
export function extractTags(src) {
  const { frontmatter, body } = parseFrontmatter(src);
  const tags = new Set();
  const fmTags = frontmatter?.tags ?? frontmatter?.tag;
  if (Array.isArray(fmTags)) fmTags.forEach((t) => t && tags.add(String(t).replace(/^#/, '')));
  else if (typeof fmTags === 'string') fmTags.split(/[,\s]+/).forEach((t) => t && tags.add(t.replace(/^#/, '')));
  const stripped = body
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/`[^`]*`/g, ' ');
  for (const m of stripped.matchAll(/(^|\s)#([A-Za-z0-9_][A-Za-z0-9_/-]*)/g)) tags.add(m[2]);
  return [...tags].sort();
}

/** [[Wikilinks]] and [md](links.md), normalised to the link target only. */
export function extractLinks(src) {
  const out = new Set();
  for (const m of src.matchAll(/\[\[([^\]|#^]+)(?:[#^][^\]|]*)?(?:\|[^\]]*)?\]\]/g)) {
    out.add(m[1].trim());
  }
  for (const m of src.matchAll(/\[[^\]]*\]\(([^)\s]+\.md)\)/g)) {
    out.add(decodeURIComponent(m[1]).replace(/\.md$/i, '').trim());
  }
  return [...out].filter(Boolean).sort();
}

/** A wikilink may be a bare name or a partial path; match either way. */
export function linkMatchesNote(link, relPath) {
  const l = link.replace(/\.md$/i, '').toLowerCase();
  const r = relPath.replace(/\.md$/i, '').toLowerCase();
  return r === l || r.endsWith('/' + l) || noteName(relPath).toLowerCase() === l;
}

export function readNote(abs) {
  return fs.readFileSync(abs, 'utf8');
}

export function writeNote(abs, content) {
  fs.mkdirSync(path.dirname(abs), { recursive: true });
  fs.writeFileSync(abs, content, 'utf8');
}

/** Obsidian-style delete: move into the vault's .trash rather than unlink. */
export function trashNote(root, abs) {
  const trashDir = path.join(root, '.trash');
  fs.mkdirSync(trashDir, { recursive: true });
  const base = path.basename(abs, MD);
  const stamp = new Date().toISOString().replace(/[:.]/g, '-');
  const dest = path.join(trashDir, `${base} (${stamp})${MD}`);
  fs.renameSync(abs, dest);
  return dest;
}

export function stat(abs) {
  const s = fs.statSync(abs);
  return { bytes: s.size, modified: s.mtime.toISOString() };
}
