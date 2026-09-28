---
name: bounce-diagnosis-read-the-ndr
description: "Before calling a high bounce rate a list problem or a sender problem, read the actual bounce notices (NDRs) via message-history and check the weekly bounce trend. Smartlead warmup reputation does not reflect Gmail's view of a domain."
metadata:
  node_type: memory
  type: reference
---
**Rule:** never diagnose a high bounce rate from mailbox health + lead categories alone. Read the NDRs.

**How (public API, no internal token):**
1. `GET /campaigns/{id}/statistics?offset&limit=500` → rows with `is_bounced`, `sequence_number`, `sent_time`.
2. Sample ~200 bounced leads, map email → lead id from `/campaigns/{id}/leads`, then `GET /campaigns/{id}/leads/{lead_id}/message-history`. The bounce is a `type: REPLY` from `MicrosoftExchange…@<sending domain>` (M365 senders) or `mailer-daemon@googlemail.com` (Google senders). Strip HTML and read the "Error:" line after `detected as spam ->` / `Remote server returned`.
3. Classify: `5.1.1` / `5.2.1` = dead address (list problem). `5.7.350 … very low reputation of the sending domain` (Gmail) or other 5.7.x spam blocks = sender reputation problem.
4. Weekly bounce rate from `sent_time`. A bad list bounces from week one. A reputation collapse starts low and climbs week over week on the same list.
5. Bounces on follow-up steps (2+) to addresses that accepted step 1 → sender got blocked later, not a bad address.
6. MX-classify recipients (`dig +short MX`): if bounces are ~all Google-hosted, it's Gmail domain reputation.

**Why:** Elf Pros `3726071` (COH2-177092, 09/2026). I first called 49% bounces "the list, not the senders" because mailboxes were SMTP/IMAP-healthy with 97–100% Smartlead warmup reputation. The NDRs showed 197/200 were Gmail "very low reputation of the sending domain"; only 3 were dead addresses. Weekly rate went 0.4% → 3.8% → 18% → 29% → 39% → 61%. SPF/DKIM/DMARC were all correct and no blocklist listings. Smartlead warmup reputation only measures its own warmup network.

**Implications:** email verification doesn't fix a reputation block. Leads marked "Sender Originated Bounce" in a reputation collapse are mostly real addresses that never received anything, so they can be re-contacted later from healthy domains. Restart options: fresh domains, or non-Google recipients only on the damaged domains at low volume, Mon–Fri.
