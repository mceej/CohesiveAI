---
name: reference-streamlit-internal-scripts-repo
description: "cohesive-dev/streamlit-internal-scripts gotchas — upstream remote still exists despite CLAUDE.md claim, always pass --repo to gh pr create. Path + branch conventions."
metadata: 
  node_type: memory
  type: reference
  originSessionId: 9be6b518-b093-4ebc-9499-1cdf56bfd3ad
---

`~/Documents/Automation Projects/streamlit-internal-scripts/` — internal Streamlit ops tools (pages/va/* for VA tasks like churn, follow-ups, MailIn setup, restart jobs).

**Upstream-remote gotcha (verified 2026-05-21):** CLAUDE.md says the upstream remote (`Sven-Bo/streamlit-multipage-app-example`) was removed to prevent accidental cross-repo PRs — but `git remote -v` shows it IS still there. `gh pr create` without `--repo` flag defaulted to opening the PR against the upstream fork's parent, not cohesive-dev. Always pass `--repo cohesive-dev/streamlit-internal-scripts` explicitly when creating PRs here. (Don't blow away the upstream remote without operator approval — it's a destructive config change for unclear reason.)

Default branch: `master` (not main). Connections: Postgres via `st.connection("postgresql")`; Azure blob for scheduled-pause state; Smartlead via `clients/smartlead/index.py` (`query_smartlead` helper, api_key from `st.secrets["SMARTLEAD_API_KEY"]`).

Related: [[reference_smartlead_tag_ids]], [[project_pr21_provisioning_hardening]].
