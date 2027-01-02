# Phase 9 Cycle Log — UC-XXX

> Created at **9.1 kickoff** by the Orchestrator (one file per UC, when `phase9.enabled: true`).
> Iteration rows are appended by the Orchestrator after each **9.2 Reviewer verdict**.
> The Exit section is filled at **9.4**: everything but the merge commit before the merge
> (committed on the feature branch), the merge commit right after it (its own commit).
> A UC reopened by a change flow keeps this file: a `## Cycle N — <CI-ID>` section, rows in the
> same tables, and a `**Cycle N merge commit:**` line in Exit at its 9.4.
>
> Save as `phase9-cycles/UC-XXX-cycle.md`.

## Use case
- **ID:** UC-XXX
- **Title:** <UC title>
- **Branch:** `feature/UC-XXX-<slug>`
- **M3 pass commit:** <SHA, date>
- **Phase 9 entry:** <date>

## Gate conditions

> Copied at **9.1 kickoff** by the Orchestrator from the UC's M2 and M3
> reports: every condition that `## Dispositions` does not close. Each owner
> reports before 9.2 and the Orchestrator writes the report here, one entry per
> owner (`Developer: done `<file>``, `Tester: handed back: <reason>`, `carried`,
> `user: decided <value>`). `trace_refresh.py` lists a row with an owner and no
> report as `cycle_condition_open`; the Reviewer checks this table.

| ID | Condition | Owner | Report | Date |
|---|---|---|---|---|
| M3-C2 | <condition text> | Developer | done: `<file>` / handed back: <reason> | YYYY-MM-DD |

## E2E evidence

> With `testing.e2e.enabled: true` (the default). Filled by the Tester at the end of 9.1
> and after each 9.3 fix that changes code. 9.2 needs a passing row on the code sent to
> review and 9.4 on the commit being merged (`trace_refresh.py` `e2e_evidence_missing`);
> the 9.4 row runs the whole e2e suite (`Scope: all`).

| Date | Commit | Scope (UC / all) | Engine / images | Runner | Passed / failed / skipped | Failing TCs |
|---|---|---|---|---|---|---|

## Performance results

> Only with `testing.performance.enabled: true` and `when: every_merge`, or when a
> performance TC of this UC ran. Full results in `perf-reports/<TC-ID>-<date>.md`.

| Date | TC / NFR | Commit | p95 | Error rate | Pass |
|---|---|---|---|---|---|

## Security evidence
<!-- Only when security.enabled: true. One row per scan per merge commit (docs/iconix/templates/security-reference.md §8). -->
| Tool | Commit | Result | Findings |
|---|---|---|---|
| sast / secrets_scan / dependency_scan | <sha> | pass / fail / not configured | <count and IDs> |

## Iteration log

> One row per Developer ↔ Tester ↔ Reviewer cycle. Append; never edit
> historical entries. The cap is `phase9.max_iterations_per_uc`
> (default 5) — escalate to Architect/PO if you reach the cap.
>
> **`Reviewer verdict` column** — use ONE of the four discrete tokens
> exactly (machine-readable for `iconix-metrics` to compute Phase 9
> iteration-count distributions per UC). Optional context after a
> dash, no other prefix:
>
> - `APPROVE` — clean review; proceed to 9.4
> - `APPROVE WITH NOTES` — approved with non-blocking [INFO] findings
> - `REQUEST CHANGES` — drift findings; back to 9.3 (Developer + Tester)
> - `BLOCK MERGE` — multiple findings or NFR violations; back to 9.3
>
> Token must appear at the start of the cell. Free-text-only verdicts
> (e.g., "looks good") are an audit-trail smell and break metrics.

| # | Date | Developer state | Tester state | Reviewer verdict | Notes |
|---|---|---|---|---|---|
| 1 | YYYY-MM-DD | initial impl complete | TCs implemented | REQUEST CHANGES — 4 drift findings | see reviews/REVIEW-...-1.md |
| 2 | YYYY-MM-DD | drift fixes applied | regression re-run | APPROVE WITH NOTES | merged via PR #NNN |

## Coverage gap

> Filled by the Tester at 9.1 when `testing.code_coverage.enabled: true`
> (see `# Code coverage gate` in the Tester agent). One line on a pass;
> one row per file or class below target on a fail. Types: 1 missing unit
> test (Developer), 2 missing TC (Tester), 3 code outside the design
> (Reviewer), 4 not worth testing (user), 5 drop vs base (classified 1-3).
> Append a new block per round; never edit an earlier round.

Code coverage: pass (line N%, branch M%)

| Round | File / class | Line % | Branch % | Base % | Type | Owner | Resolved by |
|---|---|---|---|---|---|---|---|
| 1 | `<path>` | 71 | 58 | 82 | 1 Missing unit test | Developer | <commit SHA> |

## Coverage waivers

> Only the user waives a gap; the Orchestrator records it here. The Tester
> leaves waived entries out of the next run, and the Reviewer reads them.

| File / branch | Reason | Decided by | Date |
|---|---|---|---|
| `<path or method>` | <why it is not tested> | <user> | YYYY-MM-DD |

## Exit
- **Final verdict:** APPROVE | APPROVE WITH NOTES
- **Implementation merge commit:** <SHA, date>
- **Iterations used:** <N>
- **Cap hit?** No / Yes (escalated to <Architect/Product Owner>)

## Drift patterns observed (for `reviews/review-checklist.md`)
- <if any recurring patterns surfaced during this UC's Phase 9 — copy to
  the project review checklist so future UCs benefit from the lesson>

## Traceability
- UC: UC-XXX
- RB: RB-XXX
- SD: SD-XXX
- Reviewer reports: <list of REVIEW-*.md files referenced above>
- PR: <provider PR URL>
