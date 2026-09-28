---
name: support-email-slack-channel
description: "support@getcohesiveai.com mirrors into #cohesiveai-support Slack — but the mirror is LOSSY. It's the default place to check disputes, NOT a complete source. Absence in Slack ≠ no dispute. For billing, cross-check the real inbox + invoice replies."
metadata: 
  node_type: memory
  type: reference
  originSessionId: e353d30e-9250-4f5c-95bf-cf7f9ed22406
---

Support correspondence sent to **support@getcohesiveai.com** is mirrored into the **#cohesiveai-support** Slack channel. That channel is the canonical place to review client-reported issues.

Operator flagged (2026-05-16) that this question had been asked before — so this is the standing answer: when a workflow needs to check whether a client reported something to support (e.g., the [[interested-leads-billing-count]] dispute check), search #cohesiveai-support, not the raw Gmail inbox.

Used during monthly billing to confirm a client didn't report a counted "interested" lead as bogus / not a real lead before invoicing.

## The mirror is LOSSY — verified failure 2026-05-19
Seventeen Shine emailed support 2026-05-08 5:41 AM ("Lead Review Update") disputing `dreamvrllc@gmail.com` (residential/STR, out of ICP) + `sales@israelautogroup.com` (no commercial opportunity — a mechanic trailer). That email **never appeared in #cohesiveai-support** — confirmed by scanning ALL 4,080 top-level messages + all 558 threads' replies (Apr 1→May 19). Only her **May 19 reply to the invoice** surfaced in Slack. So the May billing dispute-scan missed it; it was only caught because she re-raised it when the (over-)invoice arrived and we credited $90.

**How to apply (billing dispute pass):**
- **Primary source: Kevin's Gmail directly** via the Gmail MCP (`mcp__claude_ai_Gmail__search_threads`, `get_thread`). Operator confirmed 2026-05-19 that kevin@cohesiveapp.com receives every support@getcohesiveai.com email as a group member, AND also any direct client correspondence. Query both: search `to:support@getcohesiveai.com OR from:<customer_billing_email> OR to:<customer_billing_email>` over the billing window — catches group-inbox copies and direct emails.
- **Slack #cohesiveai-support is a convenience pass only** — the n8n mirror is provably lossy (it dropped Lichelle's 5/8 "Lead Review Update" AND Kevin's "Agreed. Thanks!" reply; the May billing dispute scan missed both. Verified by scanning ALL 4,080 top-level + 558 thread-reply Slack messages; both messages exist in Gmail thread 19e06f711f3e9e81).
- Also treat **replies to sent invoices** as a dispute channel; build a credit→void→reissue follow-up window after sending.
- Don't "fix" by widening Slack regex — fix by querying Gmail.
Related: [[billing-two-pass-gate]] (dispute pass), [[interested-leads-billing-count]].
