# Phase 9 merge reference (Orchestrator 9.4 and Phase 9 exit)

Read by `iconix-orchestrator` before 9.4 Step 1 and before closing a release. The STOP points named in the Orchestrator's `<gate id="merge">` are binding; this file holds the detail of each step.

## 9.4 — Implementation merge, step by step

**Step 1 — PR confirmation (STOP)**
First fill `## Exit` of `phase9-cycles/UC-XXX-cycle.md` except the merge commit (final verdict token, total iterations used, cap-hit flag, drift patterns worth copying to `reviews/review-checklist.md`); the summary block lists it, and the user's confirmation lets the Git agent commit it on the feature branch as `[UC-XXX] Phase 9 exit: cycle log`, so the merge carries it. Then dispatch **Git** agent to prepare the PR details: branch name, detected phase (`Implementation`), template (`implementation.md`), suggested title, and requested reviewers (from `iconix.config.yaml` if set). Print a summary block:
```
## PR ready — waiting for confirmation
Branch:    feature/UC-XXX-<slug>
Template:  implementation.md
Title:     [UC-XXX] Impl: <summary>
Reviewers: <list or "none configured">
```
Wait for the user to confirm or edit before proceeding. Do NOT open the PR automatically.

**Step 2 — Open draft PR**
After user confirmation, dispatch **Git** agent to run `/iconix-pr draft` (creates a draft PR using the configured `git.pr_cli`). Print the PR URL. In local mode (no `origin`) there is no PR: steps 2–4 become one confirmed local `--no-ff` merge into the base branch, after the user confirms the tests pass.

**Step 3 — CI gate (STOP)**
Wait for the user to confirm CI is green (`validate-traceability.sh` + the project's whole test suite passes). With `testing.e2e.enabled: true`, the cycle log's `## E2E evidence` must hold a passing `Scope: all` run (the whole e2e suite) on the commit being merged, and with `security.enabled: true` its `## Security evidence` the configured scans; with `on_fail: block` and none, dispatch the Tester instead of offering the merge. Do NOT proceed to merge automatically. Print:
```
## Merge gate — waiting for CI confirmation
Confirm CI is green and the PR is approved, then reply to proceed with merge.
```

**Step 4 — Merge (manual)**
After user confirms CI green + PR approved: print the merge command for the user to run themselves (e.g., `gh pr merge <number> --squash` or the equivalent for the configured provider), and say that once they confirm it, the merge commit SHA goes into the cycle log in one bookkeeping commit. Do NOT execute the merge automatically.

**Step 5 — Exit bookkeeping**
After the user confirms the merge is done: write the implementation merge commit SHA + date into `## Exit` (a reopened UC: a new line `**Cycle N merge commit:**`, the earlier cycles' lines stay), and dispatch the **Git** agent to commit only that file on the base branch as `[UC-XXX] Phase 9 exit: merge <sha>` (the merge confirmation covers this one commit; when the base branch takes changes only by PR, on a `chore/UC-XXX-exit` branch with its PR). Never leave the cycle log uncommitted: `trace_refresh.py` lists an uncommitted one as `cycle_log_uncommitted`, which goes to the Git agent, after asking, before the next 9.1 dispatch. UC moves to "Done" phase (visible in `/iconix-metrics` snapshots).

**Step 6 — Docs sync check (non-blocking)**
Before exiting Phase 9.4, check whether public docs already exist for this UC. Grep `docs/user-guide/`, `docs/dev-guide/`, `docs/api/`, and `docs/ops/` for the footer pattern `Generated from UC-XXX` (the traceability footer `iconix-docs` writes). For each doc type with a match, print a non-blocking suggestion:

```
## Docs may be stale — UC-XXX was just modified

Existing public docs for this UC:
  - docs/user-guide/<slug>.md       (generated <date>)
  - docs/dev-guide/<slug>.md        (generated <date>)

To refresh, run:
  /iconix-docs user UC-XXX
  /iconix-docs dev UC-XXX

Skip this step if the changes were docs-neutral (internal refactors, test
adjustments, etc.). The `iconix-docs` agent will only update pages it
finds; absent pages are not auto-created here.
```

If no pages reference this UC, skip the message silently. Do not block Phase 9 exit on docs refresh — it's a follow-up the user decides.

## Phase 9 exit and the release merge

The whole batch exits Phase 9 when every UC in the M3 cohort has reached 9.4. UCs hitting the iteration cap escalate but don't block the rest of the batch. With `git.integration_branch` set, the release closes when the user says so: STOP, then the Git agent merges the integration branch into `git.default_branch` (PR, or a confirmed local merge). With `testing.e2e` or `testing.performance` enabled, first dispatch the Tester for the E2E backfill of UCs merged before E2E (`e2e_evidence_missing` "backfill" items, `e2e-performance-reference.md` §3a), then for the release smoke and the performance runs (`docs/iconix/templates/e2e-performance-reference.md` §3–5) and offer the release merge only when they pass, or the user accepts a failure under `on_fail: warn`. With `security.enabled: true` the Tester also runs `dast` (`security-reference.md` §8); with `security.signoff_role` set and a security-relevant UC in the release, the wizard asks who signed the release and when; at M2 it asks the same for each threat model (`security_signoff_missing`). With `operations.enabled: true`, dispatch the Docs agent for a runbook per container and `release-reports/<release>-deploy-checklist.md` (`operations-reference.md` §5) before offering the release merge; with `operations.handover_role` set, the wizard records who took the handover and when.
