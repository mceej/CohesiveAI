---
name: Monthly data delivery cleanup procedure (Prospectr / Cohesive AI clients)
description: Final cleanup steps applied to per-account TSV outputs before client delivery — drop no-email rows, remove internal columns, convert to CSV.
type: reference
originSessionId: 8233481a-1542-4e71-9267-4ceb4a1b7c6b
---
After all scrape/enrichment/dedupe rounds for a monthly Prospectr / Cohesive AI data order are done, before delivering to the client, run this cleanup on each account's TSV in the delivery folder (e.g. `Cohesive AI - Data Delivery/<Month>_<Year>/`):

**1. Drop rows without a valid email** in the actual delivery `email` column (must be non-empty, contain `@`).

**2. Remove these 8 internal columns** from every row:
- `type`, `source`, `query` — scrape provenance
- `title` — usually blank or generic
- `guessedEmail`, `guessedEmailStatus` — pre-validation guess
- `bounceBanStatus` — internal verification state
- `emailVendor` — internal scraper attribution

**3. Keep these 17 columns** (deliverable schema):
`businessAddress, businessDescription, businessSummary, businessName, businessUrl, businessIndustry, businessRating, businessReviewCount, businessPhone, googleMapsUrl, fullName, firstName, lastName, emailType, email, informalAddress, informalIndustry`

**4. Convert TSV → CSV** with proper comma-quoting (use Python `csv.DictWriter`, not naive string join — many fields contain commas/quotes).

**5. Output to a new folder** (e.g. `<Month>_<Year>_csv/`) — keep the original TSVs as backup; don't overwrite.

**Implementation reference:** the cleanup script for the April 2026 run handled all 120 account files at once in ~5s; lives only in conversation history. If repeating, the pattern is:
```python
DROP = {'type','source','query','title','guessedEmail','guessedEmailStatus','bounceBanStatus','emailVendor'}
# read TSV via DictReader, strip \r from headers (TSV is CRLF), write CSV via DictWriter
# drop rows where email is empty or lacks '@'
```

Source TSVs typically have CRLF line endings — strip `\r` from header column names AND from each value before writing to CSV. Otherwise the last column (informalIndustry) ends up as `informalIndustry\r` and downstream scripts fail to find it.
