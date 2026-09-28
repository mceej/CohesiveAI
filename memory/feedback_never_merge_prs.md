---
name: Never merge PRs — CTO reviews first
description: Operator rule — never merge PRs (including hotfixes Codex has cleared). The CTO reviews before merge; Claude only opens, updates, and hands back.
type: feedback
originSessionId: 0c560eba-94d3-41f2-9446-7e52ae2f4a72
---
Never run `gh pr merge` (or any other merge action) on PRs in any
cohesive-* repo. Open the PR, push fixes, get Codex review, summarize
findings — then stop and hand back to the operator.

**Why:** Operator's CTO reviews PRs before merge. Even a Codex-cleared
hotfix on production-broken code is not authorization to merge —
that's a separate human review step. Got told this on 2026-05-07
after I merged PR #25 in cohesive-slack-bots when the operator said
"Yes" to my own "want me to merge?" question.

**How to apply:** When a PR is ready, end the turn with the PR link
and a summary of what Codex / reviewers said. Do NOT prompt the
operator with "want me to merge?" — that question shouldn't be
mine to ask. If the operator explicitly types "merge it" or
equivalent, confirm once before running `gh pr merge`. Default for
any push to main is via PR + CTO review, never direct push and never
self-merge.
