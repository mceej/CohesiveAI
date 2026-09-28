---
name: spam-trigger-sweep-before-push
description: "Before pushing any Smartlead email template (subject OR body), run a spam-trigger word sweep. Bodies have a different forbidden list than subjects — body can use insurance-product words (premium/coverage/policy) but cannot use quantified financial claims, \"no X\" filler, or guarantee/urgency phrases."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 12691410-37b6-4a17-bfcb-9e8f9e2b2f81
---

**Process rule:** every time you generate or modify a Smartlead template's `subject` or `email_body` field, run a programmatic spam-trigger sweep before the POST `/sequences` call. Cheap, catches recurring slips.

**Subject-level forbidden (see [[feedback_subject_lines_internal_casual]] for full rules):**
- Insurance-product nouns: `insurance`, `coverage`, `premium(s)`, `policy`, `quote`, `rates`, `renewal`, `claim`, `deductible`
- Marketing preambles: `quick note`, `quick question`, `short note`, `quick check`, `short check`, `fast check`, `noting`, `quick one`, `fast note`, `brief note`, `quick thought`
- Universal: `free`, `save`, `savings`, `$`, `100%`, `guarantee`, `limited time`, `act now`

**Body-level forbidden (THIS is the recurring blind spot):**
- ❌ **Quantified financial claims** — any `\d+%` (e.g. `10-20% savings`, `save 25%`, `cut premiums by 30%`). Spam filters score these heavily; also tonally salesy.
- ❌ **`savings`** — use `lower premiums`, `better pricing`, `tighter coverage`, `more competitive rates` instead. "Savings" is a well-known spam trigger.
- ❌ **`no X` filler phrases**: `no commitment`, `no obligation`, `no risk`, `no pressure`, `risk-free`, `no-strings`, `money back`, `satisfaction guaranteed`. Per [[feedback_drop_graceful_exit_filler]] these are also banned as cold-mail fingerprints.
- ❌ **Urgency/scarcity**: `limited time`, `act now`, `hurry`, `urgent`, `expires soon`, `last chance`, `today only`.
- ❌ **Salesy superlatives**: `best price`, `lowest price`, `lowest rate`, `best rate`, `cheap`, `unbeatable`, `amazing`, `incredible`.
- ❌ **`free`** — almost always spam (rare exceptions like "feel free to" which is OK).
- ❌ **`hope this finds you well`** and similar preambles — see [[feedback_email_copy_no_preamble]].

**Body-level ALLOWED (necessary for the insurance pitch):**
- ✅ Insurance product nouns in body: `premium`, `coverage`, `policy`, `quote`, `rates`, `renewal`, `broker`, `carrier`, `comparison`, `benchmark`. The body has to actually pitch insurance — you can't avoid these. Only the SUBJECT must avoid them.

**Verification script template** (use before any `/sequences` POST):
```python
import re
def strip_sl(b): return re.sub(r'%[a-z\-]+%', '', b)  # drop %sender-firstname% etc.

BODY_SPAM = {
    'savings', 'save you', 'no commitment', 'no obligation', 'no risk',
    'no pressure', 'risk-free', 'money back', 'cheap', 'best rate',
    'lowest rate', 'best price', 'satisfaction guaranteed', 'limited time',
    'act now', 'hope this finds', 'unbeatable', 'free',
}
for name, body in [('S1A', STEP1_BODY_A), ...]:
    text = strip_sl(body).lower()
    hits = [w for w in BODY_SPAM if w in text]
    if re.search(r'\d+\s*%', text): hits.append('NUMERIC%')
    assert not hits, f'{name}: {hits}'
```

**Caught:** 2026-05-24 on Insurance Business Outreach draft template (Smartlead 3392076) after operator asked "Do we have any spam deliverability words?" Sweep found: `savings of 10-20%`, `meaningful savings`, `found 10-20% savings`, `no commitment`. All fixed: `savings` → `lower premiums` / `better pricing`; `10-20%` → dropped; `no commitment` → "Happy to put it together so you have something to benchmark against."

**Cross-refs:** [[feedback_subject_lines_internal_casual]] (subject-side rules), [[feedback_email_copy_no_preamble]] (preamble bans), [[feedback_drop_graceful_exit_filler]] (closing-filler bans), [[feedback_no_flattery_in_openers]] (opener fluff bans). All four memories cover overlapping spam-deliverability territory — the sweep enforces them in one pass.
