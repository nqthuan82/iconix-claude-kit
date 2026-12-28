# Governance reference (risk tiers, tracker linkage, review policy)

Loaded on demand by the Product Owner, Orchestrator, Git agent and Reviewer when `risk.enabled`, `tracker.kind` or a review policy file is set. These are kit process, not ICONIX rules: they decide who approves and where records live, never what the models contain.

## 1. Risk tiers (`risk.enabled`)

The PO sets `**Risk:**` in each UC's Metadata at M1; `uc_without_risk` blocks M1 (backlog UCs are skipped).

| Tier | When | Wizard | Gate approval |
|---|---|---|---|
| `routine` | Small change to one screen or endpoint, no new entity, no money, regulation, security or personal data, existing tests cover the area | With `risk.routine_batch_confirm`, its `[Confirmation]` items are answered with one reply; `[Decision]` items stay one by one | The user |
| `standard` | Everything else | As today | The user |
| `critical` | Money (bets, wins, payments, wallets), regulation or licensing, security-relevant, personal data, irreversible data change | Every item one by one; no batch reply | The user **and** the `risk.critical_approver` role, both named in `## Dispositions` (`User (<role>: <name>)`) |

The tier never removes an artifact or a gate (that is the separate Lightweight mode proposal). Deploys stay behind `hooks.deploy_commands` for every tier. Raising a tier is always allowed; lowering `critical` needs the critical approver.

## 2. Tracker linkage (`tracker.kind`)

- Every REQ carries `**Tracker:**` with its work-item ID (`req_without_tracker` blocks M1); a UC may carry one too.
- `tracker.source_of_truth.requirements: tracker` (e.g. Azure DevOps at SYNOT): the work item is the record. The REQ's Statement follows it; a change made in the tracker arrives as a CHANGE intake (the PO pastes or exports it into `intake/`); the kit never edits the work item's text.
- `tracker.write_back: true`: after a gate-approval commit, the Git agent offers one wizard `[Confirmation]` to post, for each REQ in the gate's scope, a comment with the gate, the commit SHA and the artifact paths, through the tracker's MCP tool or CLI. Nothing is posted without the user's yes; creating or closing work items is never automatic.
- `url_template` (`{id}`) turns IDs into links in gate reports and the traceability matrix.

## 3. Review policy (`review.policy_file`)

An optional project file (default `REVIEW.md`, from `templates/review-policy-template.md`) tells the Reviewer:
- which passes to run and in what order (bugs, security, compliance with the UC, SD and class model, standards);
- what is **Important** (blocks the merge) and what is a **Nit** (never blocks);
- the nit cap (`review.nit_cap` when the file gives none): nits beyond it are reported as a count;
- paths to skip (generated code, vendored files).

When the same finding appears in a second review (`reviews/`), the report adds `Proposed CLAUDE.md line:` for the user to accept, besides `reviews/review-checklist.md`; the Reviewer never edits CLAUDE.md. Separation of duties holds: the agent that wrote a change never reviews or approves it, and the Reviewer never fixes.
