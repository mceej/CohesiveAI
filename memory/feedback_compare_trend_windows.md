---
name: compare-trend-windows
description: "When reporting campaign/customer metrics, always present comparative windows (last 7d vs last 14d vs all-time) rather than a single number."
metadata: 
  node_type: memory
  type: feedback
  originSessionId: e1bab2c0-058f-419b-8bc3-afc1cd21aafc
---

When diagnosing customer/campaign underperformance, report metrics across **comparative time windows**, not as a single all-time figure. The point is to surface trend direction, not just static rates.

**Standard window set:** last 7 days, last 14 days, last 30 days, all-time. Compute reply rate, bounce rate, positive rate, and send volume at each.

**Why:** A single all-time number hides recent regressions. A 2% bounce rate could be 1% averaged over six months + 5% in the last week (the actionable signal). Operator explicitly flagged this 2026-05-13 during EnviroMaster SF Bay diagnosis when I led with all-time numbers.

**How to apply:**
- Always include "last 7d" and "last 14d" columns in any table comparing campaigns
- Use Smartlead `/campaigns/{id}/analytics-by-date?start_date=&end_date=` to get period-bounded figures
- Look at *delta* between recent and all-time as the diagnostic signal — not absolute level
- When the recent window is empty (brand-new campaign, < 7d old), say so explicitly

Related: [[customer-health-snapshot-design]] captures the same trend-aware framing in a Postgres schema.
