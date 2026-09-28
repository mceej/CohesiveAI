---
name: Cold email subject lines should read internal/casual, not pitch-y
description: For Cohesive customer cold-email campaigns, subject lines must sound like an internal note ("housing between deals", "ALE housing") — lowercase, short, no question marks, no marketing punctuation. Pitch-style subjects ("Housing for your clients?", "Furnished stays for displaced clients?") get rewritten.
type: feedback
originSessionId: b47ee0f9-2c76-422e-bbb6-6759e139331c
---
Subject lines on Cohesive cold campaigns should read like a note someone'd jot to themselves or a colleague — NOT like a sales pitch.

**Pattern:**
- Lowercase
- 1-3 words (occasionally 4)
- No question marks
- No exclamation marks
- Audience-relevant noun phrase ("housing between deals", "ALE housing", "renovation stays")
- No emojis, no merge tags in subject if avoidable

**Why:** Internal-sounding subjects skip the "this is sales" reflex on first glance, which lifts open rates. Question-style subjects ("Housing for your clients?") read as bulk outreach immediately. The body still does the pitch work — the subject just gets the email opened.

**How to apply:**
- Write subject spintax as `{noun phrase 1|noun phrase 2|noun phrase 3}` — every option follows the lowercase/no-question rule.
- Variant A and B can have slightly longer subjects (2-4 words). Variant C (the "short" variant) should have the punchiest 1-2 word options.
- Mirror the audience's own language. For insurance: "ALE housing", "claims placements". For realtors: "between deals", "transition stays". Generic baseline: "housing".

**Examples:**
- ❌ `{Furnished housing for displaced clients?|Where do your clients stay during big remodels?}`
- ✅ `{housing during renovations|displaced clients|renovation stays|housing for clients}`
- ❌ `{Gap-stay housing for your clients?|Where do clients stay between close and move-in?}`
- ✅ `{housing between deals|gap stays|housing for transition|housing}`

**Tested:** 2026-05-10 drafting Ivander Capital STR templates (Long Island short-term rentals, 4 audiences). Initial draft used pitch-style question subjects across the board — operator rewrote with examples "housing between deals", "housing for transition", "housing".

**Additional rule — avoid spam-trigger product words in subjects:** Even if lowercase/short/casual, subjects must not include high-spam-score product nouns from the campaign's vertical. For insurance: `coverage`, `premium(s)`, `policy`, `insurance`, `quote`, `rates`, `renewal`, `claim`, `deductible` — all spam-trigger. For finance: `loan`, `mortgage`, `refinance`, `rate`. For healthcare: `prescription`, `pharmacy`. Generic banned across verticals: anything that screams "sales offer."

**Safe substitutes** (use the casual generic pool instead):
- `your {{informalIndustry}}` — refers to recipient's business, no product noun
- `{{informalAddress}}` — geo only, no product noun
- `quick {question|note}` / `{quick|short} note` — pure casual filler
- `{{informalIndustry}} {question|setup|note}` — industry-relevant but no product word
- `last looked` / `quick check` — review framings without naming the product

**Caught:** 2026-05-24 on Insurance Business Outreach draft template (Smartlead 3392076). First-pass subject `{coverage|premiums|business insurance}` flagged by operator: "Avoid spam filter words." All product-noun subjects swapped for the safe pool above.

**Additional rule — no marketing-preamble nouns in subjects either.** This is the SUBJECT-side corollary to [[feedback_email_copy_no_preamble]]. Banned in subject pools:
- ❌ `quick note`, `quick question`, `short note`, `short question`, `fast note`, `quick one`
- ❌ `quick check`, `short check`, `fast check`, `quick look`
- ❌ `quick thought`, `brief note`, `noting`, `noting your X`

Those are the exact preamble phrasings flagged in [[feedback_email_copy_no_preamble]] for first-touch emails — they don't get a free pass just because they're in the subject. Same fingerprint, same sales-y smell.

**What subjects SHOULD be — two valid patterns:**

1. **Pure factual identifier** (recipient context only, no verbs, no preamble nouns):
   - `your {{informalIndustry}}`
   - `{{informalAddress}}`  (literally just the geo merge tag)
   - `{{informalIndustry}} in {{informalAddress}}`
   - `your {{informalIndustry}} in {{informalAddress}}`
   - `{{informalIndustry}}, {{informalAddress}}`
   - `{{informalAddress}} {{informalIndustry}}`
   - `local {{informalAddress}} biz`
   - `the {{informalIndustry}} side`

2. **Vague single-word teaser** (operator example: `covered?` for insurance):
   - `covered`, `covered?`, `sorted`, `sorted?`, `set`, `all set`
   - `handled`, `squared away`, `in good shape`, `dialed in`
   - These tease the vertical's pain (am I covered? am I sorted?) WITHOUT naming the spam product nouns

**Note on the "no question marks" rule:** Question marks are banned on PITCH-style subjects ("Insurance for your business?", "Want a quote?") — those are obvious sales-y. But vague 1-word tease questions like `covered?` / `sorted?` are operator-explicitly OK (2026-05-24): they read as curious-internal, not pitch.

**Caught (subject-preamble specifically):** 2026-05-24 same campaign 3392076 — second-pass subjects used `{quick note|quick question|short note|...}` and `{quick check|short check|fast check|...}` pools. Operator: "IN MEMORY NOTES YOU WERE SUPPOSED TO REMEMBER NOT TO DO MARKETING STUFF LIKE QUICK NOTE. More subject line spintax should just reference {{informalAddress}} (it could literally just be the subject), or {{informalIndustry}} in {{informalAddress}}, etc." Rewrote to factual-identifier pools + one vague-teaser pool.
