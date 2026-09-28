---
name: cohesive-slack-bots local restart workflow
description: How to bounce the local investigation bot when picking up new commits — caveats around running threads and env reload.
type: reference
originSessionId: 6f5a4797-c498-44e7-8121-816b5cb7b734
---
The provisioning bot runs as a long-lived Python process via `python -m bots.investigation.bot` from `cohesive-slack-bots/` repo root. Slack Socket Mode means no public URL — events come over websocket.

**Restart pattern (from this repo's working dir)**:
```bash
pkill -TERM -f "bots\.investigation\.bot"
sleep 2
# escalate to SIGINT then SIGKILL if it doesn't die in 4s total
cd "/Users/kevinzhang/Documents/Automation Projects/cohesive-slack-bots"
nohup python3 -u -m bots.investigation.bot > /tmp/cohesive-bot.log 2>&1 &
disown
# verify by tailing log for "⚡️ Bolt app is running!"
```

**The `-u` flag matters:** without unbuffered output, the log file stays empty for hours when stdout is redirected.

**What restart loses:**
- Every `threading.Thread(daemon=True)` in-flight dies. Most relevant: `wait_for_mailboxes_active`'s extended polling loop. A 14h-old polling thread for a stuck provision dies instantly on restart and never auto-resumes (the bot writes `pending_provisions/<id>.json` but no startup recovery reads it). The user has been bitten by this multiple times.
- All `pending_*` dict state (provision, targeting, refill, etc.) — operators in mid-confirm flow lose pending state. 24h TTL anyway, so usually fine.

**What restart picks up:**
- Latest code from git checkout
- Latest env vars (the bot reads `SMARTLEAD_INTERNAL_API_TOKEN`, `ZAPMAIL_APP_TOKEN`, etc. at module import — file edits to `environments/.env.dev` only take effect after restart).

**Operator preference signal: "don't restart locally, stuff is running."**
When the user says this, they have a long-running provision they don't want to interrupt. Push commits but don't bounce until they say so. They'll explicitly say "restart bot now" when they're ready.

**Verifying the restart took:**
- `pgrep -f "bots\.investigation\.bot"` → should return new PID
- `tail /tmp/cohesive-bot.log` → should show `🤖 Cohesive AI Investigation Bot starting...` and `⚡️ Bolt app is running!`
