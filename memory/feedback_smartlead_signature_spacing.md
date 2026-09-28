---
name: smartlead-signature-spacing
description: Cohesive signature block in Smartlead HTML bodies MUST have a blank line between %sender-firstname% and %sender-name% (and between the last body paragraph and the signoff). Cramming them stacked is wrong and operator has flagged this multiple times.
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 3681ecf1-1028-47bc-b9b4-7e51db6e7f34
---

The Cohesive Smartlead signature block has a specific spacing pattern. Reading from the canonical Cruisers reference (campaign 2274450, in production), the correct shape is:

```html
<div>last body paragraph...</div>
<div><br></div>                               <!-- blank line before signoff -->
<div>{Best|Thanks|Let me know},</div>         <!-- signoff -->
<div>%sender-firstname%</div>
<div><br></div>                               <!-- BLANK LINE between firstname and surname -->
<div>%sender-name%</div>
<div>Customer Company Name</div>              <!-- (or {Owner, |Owner of |Founder, }Company for owner-operator) -->
```

Rendered:
```
…last body paragraph.

Best,
Hannah

Hannah Martinez
Bangers & Dinks
```

**Why:** The blank line between firstname and surname is the email convention — it visually separates the personal sign-off ("Hannah,") from the full identity block ("Hannah Martinez / Company"). Without it, the four lines stack together and read as a contact-card paste, not a signature.

**How to apply:** Any Smartlead HTML body builder must emit a `<div><br></div>` between `%sender-firstname%` and `%sender-name%`. Also emit `<div><br></div>` between the last body paragraph and the signoff line. Do NOT emit empty `<div></div>` (without `<br>`) as a separator — Smartlead's editor collapses those and the spacing visually disappears.

**Canonical SIG_BLOCK pattern (paste-ready):**
```python
SIG_BLOCK = (
    '<div><br></div>'
    '<div>{Best regards|Kind regards|Best},</div>'
    '<div>%sender-firstname%</div>'
    '<div><br></div>'
    '<div>%sender-name%</div>'
    '<div>Customer Company Name</div>'
)
```

For owner-operator personas, replace the last line with `<div>{Owner, |Owner of |Founder, }Customer Company Name</div>` (per [[feedback_owner_operator_first_person]]). For solo-host personas where company branding is dropped entirely, omit the last line.

**Tested:** 2026-05-24 on Bangers & Dinks preview campaigns 3391690 + 3391692 — operator flagged the missing blank line between firstname/surname plus a stale empty-`<div></div>` separator that collapsed in the UI. Fixed by switching to explicit `<div><br></div>` separators throughout.

Related: [[reference_smartlead_campaign_creation_pipeline]] (4-step API recipe — should reference this spacing rule), [[feedback_owner_operator_first_person]] (when to include company line).
