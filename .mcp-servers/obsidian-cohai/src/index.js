#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { CallToolRequestSchema, ListToolsRequestSchema } from '@modelcontextprotocol/sdk/types.js';

import { resolveRoot, makeResolver } from './config.js';
import {
  MD, walk, rel, parseFrontmatter, extractTags, extractLinks,
  linkMatchesNote, readNote, writeNote, trashNote, stat,
} from './vault.js';

const log = (...a) => console.error('[obsidian-cohai]', ...a);

const { root: ROOT, source: ROOT_SOURCE } = resolveRoot();
const resolveInside = makeResolver(ROOT);

// ---------------------------------------------------------------- helpers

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

function withMd(p) {
  const s = String(p ?? '').trim();
  return s.toLowerCase().endsWith(MD) ? s : s + MD;
}

function allNotes() {
  return walk(ROOT)
    .map((abs) => ({ abs, rel: rel(ROOT, abs) }))
    .sort((a, b) => a.rel.localeCompare(b.rel));
}

const GLOBSTAR = '__GLOBSTAR__';

function globToRe(pattern) {
  const esc = String(pattern).replace(/[.+^${}()|[\]\\]/g, '\\$&');
  const body = esc
    .split('**').join(GLOBSTAR)
    .replace(/\*/g, '[^/]*')
    .split(GLOBSTAR).join('.*')
    .replace(/\?/g, '.');
  return new RegExp('^' + body + '$', 'i');
}

// ---------------------------------------------------------------- tools

const TOOLS = [
  {
    name: 'list_notes',
    description: 'List notes in the COHAI folder. Optionally limit to a subfolder or a glob pattern (e.g. "Onboarding/*").',
    inputSchema: {
      type: 'object',
      properties: {
        subfolder: { type: 'string', description: 'Folder relative to COHAI, e.g. "Onboarding"' },
        pattern: { type: 'string', description: 'Glob over the relative path, e.g. "**/*Client*"' },
        limit: { type: 'number', description: 'Max rows (default 200)' },
      },
    },
  },
  {
    name: 'read_note',
    description: 'Read one note in full. Path is relative to the COHAI folder; the .md extension is optional.',
    inputSchema: {
      type: 'object',
      properties: { path: { type: 'string' } },
      required: ['path'],
    },
  },
  {
    name: 'search_notes',
    description: 'Full-text search across COHAI notes, returning matching lines with context.',
    inputSchema: {
      type: 'object',
      properties: {
        query: { type: 'string' },
        regex: { type: 'boolean', description: 'Treat query as a regular expression' },
        case_sensitive: { type: 'boolean' },
        context: { type: 'number', description: 'Context lines around each hit (default 1)' },
        limit: { type: 'number', description: 'Max matching lines (default 50)' },
      },
      required: ['query'],
    },
  },
  {
    name: 'create_note',
    description: 'Create a note, or overwrite one when overwrite is true. Parent folders are created as needed.',
    inputSchema: {
      type: 'object',
      properties: {
        path: { type: 'string' },
        content: { type: 'string' },
        overwrite: { type: 'boolean', description: 'Required to replace an existing note (default false)' },
      },
      required: ['path', 'content'],
    },
  },
  {
    name: 'append_note',
    description: 'Append text to the end of a note, or under a specific heading when given.',
    inputSchema: {
      type: 'object',
      properties: {
        path: { type: 'string' },
        content: { type: 'string' },
        heading: { type: 'string', description: 'Append under this heading instead of the end of the file' },
      },
      required: ['path', 'content'],
    },
  },
  {
    name: 'edit_note',
    description: 'Replace an exact string inside a note. Fails if the string is absent or ambiguous unless replace_all is set.',
    inputSchema: {
      type: 'object',
      properties: {
        path: { type: 'string' },
        old_string: { type: 'string' },
        new_string: { type: 'string' },
        replace_all: { type: 'boolean' },
      },
      required: ['path', 'old_string', 'new_string'],
    },
  },
  {
    name: 'delete_note',
    description: 'Move a note into the vault .trash folder (recoverable — never a hard delete).',
    inputSchema: {
      type: 'object',
      properties: { path: { type: 'string' } },
      required: ['path'],
    },
  },
  {
    name: 'note_info',
    description: 'Metadata for one note: size, modified time, frontmatter, tags, outgoing links and backlinks.',
    inputSchema: {
      type: 'object',
      properties: { path: { type: 'string' } },
      required: ['path'],
    },
  },
  {
    name: 'list_tags',
    description: 'Every tag used across COHAI notes, with counts.',
    inputSchema: { type: 'object', properties: {} },
  },
  {
    name: 'vault_stats',
    description: 'Where the scoped folder is, how many notes and folders it holds, and the most recently edited notes.',
    inputSchema: { type: 'object', properties: {} },
  },
];

const handlers = {
  async list_notes({ subfolder, pattern, limit = 200 }) {
    let notes = allNotes();
    if (subfolder) {
      const pre = String(subfolder).replace(/^[/\\]+|[/\\]+$/g, '') + '/';
      notes = notes.filter((n) => n.rel.toLowerCase().startsWith(pre.toLowerCase()));
    }
    if (pattern) {
      const re = globToRe(pattern);
      notes = notes.filter((n) => re.test(n.rel));
    }
    const total = notes.length;
    const rows = notes.slice(0, limit).map((n) => ({ ...n, ...stat(n.abs) }));
    const body = table(rows, [
      { key: 'rel', label: 'note' },
      { key: 'bytes', label: 'bytes' },
      { key: 'modified', label: 'modified', get: (r) => r.modified.slice(0, 16).replace('T', ' ') },
    ]);
    const more = total > rows.length ? `\n\n(${total - rows.length} more not shown)` : '';
    return text(`${total} note(s) under COHAI${subfolder ? '/' + subfolder : ''}\n\n${body}${more}`);
  },

  async read_note({ path: p }) {
    const abs = resolveInside(withMd(p), { mustExist: true });
    return text(`# ${rel(ROOT, abs)}\n\n${readNote(abs)}`);
  },

  async search_notes({ query, regex = false, case_sensitive = false, context = 1, limit = 50 }) {
    const flags = case_sensitive ? 'g' : 'gi';
    const re = regex
      ? new RegExp(query, flags)
      : new RegExp(String(query).replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), flags);
    const chunks = [];
    let hits = 0;
    let files = 0;
    for (const n of allNotes()) {
      const lines = readNote(n.abs).split(/\r?\n/);
      const local = [];
      for (let i = 0; i < lines.length && hits < limit; i++) {
        re.lastIndex = 0;
        if (!re.test(lines[i])) continue;
        hits++;
        const from = Math.max(0, i - context);
        const to = Math.min(lines.length - 1, i + context);
        const block = [];
        for (let j = from; j <= to; j++) {
          block.push(`${String(j + 1).padStart(4)}${j === i ? '> ' : '  '}${lines[j]}`);
        }
        local.push(block.join('\n'));
      }
      if (local.length) {
        files++;
        chunks.push(`-- ${n.rel}\n${local.join('\n   ...\n')}`);
      }
      if (hits >= limit) break;
    }
    if (!hits) return text(`No matches for ${JSON.stringify(query)} in COHAI.`);
    const capped = hits >= limit ? ' (limit reached)' : '';
    return text(`${hits} match(es) in ${files} note(s)${capped}\n\n${chunks.join('\n\n')}`);
  },

  async create_note({ path: p, content, overwrite = false }) {
    const relPath = withMd(p);
    const abs = resolveInside(relPath);
    const existed = fs.existsSync(abs);
    if (existed && !overwrite) {
      return {
        ...text(`${relPath} already exists. Pass overwrite:true to replace it, or use append_note / edit_note.`),
        isError: true,
      };
    }
    writeNote(abs, content);
    return text(`${existed ? 'Overwrote' : 'Created'} ${relPath} (${Buffer.byteLength(content)} bytes).`);
  },

  async append_note({ path: p, content, heading }) {
    const relPath = withMd(p);
    const abs = resolveInside(relPath, { mustExist: true });
    const src = readNote(abs);
    let next;
    if (heading) {
      const lines = src.split(/\r?\n/);
      const want = heading.replace(/^#+\s*/, '').trim().toLowerCase();
      let at = -1;
      let level = 0;
      for (let i = 0; i < lines.length; i++) {
        const m = /^(#{1,6})\s+(.*)$/.exec(lines[i]);
        if (m && m[2].trim().toLowerCase() === want) { at = i; level = m[1].length; break; }
      }
      if (at === -1) {
        return { ...text(`Heading "${heading}" not found in ${relPath}.`), isError: true };
      }
      let end = lines.length;
      for (let i = at + 1; i < lines.length; i++) {
        const m = /^(#{1,6})\s+/.exec(lines[i]);
        if (m && m[1].length <= level) { end = i; break; }
      }
      while (end > at + 1 && !lines[end - 1].trim()) end--;
      lines.splice(end, 0, '', content.replace(/\s+$/, ''));
      next = lines.join('\n');
    } else {
      next = src.replace(/\s*$/, '') + '\n\n' + content.replace(/\s+$/, '') + '\n';
    }
    writeNote(abs, next);
    const where = heading ? ` under "${heading}"` : '';
    return text(`Appended ${Buffer.byteLength(content)} bytes to ${relPath}${where}.`);
  },

  async edit_note({ path: p, old_string, new_string, replace_all = false }) {
    const relPath = withMd(p);
    const abs = resolveInside(relPath, { mustExist: true });
    const src = readNote(abs);
    const count = src.split(old_string).length - 1;
    if (count === 0) return { ...text(`String not found in ${relPath}.`), isError: true };
    if (count > 1 && !replace_all) {
      return {
        ...text(`String appears ${count} times in ${relPath}. Pass replace_all:true or use a longer, unique string.`),
        isError: true,
      };
    }
    const next = replace_all ? src.split(old_string).join(new_string) : src.replace(old_string, new_string);
    writeNote(abs, next);
    return text(`Replaced ${replace_all ? count : 1} occurrence(s) in ${relPath}.`);
  },

  async delete_note({ path: p }) {
    const relPath = withMd(p);
    const abs = resolveInside(relPath, { mustExist: true });
    const dest = trashNote(ROOT, abs);
    return text(`Moved ${relPath} to ${rel(ROOT, dest)} — recoverable from the vault .trash folder.`);
  },

  async note_info({ path: p }) {
    const relPath = withMd(p);
    const abs = resolveInside(relPath, { mustExist: true });
    const src = readNote(abs);
    const { frontmatter } = parseFrontmatter(src);
    const s = stat(abs);
    const links = extractLinks(src);
    const back = [];
    for (const n of allNotes()) {
      if (n.abs === abs) continue;
      if (extractLinks(readNote(n.abs)).some((l) => linkMatchesNote(l, relPath))) back.push(n.rel);
    }
    return text([
      `note:        ${relPath}`,
      `bytes:       ${s.bytes}`,
      `modified:    ${s.modified}`,
      `lines:       ${src.split(/\r?\n/).length}`,
      `tags:        ${extractTags(src).join(', ') || '(none)'}`,
      `links out:   ${links.join(', ') || '(none)'}`,
      `backlinks:   ${back.join(', ') || '(none)'}`,
      `frontmatter:${frontmatter ? '\n' + JSON.stringify(frontmatter, null, 2) : ' (none)'}`,
    ].join('\n'));
  },

  async list_tags() {
    const counts = new Map();
    for (const n of allNotes()) {
      for (const t of extractTags(readNote(n.abs))) counts.set(t, (counts.get(t) ?? 0) + 1);
    }
    if (!counts.size) return text('No tags found in COHAI notes.');
    const rows = [...counts.entries()]
      .sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))
      .map(([tag, n]) => ({ tag, notes: n }));
    return text(table(rows, [{ key: 'tag' }, { key: 'notes' }]));
  },

  async vault_stats() {
    const notes = allNotes();
    const folders = new Set();
    let bytes = 0;
    for (const n of notes) {
      const d = path.dirname(n.rel);
      if (d && d !== '.') folders.add(d);
      bytes += stat(n.abs).bytes;
    }
    const recent = notes
      .map((n) => ({ rel: n.rel, ...stat(n.abs) }))
      .sort((a, b) => b.modified.localeCompare(a.modified))
      .slice(0, 10);
    return text([
      `scope:    ${ROOT}`,
      `resolved: ${ROOT_SOURCE}`,
      `notes:    ${notes.length}`,
      `folders:  ${folders.size}${folders.size ? ' -- ' + [...folders].sort().join(', ') : ''}`,
      `bytes:    ${bytes}`,
      '',
      'recently modified:',
      table(recent, [
        { key: 'rel', label: 'note' },
        { key: 'modified', get: (r) => r.modified.slice(0, 16).replace('T', ' ') },
      ]),
    ].join('\n'));
  },
};

// ---------------------------------------------------------------- wiring

const server = new Server(
  { name: 'obsidian-cohai', version: '1.0.0' },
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
    return { content: [{ type: 'text', text: `${req.params.name} failed: ${err.message}` }], isError: true };
  }
});

const transport = new StdioServerTransport();
await server.connect(transport);
log(`ready -- scope ${ROOT} (${ROOT_SOURCE})`);
