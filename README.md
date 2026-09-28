# Cohesive Claude Code Memory Seed

This folder contains accumulated project knowledge that Kevin's Claude Code
instance has learned working on the `cohesive-app` repo over the past months.
Loading it gives your local Claude Code (in VSCode, via the Claude Code
extension) the same context — API quirks, naming conventions, operational
workflows, customer roster, campaign patterns, and so on.

## Prereqs

1. **Cohesive app repo cloned** somewhere on your machine.
2. **VSCode + Claude Code extension installed.**

## Install (3 steps)

### Step 1 — Initialize the project folder

Open VSCode in your `cohesive-app` checkout and open the Claude Code
extension once. This auto-creates a per-project folder Claude Code reads
memory from. You can then close VSCode.

### Step 2 — Find your encoded folder name

Run:

```bash
ls ~/.claude/projects/
```

You'll see entries like `-Users-alice-dev-cohesive-app`. Find the one that
matches your cohesive-app checkout. Claude builds these names by taking your
project's absolute path and replacing every `/` and space with `-`. So:

- `/Users/alice/dev/cohesive-app` → `-Users-alice-dev-cohesive-app`
- `/Users/bob/work/Automation Projects/cohesive-app` →
  `-Users-bob-work-Automation-Projects-cohesive-app`

### Step 3 — Drop the memory folder in

Replace `<ENCODED>` with what you found in Step 2:

```bash
rm -rf ~/.claude/projects/<ENCODED>/memory
cp -R memory ~/.claude/projects/<ENCODED>/memory
```

(The `rm` removes the empty `memory/` folder VSCode just created, if any.)

Done.

## Verify it worked

1. Reopen VSCode in your cohesive-app checkout.
2. Open the Claude Code extension panel.
3. Ask something like:
   - *"What do you remember about Smartlead campaign creation?"*
   - *"What's the Prospectr monthly data delivery workflow?"*
   - *"What tag IDs do we use in Smartlead?"*

You should get a substantive answer drawn from memory. If Claude says it
doesn't know, double-check Step 2's encoded path and that the files actually
landed in `~/.claude/projects/<ENCODED>/memory/`.

## What's in here

88 markdown files organized by prefix:

- **`reference_*.md`** — API endpoints, IDs, schemas, external system pointers.
  Most universally useful — keep all of them.
- **`project_*.md`** — In-flight work, open PRs, recent initiatives. Some will
  go stale; that's normal.
- **`feedback_*.md`** — Kevin's personal collaboration preferences (tone, PR
  review etiquette, banned phrases in cold copy, etc.). Most will apply to
  you, but some are taste-based — skim and prune anything you disagree with.
- **`user_*.md`** (if any) — Facts about Kevin as a person. **Delete these.**
  Let your Claude rebuild this organically about you.

The full index is in `memory/MEMORY.md` — skim that to see what's available.

## Caveats

- **Memory is point-in-time.** If something contradicts what you observe in
  the current code/state, trust the code and tell Claude — it'll update the
  entry locally.
- **This bundle contains some API keys and internal IDs.** Do not post the
  zip publicly or commit it to a personal repo. Internal-use only.
- **Your Claude will mutate memory as you work.** That's expected. Changes
  you make don't propagate back to Kevin's memory.

Ping Kevin if Step 2 trips you up — path encoding is the only finicky bit.
