# obsidian-cohai

MCP server that exposes **one folder** of the local Obsidian vault — `COHAI` — as readable and
writable notes. Nothing above that folder is reachable.

```
scope: /Users/johncarlomorre/Documents/Obsidian Vault/COHAI
```

Obsidian watches the folder, so anything written here shows up in the app immediately. There is no
Obsidian plugin, no HTTP bridge and no API key — the vault is plain markdown on disk and this server
reads and writes it directly.

## Tools

| Tool | What it does |
| --- | --- |
| `list_notes` | List notes, optionally filtered by `subfolder` or a glob `pattern` |
| `read_note` | Read one note in full (`.md` optional in the path) |
| `search_notes` | Full-text or regex search with context lines |
| `create_note` | Create a note; refuses to clobber unless `overwrite: true` |
| `append_note` | Append to the end, or under a named `heading` |
| `edit_note` | Exact-string replace; refuses ambiguous matches unless `replace_all` |
| `delete_note` | Moves to the vault `.trash` — never a hard delete |
| `note_info` | Size, modified, frontmatter, tags, outgoing links, backlinks |
| `list_tags` | Every tag in the folder, with counts |
| `vault_stats` | Scope, counts, folders, recently modified notes |

Paths are always relative to `COHAI`, e.g. `Onboarding/Cohesive AI Client`.

## Safety

Every path is resolved against the scoped root, then re-checked **after** symlink resolution. Any
path that lands outside — `../`, an absolute path, a symlink pointing away — is rejected before any
filesystem call. `delete_note` moves files to `.trash` rather than unlinking them, and
`create_note` will not overwrite silently.

The smoke test asserts all of this:

```bash
npm run smoke      # 37 checks: tools, reads, writes, path escapes, trash behaviour
```

Destructive checks run against a throwaway temp folder; the real vault is only read.

## Configuration

Resolution order for the scoped folder:

1. `OBSIDIAN_COHAI_ROOT` — points straight at the folder to expose
2. `OBSIDIAN_VAULT` + `OBSIDIAN_COHAI_FOLDER` (default `COHAI`)
3. `~/Documents/Obsidian Vault` + the folder
4. any vault registered in Obsidian's own `obsidian.json` that contains the folder

`.mcp.json` pins option 1, so a renamed or moved vault fails loudly rather than silently pointing
somewhere unexpected. To expose a different folder, change `OBSIDIAN_COHAI_ROOT` there.

## Notes on behaviour

- Dot-folders are skipped entirely — `.obsidian`, `.trash` and `.git` never appear in listings.
- Frontmatter parsing is deliberately small: scalars, inline `[a, b]` lists and `-` item lists.
  It is enough for `tags:` and `aliases:`, not a full YAML implementation.
- Tags come from both frontmatter and `#inline` tags, with code fences and inline code stripped
  first so `#hashes` in code samples are not picked up.
- Backlinks resolve `[[Wikilinks]]` and relative `[text](note.md)` links, matching on bare note
  name or path suffix the way Obsidian does.
- One caveat worth knowing: if a note is open with unsaved changes in Obsidian while this server
  writes to it, whichever saves last wins. Close or save the note first when editing both ways.
