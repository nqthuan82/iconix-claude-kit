# Milestone `<N>` Readiness — `<YYYY-MM-DD>`

> Produced by the Traceability agent at every milestone gate (M1, M2, M3).
> Save as `milestone-reports/M<N>-<YYYY-MM-DD>.md`. The Nth run of the same gate
> on the same date adds `-rN` (N ≥ 2), whatever UCs it covers; a run on a later
> date starts again without a suffix. One report per gate run, not per UC.
>
> Read by:
> - The Orchestrator: routes to the next phase only when this report's
>   Recommendation is `READY`
> - The Architect (M2 only): reviews the concurrent-touch summary
> - `iconix-metrics`: parses the Recommendation line to compute gate-failure
>   rates (`metrics-glossary.md` `gate_failure_rate`)
>
> The "Recommendation" line below is the machine-readable signal. Keep it
> exactly as `READY` or `NOT READY` (single token followed optionally by
> a parenthesized note). Don't paraphrase.

## Milestone
- **Gate:** M1 (Requirements Review) | M2 (Preliminary Design Review) | M3 (Critical Design Review)
- **Date:** `<YYYY-MM-DD>`
- **Run by:** `iconix-traceability` agent
- **Scope:** `<full project | UCs: <PREFIX>-UC-XXX, <PREFIX>-UC-YYY>` (always list the UC IDs; name only the UCs in scope in the first sentence, others after `Not in scope:`)
- **Run kind:** `first | fix | improvement | user-change`
- **Run:** `<PREFIX>-UC-XXX: N of <max>` per UC in scope (`milestones.max_revisions_per_artifact`; counted from `trace_refresh.py` `gate_runs`)

## Provenance

> From `trace_refresh.py` `provenance`: what was in force when this gate ran.
> Agent-made commits carry an `Iconix-Kit:` trailer (Git agent).

- **Kit version:** `<kit_version>` | installed agents: `<n>`, fingerprint `<12 hex>`
- **Config:** `iconix.config.yaml` at commit `<sha>` | uncommitted changes: `<yes/no>`
- **Branch / HEAD:** `<branch>` @ `<sha>`
- **Policy sources configured:** `<n>` (`policies.sources`)

## Upstream artifact health

> The Traceability agent populates this from current artifact state. Every
> count must reconcile with the relevant agent's PDR / CDR readiness
> checklist.

- **REQs:** `<total>` | orphan: `<n>` | missing downstream: `<n>`
- **UCs:** `<total>` | passing PO checklist: `<n>` | orphan UCs (no package): `<n>` | ghost UCs (no file): `<n>`
- **RBs:** `<total>` | rule violations: `<n>` | UI-dependency mirror gaps: `<n>` | downstream-consumer mirror gaps: `<n>`
- **Domain model:** entities: `<n>` | unresolved `' VERIFY:` notes: `<n>` | untyped attributes: `<n>`
- **Container mappings:** `<total>` | UCs without one: `<n>` | testability-risk containers: `<n>`
- **NFR catalog:** `<total>` | orphan (no covering ADR / mapping): `<n>` | implicit NFRs awaiting confirmation (`Origin: implicit`, `[VERIFY]`): `<n>` — list them | decision drivers: `<NFR IDs>`
- **NFR annotations:** `<total>` | UCs without one: `<n>` | NFR-list mismatches with container-mapping: `<n>`
- **Architecture artifacts:** package-map present: `<yes/no>` | integration-surface present: `<yes/no>`
- **ADRs:** `<total>` | with no upstream REQ/NFR/UC/BR ref: `<n>` | `Proposed` past M2: `<n>` | waiting for approval (`Approval needed:` set): `<n>` — list them | broken BR-NNN citations: `<n>` (migration mode only)
- **SDs:** `<total>` | drift from code: `<n>` (M3 only)
- **TCs:** `<total>` | failing: `<n>` | uncovered controllers: `<n>` (M3 only)
- **Test plan:** present at `test-plan/test-plan-<date>.md`: `<yes/no>` (M3 only)

## Gate-specific checks

### M1 only
- [ ] Every UC cites ≥1 REQ in `## Traceability`; every REQ is cited by ≥1 UC
- [ ] Every UC has basic course + ≥1 alternate course, active voice
- [ ] UCs over `use_cases.max_course_words` (`trace_refresh.py` `uc_over_one_page`) are split or carry a recorded reason — a split signal, not a blocker
- [ ] Initial domain model exists; all PO `' VERIFY:` notes either resolved or queued for M2
- [ ] Every "system invokes UC-XXX" reference matches Traceability `Invokes:` (PO rule 12); Traceability check #14
- [ ] Every UC belongs to one package overview; no orphan / ghost UCs

### M2 only
- [ ] Every UC has a robustness diagram; zero RB rule violations
- [ ] RB, domain model and package `.puml` files well-formed (Traceability check #19, `check_puml.py`), or noted "not syntax-checked" when no renderer
- [ ] Every UC has `container-mapping/UC-XXX-containers.md` with ≥1 container, ≥1 testability seam noted
- [ ] Every UC has `nfr-annotations/UC-XXX-nfr.md` consistent with the catalog
- [ ] `docs/architecture/package-map.md` exists; every UC in allocation table
- [ ] `docs/architecture/integration-surface.md` exists; every external call documented
- [ ] Every catalog NFR cited by ≥1 ADR or container-mapping (Traceability check #9)
- [ ] All PO `' VERIFY:` notes resolved (Analyst PDR readiness)
- [ ] Concurrent-touch report (`change-impact/CT-<date>.md`) reviewed; HIGH conflicts resolved or `[CT-ACCEPT-XXX]` accepted
- [ ] No blocking architectural questions open without `[Proposed ADR-XXX]`
- [ ] An architecture style ADR exists and the canonical architecture doc's `## 0. Architecture style` cites it
- [ ] **BR-NNN citation integrity** (when `docs/business-rules.md` exists): every BR-NNN cited in ADR Context resolves to an existing rule in `business-rules.md` (Traceability check #17); broken citations are M2 blockers

### M3 only
- [ ] Every UC has a sequence diagram (`sequence/SD-XXX-<slug>.puml`)
- [ ] Every controller on the matching RB has corresponding messages on the SD
- [ ] Class model has attributes + operations; no attribute-sparse entities
- [ ] SD and class model `.puml` files well-formed (Traceability check #19, `check_puml.py`), or noted "not syntax-checked" when no renderer
- [ ] Every controller has ≥1 test case; test plan complete
- [ ] No `Proposed` ADR cites a UC in scope, unless deferred in `## Dispositions` (Traceability check #20)
- [ ] Code under `src/` is skeleton only: classes and signatures from the class model, method bodies not implemented (Implementation is a separate PR)
- [ ] No `tc_course_over_limit` for a UC in scope, and no `examples_without_tc` in its `trace_refresh` row (rules another UC owns do not count), unless `## Dispositions` records the user's reason

## Concurrent-touch summary (M2 only)

> Reference: `change-impact/CT-<YYYY-MM-DD>.md`
>
> - HIGH conflicts: `<count>` (resolved: `<n>` | accepted via `[CT-ACCEPT-XXX]`: `<n>` | unresolved: `<n>`)
> - MEDIUM coordination notes: `<count>`
> - LOW informational: `<count>`
>
> Unresolved HIGH conflicts → `NOT READY`.

## Policies consulted

> Each organization policy cited by an artifact in scope (`Policies:` lines in
> REQs and ADRs, `Policies consulted` in threat models), from `trace_refresh.py`
> `policy.citations`. `none configured` when `policy_sources` is 0.

- `<code> <title> v<version> §<section>` — cited by `<artifact IDs>` | none configured | none cited

## Policy conflicts

> One row per `Policy conflict:` line in an artifact in scope (`policy.conflicts`).
> Open at M2 or later → blocker; at M1 listed only (`policy-reference.md` §3).

| Artifact | Source and owner | Conflict | Status |
|---|---|---|---|
| (none) | | | open \| closed by Dispositions row <date> |

## Blockers

> One bullet per blocking issue. Each must reference an artifact, a
> failing check above, or both.

- (none) | `<artifact-id> — <one-line issue> — <suggested fix>`

## Verdict per UC

> Only when the scope has more than one UC; delete otherwise. The
> Recommendation below is the worst verdict in this table.

| UC | Verdict | Blockers |
|---|---|---|
| `<PREFIX>-UC-XXX` | READY \| NOT READY | `<blocker IDs or —>` |

## Recommendation

**READY** | **NOT READY**

> If `NOT READY`: list the specific fixes required, in priority order:
> 1. `<fix 1>`
> 2. `<fix 2>`

## Dispositions

> Decisions taken on this report's blockers after it was written: waiver,
> deferral, accepted exception or closed. Traceability appends one row per
> decision; the Recommendation line above is never edited. A re-check is a
> new report (`-rN`), never a second verdict in this file. The next gate
> report cites these rows instead of repeating them.

| Date | Blocker | Decision | Decided by |
|---|---|---|---|
| (none) | | | |

## Traceability
- Generated by: `iconix-traceability.md` Validation checks (1-15)
- Companion artifacts referenced: `<list any change-impact, concurrent-touch, milestone-prior reports>`
- Next gate (when READY): `<M2 / M3 / Implementation merge>`
