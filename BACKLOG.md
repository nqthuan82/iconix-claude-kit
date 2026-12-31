# Backlog

Proposed enhancements to iconix-kit that are not yet scheduled for implementation.
Each entry should carry enough design context that a future session (or a different
maintainer) can pick it up without re-deriving the problem.

Status legend:
- **Proposed** — surfaced via discussion/audit; design sketch exists; not committed.
- **In design** — actively being refined; expect API/contract churn.
- **In progress** — implementation underway; tracked by version.
- **Done** — shipped; remove from backlog and reference the version that landed it.
- **Rejected** — considered and dropped; keep the rationale so it isn't re-proposed.

---

## BS trial improvement plan (packages A–F)

**Status:** Proposed (2026-12-27). Order agreed with the user: A → B → C → D, with E alongside C; F (playbook lessons) after D. Start after the BS (bookstore-bs) trial finishes.
**Origin:** hands-on BS trial, kit v1.0.137–v1.0.142. Issues 1–24 are fixed (v1.0.138–v1.0.142); issue 22 was dropped by the user (would make the kit too complex). Issues 25–40 below are open (25, 28, 30–32, 36, 37 done in v1.0.146; 26, 29, 34, 35, 39 in v1.0.147; 38 in v1.0.149; 27, 33 in v1.0.150).

### Baseline (BS trial, measured 2026-12-27 from transcripts and reports)

| Measure | Value |
|---|---|
| First UC, full pass (BS-UC-004: M2 → M3 → Phase 9 → merge, incl. first ADRs and NFR catalog) | ~$99 |
| Change to a finished UC (BS-UC-004 page field: M3 → Phase 9 → merge) | ~$40 |
| Whole trial so far (3 main sessions, 120 sub-agents) | ~$224; main session (Opus) 28 % |
| M2 READY on first run | 0 of 3 |
| Gate runs per gate | 2–4 |
| Blockers caught before code | ~18 |
| Wizard items the user answered | ≥ 91 in ≥ 11 wizards |
| Defects that escaped the gates to Phase 9 | cycle 1: 1 functional (config key), 2 design-sync, 2 missing ADRs; cycle 2: 0 drift |
| Tester reads (one UC) | 112 reads of 49 files |

### Open issues from the trial

| # | Issue | Package |
|---|---|---|
| 25 | Gate does not always refresh `traceability-matrix.md` / `orphan-report.md` (low) | A |
| 26 | No branch rule for reopening a UC already merged into the integration branch | B |
| 27 | Parallel sessions: worktree, per-UC wizard file, ID allocation across branches | D |
| 28 | Wizard file left `Status: open` after submit (low) | A |
| 29 | One-page UC check guessed from character count; needs a measurable threshold | B |
| 30 | Architect and Tester re-read files heavily; bulk-read rule only in Traceability | A |
| 31 | `check_puml.py` reports no renderer while Traceability found the local PlantUML jar (low) | A |
| 32 | Developer: add a pattern or abstraction only when the SD has a concrete problem (ADR, real variants, legacy), note why on the class model, never in the domain model (book Ch2 "Premature Patternization", Ch8 "don't overapply design patterns"); fix rule 8 whose text sits at the end of rule 9. SOLID as a full rule set: rejected (see below) | A |
| 33 | Architect: a style used inside one container (e.g. Microkernel/plug-in in a modular monolith) must have its ADR cited in `## 0. Architecture style`; in-repo plug-ins also need a plug-in loading ADR (today only `dependency_sources` role contracts/plugin triggers it) | D |
| 34 | Tester produced 148 TCs for BS-UC-001 Search Books (UC-004: 73, then 102); Tester cost $15.3 for that step. Merge variants of one rule into one data-driven TC (a table of inputs → expected); the M3 report shows TCs per UC step and alternate course so growth is visible | B |
| 35 | Anti-paralysis cap is not measurable: no agent reads `milestones.max_revisions_per_artifact`, gate reports do not show the run number, and blocker fixes, improvement rounds and user-requested changes are counted as one. BS: M2 for BS-UC-004 ran 4 times on 2026-12-25 (r3 after a user-requested alternate course) with no warning. Fix: Traceability writes `Run: N of <max>` per UC and kind in each gate report (counted by a script); on the 3rd NOT READY for the same UC the Orchestrator stops fixing and asks: split the UC, approve with conditions, narrow or defer the blocked part, or one more run with a recorded reason; an improvement round after READY needs the user's yes from the 2nd round | B |
| 36 | Gate conditions are not carried into Phase 9: M3 condition C2 for BS-UC-001 (read timeout and Frontend backstop) was approved by the user, but Phase 9.1 ran without it and only Reviewer iteration 1 caught it (A-1). Fix: at the 9.1 dispatch the Orchestrator lists the open conditions of the UC's gate reports; Developer and Tester report each as done or handed back before 9.2; Reviewer checks the list | A |
| 37 | TC status is not updated after the test code exists: 93 unit TC documents of BS-UC-001 still said "not implemented / pending" after Phase 9.1 (Reviewer T-1). Fix: the Developer sets a unit TC's status when its test body is written; `trace_refresh.py` (3a) reports TCs whose test file exists but whose status is still pending, and TCs marked done with no test file | A |
| 38 | Load and performance tests have no venue: the Tester wrote BS-TC-247..249 (BS-NFR-001/004, 300 customers, p95 ≤ 2 s over HTTP) as Type `system`, but the config has no tool, command, environment or schedule for them, so they never ran and no gate blocks a release on them. Fix in package C, item 2f | C |
| 39 | Installer target directory: CLAUDE.md shows `bash iconix-init --source . --prefix TEST --language typescript /tmp/smoke-test-project` (and `-Target` for PowerShell), but `iconix-init` takes no target argument and stops with "Unknown flag"; it always installs into the current directory. Fix: accept an optional target directory (`--target DIR` and a positional DIR in bash, `-Target` in PowerShell) or correct the docs | B |
| 40 | The CI templates the kit installs (`.github/workflows/iconix-validate.yml`, `azure-pipelines-iconix-validate.yml`) run only `validate-traceability.sh`: no build, no unit tests, no e2e or performance runs, so a green CI at 9.4 means traceability only and `## E2E evidence` / `perf-reports/` come from the agents' local runs. Fix: job templates in `templates/git-integration/github/` and `azure-devops/` that build, run the unit and integration tests, start the system under test with compose (podman or docker agent), run the e2e runner and the performance TCs, and fail the PR or release on failure. **Deferred (long term), by the user's choice on 2026-12-27; not part of any current package** | later |
| 41 | Approved artifact edited outside Claude (VS Code, terminal) goes unnoticed: gate_guard.py is a Claude Code PreToolUse hook and only sees Claude's tool calls; no git pre-commit hook, CI validator and trace_refresh.py do not compare UC/RB/SD with the gate approval. Plan: trace_refresh.py check `approved_changed_without_impact` (last commit touching the file is after the gate's approval date and no `change-impact/CI-*.md` names the UC) = blocker at the next gate; same check in validate-traceability.sh so CI blocks the merge; optional installer git pre-commit hook calling the validator (`--no-verify` stays the user's escape). Found in the BS trial 2026-12-29; to do after the UC-003 run. Fixed in v1.0.186: `gate_guard.py --check` finds an approved UC, RB, cited REQ or SD whose last change (commit, or file time when uncommitted) is after the approval that locks it, with no change-impact report naming it changed since; `trace_refresh.py` check `approved_changed_without_impact` runs it on the files changed on the branch; `validate-traceability.sh` check 6 runs it in CI; `.ci/hooks/pre-commit` (installed, enabled with `git config core.hooksPath .ci/hooks`) runs it on the staged files. |
| 42 | A wizard keeps an agent's conclusion, not its grounds: in the BS trial the hook wrongly said BS-UC-003 was approved at M2 (fixed v1.0.166), and the open wizard and analysis notes still say "needs /iconix-impact" / "reopens BS-UC-003, REQ change flow". A new session resumes the wizard as written. Plan: when the Orchestrator resumes an open wizard, re-check items that mention a change flow, /iconix-impact, "reopens" or a hook block against the current gate state (`trace_refresh.py` `gate_runs`, `gate_guard` dry run); correct and report the ones that no longer hold. Found 2026-12-29. | Fixed in v1.0.189: `wizard.py show` adds `recheck` for an open wizard: each item that states a lock or a change flow (reopens, change flow, /iconix-impact, hook, blocked, locked) with the lock state now of every UC, REQ, ADR, BR or NFR it names, from `gate_guard`'s own rules, and `holds: false` when none is locked or in an open change flow. The Orchestrator corrects such items with the new `wizard.py amend N` (the item becomes unsettled) and tells the user before resuming. |
| 45 | Architectural escalation from Phase 9 meets locked artifacts: state-machine edge e34 (Escalate → Preliminary Design, "architectural — back to Architect") sends the Architect and Analyst straight back to design, but by Phase 9 the RBs (M2), SDs (M3) and Accepted ADRs are locked by `gate_guard`, and Orchestrator 9.3 already says "Either path … follow the Type 2 flow". The REQ change flow only exits to the Product Owner (e43), so an architectural change has no scoped path that starts at Preliminary Design. Plan: `/iconix-impact <SD-ID|ADR-ID>` (already accepted) opens a change flow whose scoped pipeline starts at the Architect (and Analyst if an RB changes), skips the PO and M1, then re-runs M2 and M3; Orchestrator `# REQ change flow` gains that entry point; the state machine gets REQ Change → Preliminary Design and e34 routes through REQ Change (perhaps rename the state "Change flow"). Methodology surface: audit against Ch6/Ch9 (PDR/CDR) before changing. Found 2026-12-29 while fixing e35/e47/e48 (v1.0.169); numbers 43 and 44 are reserved for the change-flow trial on BS-UC-001. To do after the BS trial. | Fixed in v1.0.188: `# REQ change flow` gains a design change entry: `/iconix-impact <RB-ID|SD-ID|ADR-ID>` with no REQ or UC text change skips the Product Owner and M1; the Architect runs for an ADR or a container change, the Analyst for listed RBs, then M2, Developer + Tester, M3. 9.3 routes an architectural escalation there; the Type 2 flow can use it; Traceability maps an RB/SD/ADR blast radius; state machine: e34 Escalate → REQ Change, new e50 REQ Change → Preliminary Design. The state keeps its name. |
| 46 | One wizard file per checkout (`.claude/iconix-wizard.md`) records neither the branch nor the session: a second session in the same checkout, or a switch to another UC branch, can resume, overwrite or discard a wizard that belongs to other work, and lose answers already given. Fix (v1.0.173): `wizard.py` writes `Branch:` and `Updated:`; `settle`/`submit`/`done` exit 1 on another branch; the Orchestrator warns on resume when the branch differs or the wizard was updated less than 30 minutes ago; `gate_guard.py` asks before `wizard.py discard` or `open --replace` drops answered items (`hooks.wizard_ask`). Parallel UCs keep one worktree each (v1.0.150). | Wizard |
| 47 | Decision intakes do not fit the intake classes: the PO saves the user's wizard and conversation answers as `intake/<date>-decision-<slug>.md` and triaged them "like any intake", so the BS log labels them CHANGE even when no change flow ran ("edited directly … no REQ change flow", UC passed M1 only) and marks most rows "Class is the Product Owner's proposal, not confirmed by the user" against the triage STOP. Fix (v1.0.174): class DECISION, no confirmation STOP; Notes name the changed artifacts and why no change flow; a part that changes a REQ or a UC past M2 still takes the change flow (`DECISION + CHANGE`). | Intake |
| 48 | Spikes and the work between M2 and M3 had no rules, and the state-machine page described them nowhere. In the BS trial (UC-003) one Developer dispatch ran the BS-ADR-007 and BS-ADR-009 spikes one after the other for 68 minutes. After a missed pass criterion it measured five or six other designs nobody asked for. The ADR time boxes were in person-days ("1 day", "2 hours"), and the spike folder name differed from the ADR. The page's CDR panel was 365 characters long and never mentioned spikes or ADR acceptance; panels missed many packs and artifact folders. | Fixed in v1.0.175: Orchestrator gate `m2-conditions` (open M2 conditions and Proposed ADRs before a UC's first SD; one Developer per spike, in parallel; a wizard Decision per ADR; the Architect sets Accepted with the user's words); Developer `# Spike mode` (ADR folder, stop at the time box or cost cap, at most two levers labelled `Lever, not decided`, `RESULTS.md`); Architect rule 5 and the ADR template add pass criteria, folder and an agent time box; Traceability check #20 blocks M3 on a Proposed ADR; the page gets the M2 conditions sub-state, every state panel rewritten in one structure, and a page coverage warning in CI. |
| 49 | Four kit inconsistencies found while rewriting the page panels (v1.0.175): (1) the Orchestrator's REQ change flow dispatches the "Developer in change mode", but `iconix-developer.md` has no `# Change mode`; (2) the Developer says the feature branch is created "at M2 entry", while the Orchestrator and the state machine create it at M1 entry (or when a batch UC enters the Analyst); (3) the Tester names the feature file both `features/UC-XXX.feature` and `features/<PREFIX>-UC-XXX-<slug>.feature`; (4) the migration exit label says "REQs seeded", but no agent writes REQs from a migration and `promote.py` promotes only UC, RB and SD DRAFTs, and `/iconix-promote` says a UC with a promoted RB goes "to M2" although every UC passes M1 first. | Fixed in v1.0.176: Developer `# Change mode`; branch wording follows the Orchestrator; one feature file name; migration label, `/iconix-promote` text and README handoff corrected. |
| 50 | `trace_refresh.py` checked business-rule examples project-wide, and the Traceability agent tied each unconfirmed or uncovered example to any UC in scope that named its rule. In the BS trial BS-UC-003's cross-reference says "BR-010 (Cart Total) applies in BS-UC-004, which this UC invokes", so M3 for UC-003 went NOT READY on BR-010.1/010.2 (blocker B1) and the user had to waive a rule UC-003 does not own. | Fixed in v1.0.179: each UC row lists the `rules` it applies (a BR named in a sentence with another UC belongs to that UC) and its own `examples_unconfirmed` / `examples_without_tc`; M1 and M3 block on those, the project-wide lists are notes. |
| 51 | The Developer wrote logic into CDR skeletons (BS-UC-003: two Frontend controllers, two logger adapters, a Dispose body, a route with cookie handling). The M3 checklist caught it (blocker B2) and cost a second M3 run, but the Developer's workflow said only "emit code skeletons" and its CDR checklist had no line for it. | Fixed in v1.0.179: workflow step 5 says what a skeleton body may hold (a not-implemented throw; constructors storing dependencies, DI registration and config binding allowed) and the CDR checklist asks the Developer to scan for bodies that do more. |
| 52 | Test cases still grow far past the "10 per course step" rule of issue 34: BS-UC-003 got 150 TCs (basic 64 for 4 steps, alt-D 48 for 4 rows), BS-UC-001 has 95 on a 5-step basic course. The rule was a Tester self-check and an M3 note, never counted. | Fixed in v1.0.179: `trace_refresh.py` check `tc_course_over_limit` (TCs per course > `testing.max_tcs_per_course_step`, default 10, x the course's steps); it blocks M3 for the Tester unless `## Dispositions` records the user's reason. |
| 53 | The pending wizard file `.claude/iconix-wizard.md` was written with the Write tool. In E13 (v1.0.179 and v1.0.181) the main session ran `wizard.py` through PowerShell, got a denial, took it for a missing `python3` and fell back to writing the file by hand; that Write was denied too, because Claude Code asks before any Write or Edit under `.claude/`. `/iconix-next` also listed the wizard file among the files the main session writes. In a real project every such write is a permission prompt. | Fixed in v1.0.183: the Orchestrator runs `wizard.py` with the Bash tool (allowed by the installer for `.claude/scripts/*`); a denied command means telling the user which command to allow and keeping the wizard in the reply, and the file is written by hand only when `python3` is absent; `/iconix-next` says the wizard file changes only through `wizard.py`. |
| 54 | `trace_refresh.py` took a multi-UC gate report's Recommendation (the worst verdict) as every UC's verdict in `gate_runs`. In BS, BS-UC-002 at `M1-2026-12-29-r2` counted NOT READY though the report's per-UC table said READY, and BS-UC-004's M1 runs of 2026-12-27 counted NOT READY too. | Fixed in v1.0.184: a UC's verdict comes from its row in the report's `Verdict per UC` table, else from the Recommendation. |
| 55 | `trace_refresh.py` put a UC in a report's scope whenever the Scope line named it, also in "BS-UC-002 has no robustness diagram yet, so it is out of scope" (it cut only at "not in scope"). BS-UC-002 got the two M2 runs of BS-UC-003 of 2026-12-29. | Fixed in v1.0.184: only the Scope line's first sentence counts, outside parentheses and before "not in scope" / "out of scope"; the template says to name only UCs in scope there. |
| 56 | The Orchestrator asked the user to allow "M1 run 6 of 3" for BS-UC-002, a re-run the user's own change flow required (`Run kind: user-change`, not capped). It corrected itself when the user asked whether the cap was soft. | Fixed in v1.0.184: the anti-paralysis rule says never to ask leave for a user-change run, including the re-run a change flow requires; the cap applies only to a fix after NOT READY. |
| 57 | `tc_course_over_limit` (v1.0.179) flags BS-UC-001, 003 and 004, whose TCs were written before the budget; their next M3 run (after any change flow) blocks unless Dispositions records a reason. | Fixed in v1.0.185: TCs the registry dates on or before the UC's latest READY M3 run raise that course's limit to their number, so an older course keeps them but may not grow; on BS the 11 findings for BS-UC-001, 003 and 004 go away. |
| 58 | After M2 the PO recorded a new behaviour rule ("latest request wins" on the Book Details page) as a note in BS-REQ-003 and the glossary, without a change flow: `gate_guard` locks only `use-cases/` and `robustness/`. BS-TC-434 then tests a behaviour no UC sentence or acceptance criterion states. | Fixed in v1.0.185: `gate_guard` blocks an edit of a REQ that a UC approved at M2 cites unless a change-impact report citing the REQ or the UC is open; the PO keeps such a behaviour out of REQ notes and the glossary; the Orchestrator treats a behaviour no UC sentence or REQ criterion states as a `[Decision][business]` that reopens the UC. A `trace_refresh` check for a TC whose rule no UC states is not added (no reliable signal). |
| 59 | The M3 wizard proposed option (c) for blocker B1 (a separate `GET /api/books/search` route answering 405, "BS-TC-244 stays unchanged") without reading BS-TC-244's test: it asserts a single endpoint with that route text, so a plain `MapGet` breaks it. The Developer found it after the user had settled the item. | Fixed in v1.0.185: the Orchestrator offers an option that keeps another UC's TC unchanged only after reading that TC's test, and the option's details say what the test asserts. |
| 60 | `docs/business-rules.md` and the NFR catalog were not locked: a rule's examples are confirmed at M1 and become acceptance TCs, an NFR's values are confirmed at M2, yet either could be edited after M2 (in Claude or outside it) with no change flow, leaving TCs and confirmed examples apart. Both are single files holding many entries, so the lock is per entry. | Fixed in v1.0.187: `gate_guard` blocks an Edit/Write that changes or removes a rule (with its examples) or an NFR section that a UC approved at M2 applies (a rule: the UC's own `rules`; an NFR: cited by the UC or its `nfr-annotations/` file), unless a change flow names the entry or the UC; new entries are free. `--check`, `trace_refresh` and CI check 6 compare each locked entry with the file at its approval commit. Domain and class models stay unlocked: ICONIX refines them through robustness (Ch5) and sequence diagrams (Ch8). |
| 61 | Phase 9.1 (BS-UC-002, 2026-12-30): the Orchestrator went on to 9.2 while `## Gate conditions` in the cycle log still had empty Report cells (C6, the Developer half of R-1, OQ-4/6/7/14, OQ-12, C7, N-3). Its own rule forbids this. The Developer had reported most of them in its reply, but nobody wrote them into the cycle log, and the template ("the owner reports each") did not say who writes the cell. The Reviewer then blocked the merge on paperwork alone: one extra 9.2 iteration. | Fixed in v1.0.191: the Orchestrator writes each owner's report into the Report cell, one entry per owner. The new `trace_refresh` check `cycle_condition_open` lists a row with an owner and no report (done, handed back, carried, decided, waived, n/a). The Orchestrator runs it before dispatching the Reviewer and does not advance to 9.2 until it is empty. |
| 62 | 28 TC documents (BS-TC-426..453) kept the Tester's pre-M3 text "no code and no test exists yet … Planned file" after the Developer wrote their tests and set `test-matrix.md` to Pass. This was the third time (UC-004 cycle 2, UC-001 cycle 1, UC-002 cycle 1). Implementation state was kept in two places, and `trace_refresh` compared only the matrix with the code. | Fixed in v1.0.191: a TC document holds no implementation state (Tester); the test file and status live only in `test-matrix.md`. The new `trace_refresh` check `tc_doc_stale` lists a TC whose test exists while its document still states a plan. The Tester clears it at 9.1, the Developer's unit TCs included, and the Orchestrator checks it before 9.2. |
| 63 | BS-UC-002 passed M3 with a design that broke package-map rule 3: the class model and BS-SD-004 have WebAPI use the Catalogue Domain types `BookDetails` and `Availability`, where the rule allows only Application types. Only the architecture test caught it, at 9.1. The user widened the allow-list (option b); the other option would have reopened the locked SD. | **Done v1.0.198.** The package map gets `## Dependency rules (checked)` (From, May use, Must not use, exact-class exceptions as globs over the class model's package names). `trace_refresh.py` `package_rule_violation` checks class-model relations, public attribute types, SD messages, message types, operation return types and what a result type exposes; it blocks M3 (Traceability check #21; owner Developer, widening needs the user's decision). `package_rules_missing` is a note. On a BS copy with the rules written as a table it finds exactly `GetBookDetailsEndpoint (WebAPI) uses BookDetails (Backend.Catalogue.Domain)` for BS-UC-002, through `LoadBookDetailsResult`, and nothing once the user's three-type exception is listed. Theory audit: Ch9 #6 and #3; kit extension, no row changes status. |
| 64 | E2E is off by default (`testing.e2e.enabled: false`), so a UC counts as done on in-process tests alone. BS-UC-002 merged with no test run on podman: its system TCs ran in-process (`WebApplicationFactory`, SQLite file), and its container TCs (BS-TC-473 container part, BS-TC-423/424 load) were carried to R1. The user's rule (2026-12-31): the Developer cannot call the work done before the E2E tests pass, because in-process tests do not show that the UC works in reality; the release smoke on the pipeline only re-checks the deployment environment. The kit also does not say what happens to a system TC's in-process test when E2E is switched on (one TC, two implementations), or how UCs merged before E2E get their E2E tests. | **Done v1.0.196.** User decision 2026-12-31: E2E is part of done. `testing.e2e.enabled: true` by default for new projects (the upgrade keeps an existing `false` and reports MEDIUM); the Tester runs the UC's system and acceptance TCs against the release build in containers at the end of 9.1 and after each code fix, one implementation per TC; `trace_refresh.py` `e2e_evidence_missing` blocks 9.2 and 9.4 (no passing run on the current code; a merged UC with no run is listed for backfill on `test/e2e-backfill-<release>`); the Architect names the container files in the mapping's `## Runtime (E2E)`, the Developer writes them in 9.1; the release smoke re-checks the deployment (`release_base_url`). Theory audit: Ch12 Table 12-1. On BS: switch it on, then D3 (no production Frontend host) and the backfill of UC-001, UC-002, UC-004 come first. |
| 65 | After the BS-UC-002 merge (`c7d9536`) the Orchestrator filled the cycle log's `## Exit` section but left it uncommitted on `RC/R1`. | **Done v1.0.197.** At 9.4 the Orchestrator fills `## Exit` except the merge commit before step 1 and the Git agent commits it on the feature branch (`[UC-XXX] Phase 9 exit: cycle log`), so the merge carries it; after the merge it writes the merge SHA and commits only the cycle log on the base branch (`[UC-XXX] Phase 9 exit: merge <sha>`; PR-only base: a `chore/UC-XXX-exit` PR). `trace_refresh.py` `cycle_log_uncommitted` lists a merged UC's log left uncommitted; it is committed before the next 9.1 dispatch. |

### Package A — stability and cost

**Status:** Implemented in v1.0.146 (3a, 3b, 3c, 4a, 4c, issues 25, 28, 30, 31, 32, 36, 37). The cost and read targets are measured on the next trial UC.

Methodology-neutral; no matrix status change expected.
- **3a** `scripts/trace_refresh.py`: rebuild the matrix and orphan report from the registry and artifacts; Traceability calls it at every gate (issue 25).
- **3b** `scripts/wizard.py open|settle|submit|done`: the Orchestrator never edits `.claude/iconix-wizard.md` by hand (issue 28).
- **3c** One renderer lookup in `_common.py`: `tools.plantuml_jar` config → `PLANTUML_JAR` → local jar → `plantuml` on PATH; every agent uses `check_puml.py` (issue 31).
- **4a** Bulk-read gate in Architect, Tester, Developer: read each file once, batch reads in one REPL script (issue 30).
- **4c** Gate recheck mode: a re-run checks the previous blockers and the changed files only, not the full check set.
- Issue 32 (Developer wording + rule 8 fix).
- Issue 36: open gate conditions listed at the 9.1 dispatch, each closed before 9.2 (Orchestrator lists, Developer/Tester report, Reviewer checks).
- Issue 37: Developer updates unit TC status with the test body; `trace_refresh.py` flags status/test-file mismatches.
- Target: first UC < $60, change < $25, reads per unique file < 1.5.

### Package B — wizard

**Status:** Implemented in v1.0.147 (1d, 5a–5d, issues 26, 29, 34, 35, 39). The "≤ 3 items to answer per step" target is measured on the next trial UC.

- **1d** Impact preview: an item whose answer changes an approved REQ or UC says so ("⚠ reopens BS-UC-004, REQ change flow") and offers the option that does not reopen it. Owner: Orchestrator, using the `/iconix-impact` analysis.
- **5a** Item kinds: `Decision` (business, scope, REQ, ADR; must be answered) vs `Confirmation` (proposed, low risk, reversible).
- **5b** Config `wizard.auto_confirm: none|low`: with `low`, Confirmations are applied and shown as "✓ applied, `edit N` to change".
- **5c** Label who should answer: `[business]` / `[technical]`.
- **5d** Each Decision carries one line "if you choose otherwise".
- Issues 26, 29, 34, 35, 39.
- Target: ≤ 3 items to answer per step; no wrong decision caused by an auto-applied item.

### Package C — business correctness and end-to-end

**Status:** Implemented in v1.0.149 (1a–1c, 1e, 2a–2f, 4b, 4d; issue 38). The targets are measured on the next trial UC with e2e and performance switched on.

Methodology surface: needs the theory audit (Specification by Example is an extension beyond the book; cite the Ch3 and Ch12 rows).
- **1a** PO: every business rule has ≥ 2 concrete examples (input → expected), ≥ 1 an edge case, confirmed by the user at M1; `## Examples` in `templates/req-template.md`.
- **1b** Tester: each example becomes an acceptance TC with the same input and expected result, citing the example ID.
- **1c** Traceability: BR without examples blocks M1; example without TC blocks M3.
- **1e** PO: one-page business review per UC at M1 (no design terms), `templates/business-review-template.md`.
- **2a** Config `testing.e2e` (off by default): `runner`, `start_command`, `base_url`, `on_fail: block|warn`; both installers and smoke tests.
- **2b** Tester runs system/acceptance TCs against the running app when e2e is on.
- **2c** Orchestrator: 9.4 merge needs e2e pass evidence in the cycle log.
- **2d** Reviewer: every RB boundary has a production caller (not a test); else `[DRIFT]`, or `[INFO]` naming the UC that will wire it (BS I-1, HomePage).
- **2e** Release smoke: run the whole e2e suite once on `RC/<release>` before the release merge.
- **2f** Performance tests (issue 38). Config `testing.performance` (off by default): `tool` (e.g. k6, NBomber, JMeter, Locust), `command`, `environment`, `when: before_release | nightly | every_merge`, `on_fail: block|warn`. New `## Type: performance` for TCs derived from an NFR fitness function (no longer filed as `system`). **Default environment: containers** (`environment: container`, `container_engine: auto` → podman if present, else docker): the system under test is started from the project's container files (compose file or Dockerfile per container in the container mapping) with the release build and the seeded data the NFR names; the load client runs in its own container (e.g. the tool's official image), so it never shares CPU with the system under test. The Tester writes the load script for the chosen tool; with no tool set, the Tester asks in a wizard instead of leaving the TC unrunnable. The release gate (with 2e) blocks when an NFR's performance TC has not run or failed; the result (p50/p95/p99, throughput, failures, engine and image versions) goes into the cycle log or a `perf-reports/` file. Both installers and smoke tests.
- **4b** Developer and Tester self-check against their M3 checks before handoff.
- **4d** Spike limits: the ADR names the question, a time box and a cost cap.
- Target: REQ changes after M2 halved; e2e pass before every merge; 0 unwired boundaries without an owner; every load-bound NFR has a performance TC that ran before release.

### Package D — extension packs

Each pack is off by default: config + template + owner agent + gate check; reference files loaded only when on.
- **6a Security** — plan agreed 2026-12-28, implemented in v1.0.151 (not yet tried on a project).
  - **Three layers.** (1) Kit baseline from public standards, in `docs/iconix/templates/security-reference.md`: STRIDE threat model, OWASP ASVS requirement chapters (level from config), OWASP Top 10 and CWE Top 25 for review; optional extra standards (PCI DSS, GDPR). (2) Organization policy as consulted sources configured per project (`security.policy_sources`: file, url or mcp connector, e.g. OCDS), never written into the kit; the agents cite each source by code, title and version and report conflicts to its owner. (3) Project switches in `iconix.config.yaml`. The stricter of baseline and policy wins.
  - **Flow.** M1: PO marks each UC `Security relevant: yes|no — reason` per `security.relevance_rule` and writes security REQs for relevant UCs. M2: Architect writes `threat-models/<PREFIX>-UC-XXX-threats.md` (STRIDE threats → controls or accepted risks); a new security pattern gets an ADR; with `security.signoff_role` the wizard records who signed and when (the kit never signs). M3: Tester writes `Type: security` TCs, one per control; no production data in tests. Phase 9: Reviewer check 9 Security; tool evidence (SAST, secrets scan, dependency scan) at 9.4 and DAST before release.
  - **Checks** in `trace_refresh.py`: `uc_security_unclassified` (M1), `threat_model_missing`, `threat_without_control`, `security_signoff_missing` (M2), `security_tc_missing` (M3).
  - **User decisions (2026-12-28):** ASVS level 1 by default; the organization profile is copied into each project's `iconix.config.yaml` (no shared profile file); threat models are markdown in the repo (allowed by SYNOT DEL-DIR-001 §4.11); all three steps (core, policy sources, tool evidence) in one go, then the whole kit is evaluated on one BS use case.
  - **SYNOT sources read for the plan (OCDS, read-only):** SEC-DIR-011 v1.2 (requirements categories §4.1, threat modelling §4.2, secure coding §5, environment separation §6, SAST/DAST/dependency scan §7.1), DEL-DIR-004 v1.2 (§3.7 Security Relevant definition, Security Officer signs threat models), DEL-DIR-005 v1.1 (§4.2 pre-merge gates incl. SonarQube and secrets scan, §4.9 secure coding), SEC-PRC-029 and DEL-PRC-074 (both draft). These go into the BS project's config, not the kit.
- **6b UX** — plan agreed 2026-12-28. Completes the book's prototype/storyboard guidance (Ch3 #6, Ch4 #3); low-fidelity sketches to check the UC, full visual design stays with the designer (linked only). OCDS has UI/UX Designer roles but no UX policy, so at SYNOT the baseline applies.
  - Config `ux`: `enabled`, `format: salt | markdown`, `design_link`, `accessibility: none | wcag-2.2-aa`.
  - M1 (PO): one `ui-sketches/<PREFIX>-UC-XXX-<screen>.puml` (PlantUML Salt, checked by `check_puml.py`) per screen the UC names, citing the UC steps; shown in the business review. M2 (Analyst): every screen boundary on the RB has a sketch; field names match entity attributes. Tester: with WCAG on, automated accessibility checks (e.g. axe) in the e2e run (package C containers). Reviewer: implemented boundary matches its sketch (`[DRIFT]`).
  - Checks: `boundary_without_sketch`, `sketch_without_uc`. Template `ui-sketch-template.puml`.
  - **User decision:** with the pack, matrix Ch3 #6 and Ch4 #3 move from 🚫 to ⚠️ (supported when enabled).
- **6c Data migrations** — plan agreed 2026-12-28. Evidence: BS-ADR-006 had to drop the R1 database by hand. Wording: "data migration" (database schema and data) is not the `iconix-migration*` agents, which reverse-engineer existing code; keep the two apart in every text.
  - Roles: Architect chooses the strategy (ADR `## Data evolution`: change, backward compatibility, expand/contract steps, backfill, rollback or forward-fix, downtime); Developer writes the migrations (UC-ID in the name, under `data_migrations.dir`, never drop the DB instead of migrating, never edit a released migration); Tester writes `Type: migration` TCs (run from the previous release's schema with seed data, data kept, rollback or forward-fix works) on a DB in a container; Reviewer flags an entity change without a migration and an edited released migration as `[DRIFT]`. The production run is not the kit's: at SYNOT it belongs to the Production Release Manager (OPS-DIR-005, DEL-DIR-007); the kit hands over the plan, scripts, tests and the deploy checklist (6d).
  - Config `data_migrations`: `enabled`, `tool` (EF Core, Flyway, Liquibase, Alembic…), `dir`, `strategy: expand-contract`, `rollback: down | forward-fix`, `seed_dir`, `large_table_rows` (e.g. 10 000 000).
  - Baseline: expand → backfill → switch reads (behind a flag) → contract in a later release; a schema change works with both the old and new code version.
  - **Large tables** (above `large_table_rows`): the ADR adds a **Volume** block (estimated rows, which operations lock, online DDL or not, batched backfill, rehearsal plan, verification). Methods: online DDL (SQL Server `ONLINE = ON`, metadata-only `ADD COLUMN` with a default, PostgreSQL `CONCURRENTLY`, gh-ost/pt-osc for MySQL); backfill in key-range batches, resumable from a checkpoint, idempotent, throttled, separate from the deploy; new writes fill the column from the release that adds it; a constant default is metadata-only on current engines (no backfill), a value derived from the same row can be a computed column; a backfill is a separate resumable job with its own runbook, not a deploy-time migration (tools such as EF Core run migrations in one transaction at deploy); dual-write or CDC for restructuring; rehearsal on a production-sized anonymised copy; forward-fix preferred, backup or point-in-time restore before the run; row-count and checksum verification before contract. Tester adds a `rehearsal` TC on generated large data and checks the time against the ADR.
  - Checks: `migration_without_uc`, `migration_without_tc`, `entity_change_without_data_evolution`. Templates: `## Data evolution` in `adr-template.md`, `data-evolution-template.md` (per release).
- **6d Operations** — plan agreed 2026-12-28. The kit writes the delivery-side records; after handover operations belong to Operations (at SYNOT the COO line). OCDS sources for the SYNOT config: OPS-DIR-006 v1.3 Service Performance and Monitoring, OPS-DIR-007 v1.2 Service Reliability Engineering, DEL-DIR-007 v1.2 Release Management, OPS-PRC-004 Operational Readiness and Go-Live Gate (draft), OPS-PRC-029 Deployment-Reliability Golden Path (draft), OPS-DIR-002 Service Incident Management.
  - Config `operations`: `enabled`, `observability: {logs, metrics, traces}`, `deploy.strategy: rolling | blue-green | canary`, `runbook_dir`, `handover_role`.
  - Baseline: golden signals (latency, traffic, errors, saturation), SLOs from NFRs, health checks, structured logs, a common runbook layout.
  - M2 (Architect): each NFR in `nfr-annotations` gets a Signal (metric or log, threshold, alert, SLO); container mapping names the health endpoint. Phase 9: Developer emits the declared signals; Reviewer checks (`[NFR]`). Release (Docs agent): `docs/operations/runbook-<container>.md` and `release-reports/<release>-deploy-checklist.md` (including 6c steps and rollback). Orchestrator: the release gate needs both; with `handover_role` the wizard records who took the handover and when.
  - **OpenTelemetry baseline (user decision 2026-12-28):** `operations.observability.standard: opentelemetry` (OTLP exporter, collector and backend per project, never installed by the kit). M2: backend and sampling ADR; container mapping names the health endpoint and W3C trace context (`traceparent`) at every process boundary; each NFR Signal uses OTel semantic conventions. Phase 9: Developer instruments with the OTel SDK or auto-instrumentation, logs carry `trace_id`/`span_id`, no personal data in span or log attributes. Tester: `observability` TCs run the system in containers with an OTel Collector exporting to a file and check span, metric and log names, attributes and trace continuity across containers. Reviewer: a declared signal not emitted, or sensitive data in telemetry. Release: runbook names dashboards, alerts and trace queries.
  - Checks: `nfr_without_signal`, `container_without_runbook` (release). Templates `runbook-template.md`, `deploy-checklist-template.md`. Feeds F6.
- **Shared policy mechanism (F10, user decision 2026-12-28):** move `security.policy_sources` up to a top-level `policies.sources` (each entry `kind`, `path`/`url`/`server`, `refs`, `use_for: [security, data, operations, ux, requirements, design, release]`); `security.policy_sources` stays readable for backward compatibility. One reference file holds the shared rules (stricter wins, conflicts to the owner, read-only, cite code, title, version and section).
- Issues 27, 33: done in v1.0.150 (worktree per session, `ids.py next` reads every branch and worktree; ADR for a style inside one container and for plug-in loading). 6a done in v1.0.151; 6b–6d open.

### Package E — kit regression evals (alongside C)

- **3d** Freeze a small fixture project (BS UC-004 intake and state at M1/M2/M3) under `evals/`; `tools/run_eval.py` runs the kit twice per major release and compares gate verdicts and mandatory checks. Manual before release (~$20–30 a run), not in CI.
- **3e Code Mode A/B:** run the same fixture with Code Mode on and off (2 runs each, to M3, ~$80–120) and compare first-pass gate rate, missed updates of dependent artifacts (e.g. BS B1–B4: SD message, TC citation, stale counts), cost and reads per file. Question from the BS trial: do partial script outputs (preview, slice) make agents miss parts of long files? Code Mode was on for 128 of 130 BS sub-agents, so the trial has no control group.

### Package F — lessons from Anthropic's AI-native SDLC playbook (after D)

**Source:** "The AI-Native SDLC Playbook" (Louis Claxton, Anthropic, PDF, 54 pages; read in full 2026-12-27) and the companion article "The path to an AI-native SDLC" (claude.com, 2026-12-17; only its web summary read). Page numbers below are the PDF's.
**Summary of the comparison:** the playbook is strong on operations and governance: hooks and managed settings as the deterministic layer behind advisory skills, worktrees, a self-verification loop, continuous evals, AI review with a REVIEW.md policy, a headless Maintain loop, and leading/lagging metrics read from git for every play. It gives no design method: requirements and design are one `spec.md` produced in one session (p. 15–17). The kit is strong on the ICONIX analysis and design method and ID traceability. Already covered elsewhere: worktree per parallel session → issue 27 (D); fresh-context verifier → Reviewer and Traceability; an app-running verifier → package C (2b, 2d).

- **F1 Hooks behind the gates.** "A skill is a control, though an advisory one … The skill makes violations rare and the hook makes them close to impossible" (p. 26). Today `iconix-init` installs no hooks or settings into the project. Ship an opt-in `.claude/settings.json` + `.claude/hooks/` set:
  - build-time guardrails (p. 27): block edits to artifacts of an approved gate (`use-cases/`, `robustness/`, `sequence/`, `adrs/` with status Accepted) unless a change flow is open in `change-impact/`; block edits to generated paths;
  - protect the feedback loop (p. 32): during a Phase 9.3 or `/iconix-bug` fix task, block the Developer from editing Tester-owned test files, so a fix cannot weaken its check;
  - design–code sync (p. 20, "update plan.md in the same commit … consider a hook"): at `git commit`, warn when `src/` changed and the class model or SD of the same UC did not;
  - approval gates (p. 40–41): `ask` before a merge into `git.default_branch` or a production deploy; block `git commit` when `validate-traceability.sh` fails; every block prints its reason and the route to approval;
  - team hooks in `.claude/settings.json`, and a note for organizations to move non-negotiable ones into managed settings (p. 40, 42).
- **F2 Recommended permissions.** Ship an allow list for the kit's own safe inner loop (`python3 .claude/scripts/*`, the configured build/test/lint commands, `git` read commands) and a deny list for secrets (`.env*`), so sub-agents do not stall on prompts and the deny list does not turn into "prompt fatigue" (p. 42–43). Ties to the Code Mode permission note (v1.0.116).
- **F3 Continuous evals for the kit's own configuration** (p. 34–35), growing package E: 20–50 real tasks from trial defects (issues 1–33), each a prompt plus checks (gate verdict, mandatory checks, IDs, files); run non-interactively on every PR that touches `agents/`, `commands/`, `templates/`, `scripts/` and nightly; a pass-rate drop blocks the merge; every defect found in a trial or a real project becomes a new eval. Needs an API key with an eval budget in CI.
- **F4 Metrics read from git, per play** (each play's "How to measure it"). Add to `iconix-metrics`:
  - intake survival rate (p. 13): intakes the PO accepts into a UC vs closes;
  - requirements rework after build starts (p. 17): REQ/UC commits dated after the UC's first SD or code commit;
  - first-pass rates (p. 21, 33): gate READY on first run (BS: M2 0 of 3), Phase 9 merged after one iteration, CI first-pass success;
  - rework cycles per change and whether the merged code still matches the class model and SD (p. 21);
  - defects caught before merge vs escaped (p. 39) and time from a found defect to a regression TC or eval (p. 35);
  - cost per UC (kit addition; not in the playbook).
- **F5 Risk tiers and autonomy.** The PDF ties autonomy to risk: higher-risk specs and plans go to a tech lead or architect (p. 16, 20); auto mode becomes the default "for routine work: a tight spec.md, a small blast radius, and code the tests already cover" (p. 21); deploy autonomy is tiered per environment, dev free, production behind a human gate (p. 45). For the kit: a per-UC risk class (e.g. `routine | standard | critical`, set by the PO at M1, critical for money and regulation) that decides how many confirmations the wizard asks and who must approve gates; merge with the "Lightweight mode" entry below. The crawl/walk/run wording comes from the companion article, not the PDF; verify before quoting it.
- **F6 Maintain loop into `intake/`** (p. 48–51). Detection stays deterministic (a version-controlled script and `bands.yaml`, rolling baseline, Western Electric rules); tiers log → diagnose read-only → propose a PR or a pre-approved runbook; the diagnosis is written as an intake in the kit's intake format; the PO triages (fix now, schedule, dismiss; dismissals tune the bands); every shipped fix adds a regression TC or eval. Today `/iconix-bug` covers the manual half.
- **F6b Scheduled Maintain run (proposed 2026-12-28, not decided).** `maintain_detect.py` (v1.0.156) does not run by itself: a person or a scheduled job exports signal samples from the backend and runs it. Options: (a) a scheduled pipeline template (Azure DevOps first, GitHub Actions second) with a backend-specific export step (e.g. Prometheus `query_range`, Elastic, Datadog) and a step that commits the `signal` intakes on a branch and opens a PR for the PO; (b) a Claude Code scheduled task. Open points: the kit has so far never called a monitoring backend (6d principle), credentials live in the pipeline, the export step differs per backend, and it is close to issue 40 (CI jobs, deferred long term). Decide with the first real backend (BS trial or a SYNOT product).
- **F7 Review policy file** (p. 37–39). Let the Reviewer read an optional project `REVIEW.md` (passes: bugs, security, compliance with the UC, SD and class model; what is Important vs a Nit; a nit cap; paths to skip). When the same finding appears a second time, propose a line for the project's CLAUDE.md, not only `reviews/review-checklist.md` (p. 23, 38). Keep separation of duties: the agent that wrote the code never approves it (p. 39); the Reviewer already never fixes.
- **F8 Source of truth and tracker linkage** (sidebar p. 22). SYNOT keeps work items in Azure DevOps. Minimum bar: every REQ/UC carries its tracker record ID, and the record carries the commit SHA of the artifact; config `tracker: { kind: azure-devops, project: … }`; optional MCP write-back in the same session. Declare per artifact which system is the source of truth.
- **F9 Approval trail and policy versions** (p. 7, 17, 46). The chain of commits records who asked, what the agent produced and who approved it. Gate approval commits and reports already name the user decision; add the kit version and the config/skill versions in force to each gate report, and keep agent-made commits distinguishable from human ones.
- **F10 Organization policies as inputs at design time** (p. 15–17). Let PO and Architect load the organization's policy sources (skills, or a config list such as OCDS documents for SYNOT) while writing REQs and ADRs, and flag every conflict with its policy owner before M2. Overlaps package D (6a security); design both together.

**User decisions (2026-12-28):**
- F1: hooks block by default (not warn) and are installed by `iconix-init` (not opt-in); every block prints its reason and the route to approval.
- F3: level A — run the eval suite by hand before each kit release, on the user's own Claude plan; no API key in CI for now. Level B (a few fast evals per PR, the full suite nightly, needs an Anthropic API key as a CI secret, about $50–250 a month) when SYNOT provides a key. One eval = a fixed small project in a known state + a headless `claude -p` run + automatic checks on the result; sources are the trial defects (issues 1–40); about $0.5–3 per eval.
- F8: Azure DevOps is the source of truth for requirements; REQ/UC carry the work item ID, the work item carries the artifact commit SHA; write-back through the azure-devops MCP only when enabled.
- F10: shared `policies.sources` (see package D).

**Status:** wave 1 (F10, F9, F2) done in v1.0.153; wave 2 (F1, 6c) done in v1.0.154 (Windows bash fix v1.0.155); wave 3 (6d with the OpenTelemetry baseline, F4, F6) done in v1.0.156; wave 4 (6b, F5, F7, F8) done in v1.0.157; F3 level A (runner, bookstore fixture, six cases) done in v1.0.158 — the first real run is the user's to start — F5 sets approvals and confirmations per risk tier but removes no artifact or gate, so the Lightweight mode proposal stays open — bands are JSON (`operations/bands.json`), not YAML, to stay stdlib-only — F1's design–code sync warning at commit was left out (Phase 9 commits change `src/` alone by design; the Reviewer's drift checks cover it), and 6c's `entity_change_without_data_evolution` became `migration_without_adr` (entity changes without a migration are a Reviewer `[DRIFT]` finding); wave 0 (BS evaluation) not run yet, by the user's choice.

**Order agreed (2026-12-28):** 0) evaluate the kit on one BS UC; 1) foundation F10, F9, F2; 2) F1 hooks, 6c; 3) 6d, F4, F6 (F6 needs 6d signals); 4) 6b, F7, F5, F8; 5) F3 with package E. Each wave ends with one BS UC run compared with the baseline.

### Validation after each package

Run BS-UC-002 or BS-UC-003 (untouched) and compare with the baseline table above.

### Rejected alternatives

- **SOLID as a full rule set** (2026-12-27): the kit already covers its useful parts (SD-driven allocation, DI interfaces with a reason, package dependency rules and fitness functions, god-class check); the book does not name SOLID; a "apply SOLID" instruction makes agents add interfaces and speculative abstractions, against the UC-driven design and the traceability chain. Revisit only when a trial shows a concrete L or I violation, and then add one Reviewer line for it.
- **Design pattern catalogue in the Developer prompt**: models already know GoF and PoEAA; a catalogue costs tokens without adding knowledge. Issue 32 adds only the over-application guard.
- **Issue 22** (dropped by the user): would make the kit too complex; upgrade by the normal installer + `/iconix-upgrade` path.

---

## Progress report — `/iconix-report`

**Status:** first version shipped in v1.0.192. Asked for during the BS trial (2026-12-31): reviewing and approving through the phases was hard to follow from chat and files alone.

**What it is.** `scripts/progress_report.py` (stdlib only) writes one self-contained HTML page, `iconix-progress.html`, kept out of git by the installer. `/iconix-report` runs it; no agent.
- **Overview.** A table of UCs × steps: requirements and use case, M1, preliminary design, M2, detailed design and tests, M3, 9.1, 9.2, 9.3, 9.4. Colours mark done, done with no recorded approval, in progress, not needed (9.3 when the first review approved) and not reached.
- **One UC.** Its steps as a flow. A step not reached is greyed out and cannot be opened. A done or current step opens:
  - its description;
  - the gate verdict and the report that holds the approval;
  - its artifacts with their content (Markdown rendered; PlantUML as SVG when Java and plantuml.jar are present).
- **Changes since approval.** Each artifact is compared with the commit of the UC's latest approved gate report. The badge is unchanged, changed (with the diff), new, or approved artifact changed (red, for `use-cases/`, `robustness/`, `sequence/`, `requirements/` and `adrs/`).
- **Languages.** EN/VI switch for the interface. Artifact content is shown as written.
- **Links.** `#uc=<UC-ID>&step=<step>&lang=vi` opens one step.
- **Change loops (v1.0.193).** Below the steps, as on the state machine page:
  - **REQ change:** the `change-impact/CI-*.md` reports whose "Changed artifact" line names the UC. UCs reached only through the blast radius are not counted. An open report makes the loop the UC's current step.
  - **Bug triage:** `reviews/REVIEW-*-bug-*.md` whose `## Bug triage` block names the UC (Type 1 or Type 2), and `bug-reports/` files naming it, untriaged while no triage review cites them.
  - The overview gets one column per loop with its count.
  - Concurrent-touch reports (`CT-*.md`) that name the UC in their header are listed under M2.
- **Change flows and bugs as rows (v1.0.194).** A second table gives each change-impact report and each bug its own row with its own steps:
  - **Change-impact report:** Input → Impact analysis → M1 (skipped for a design change) → M2 → M3 → Closed.
    - The re-run gates are the gate reports of the affected UCs inside the report's time window (first commit → closing commit; dates when git does not know the files).
    - A closing reason that names gates marks the others "not re-run".
    - A report with no Status line (older kit) shows "cannot tell".
    - "Artifacts this flow changed" compares the report's affected files between the commit before the report and the closing commit.
  - **Bug:** Bug report → Triage, then:
    - Type 1: 9.3 → 9.2 → 9.4, from `bugfix/T1-<slug>` branches, merges and the bug-fix verification review;
    - Type 2: the change-impact report that cites the bug → Closure (`## Closure` in the report).
  - **Limit:** Phase 9 of a change flow is not shown in the flow's row. The kit keeps no cycle log per change flow, so it goes on in the UC's own row. If the kit later writes one, the row can show it.
- **Artifact translations (v1.0.195).** The page shows `translations/<lang>/<artifact path>` next to the original, with a button back to the original and an "outdated" mark once the original's sha256 differs from the one in the translation's first line.
  - The script only lists (`--translate-list <lang>`, with a token estimate) and stamps (`--translate-stamp`); it never translates.
  - `/iconix-report --translate <lang>` has the session translate the listed files after asking, keeping IDs, paths, code, PlantUML and Gherkin keywords unchanged.
  - `translations/` is committed with the artifacts.

**Where the state comes from.** No state file of its own, so nothing to keep in step:
- `milestone-reports/`: the gate verdict and the user's approval in `## Dispositions`, read through `gate_guard.gate_state`;
- `phase9-cycles/`: iteration rows and the Exit merge commit;
- git.

This is why it also runs on projects made with older kit versions (`python <kit>/scripts/progress_report.py --root <project>`). A gate whose approval it cannot find shows "done (approval not recorded)" when later work exists.

**Which artifacts a step shows:**
- `use-cases/`, `container-mapping/`, `nfr-annotations/`, `edge-case-reports/`, `features/`, `phase9-cycles/` and `reviews/`: by the UC number in the file name.
- Test cases, robustness and sequence diagrams: by the UC they are written for (the `**Use Case:**` line, else the first UC ID in the file).
- REQs: those the UC cites.
- ADRs and other notes: by citation.
- Domain model, glossary, class model and test matrix: for every UC.

**Later (not built):**
1. **Artifact translation.** An optional `--translate vi` that calls an agent and caches each translation keyed by the source's sha256, like `docs/vi/`. It would always carry the label "translation, the original is authoritative". It needs an LLM, so the report would no longer be deterministic and would cost tokens.
2. **Project-level steps.** The release gate (release smoke, performance runs, deploy checklist) and M1 batches, as their own row.
3. **Orchestrator refresh.** The Orchestrator could rebuild the page after each approved gate and each 9.4 merge. It was left out of v1.0.192: the page is several MB, a run takes about 20 s on BS, and `/iconix-report` is enough for now.
4. **Review notes on the page.** A note box per artifact, exported to a file that the Orchestrator reads. Approval itself stays in the wizard, so that decisions are recorded in one place.

## LikeC4 architecture model — `/iconix-c4` and agent `iconix-c4`

**Status:** Proposed (2026-12-30). Deferred by the user until the BS trial goes on; start with the two open questions below.
**Origin:** design discussion, 2026-12-30. The C4 work in the kit today is "C4-flavoured" markdown only: L1 in `system-architecture.md` §1 and §4, L2 in §2–3 with `architecture.containers` and the `containers_confirmed` gate, L3 in `docs/architecture/package-map.md`, L4 in the class model and SDs. There are no C4 diagrams. The user wants a LikeC4 model laid out like an internal company reference project (path kept out of this public file).

### Idea

A standalone command run by a standalone agent. It writes a LikeC4 project to `architecture-c4/` only when run, generated one way from the ICONIX artifacts.

- **Single source of truth.** The markdown and `.puml` artifacts stay the source; the `.c4` files are derived from them, the way `docs/` is derived from the UCs. Nothing in `architecture-c4/` is locked, gated or traced.
- **Outside the pipeline.** Not run by `/iconix-next`, no gate, no STOP. Orchestrator, Architect and Traceability do not change. At most, `trace_refresh` adds a non-blocking "c4 stale" note.
- **Node only here.** `npx likec4 validate` runs when Node is present. Without Node the model is still generated and the validate step is skipped.
- **Diagrams that stay in PlantUML.** Use case diagrams, robustness diagrams, the domain and class models and the SDs stay in PlantUML. LikeC4 has no class diagram, no use case ovals or include/extend, and no rules on which kinds connect; its sequence layout has no activation bars.
- **Kit extension.** Not a methodology change, so no theory audit for the command and the agent. A change to the `system-architecture` template (see below) is a template change and needs a light audit.

### Command

- `/iconix-c4`: generate or update the whole model.
- `/iconix-c4 <UC-ID>`: update that UC's dynamic view only.
- `/iconix-c4 --check`: report what is stale against the sources and write nothing.

### Folder layout (mirrors the reference project)

```
architecture-c4/
  likec4.config.json          # name (<prefix>-architecture), title, imageAliases "@" → ./images, manualLayouts → ./layouts
  images/
  _specification/             # vocabulary: element kinds, tags, colours, relationship kinds
    common/ colors.c4 groups.c4 relationships.c4 tags.c4
    system-context.c4         # actor, person, system, existingSystem
    containers.c4             # container, api, frontend, storage, messageBroker, database kinds (chosen from the Technology column)
    components.c4
    deployment/               # only if deployment facts exist
  model/
    system-landscape.c4       # people, the system, external systems, system-level relations
    containers/<system>.c4    # extend <system> { container ... }
    components/<container>.c4 + <container>.relationships.c4
    deployment/*.c4
  views/
    index.c4                  # landscape, grouped by tag
    system-context/<system>.c4
    containers/<system>/<container>.c4    # one scoped view per container
    components/<container>.c4
    dynamic/<group>/<uc>.c4, dynamic/draft/  # UCs not yet past M2 go to draft/
    deployment/NN-*.c4
  layouts/*.likec4.snap       # editor-made manual layouts: never generated, never touched
  SOURCES.md                  # manifest: each generated file, its sources, their hashes, the commit
```

### Source → model

| Folder | Kit source | Feasible |
|---|---|---|
| `likec4.config.json`, `images/` | prefix, project name | ✅ template |
| `_specification/*` | fixed kit template; database and queue kinds picked from the Technology column | ✅ once. New kinds or tags are proposed, never added unasked |
| `model/system-landscape.c4` | PO actors, §1 Context, §4 External systems | ✅ elements. ⚠️ §4 has Direction but no verb label |
| `model/containers/<system>.c4` | §2 Containers (Technology, Responsibility) and `architecture.containers` | ✅ Responsibility becomes the description |
| Container-level relations | §3 Container interactions (From/To/Protocol/Direction/Notes) | ⚠️ technology yes, verb label no; `↔` must become two edges |
| `model/components/<container>.c4` | `package-map.md` | ⚠️ packages are layers, not always C4 components; "Allowed dependencies" is dependency direction, not initiator direction (usually the same for in-process calls) |
| `*.relationships.c4` | SDs (locked after M3) through class → package → component | ⚠️ real labels from SD messages; open question 2 |
| `views/index`, `system-context`, `containers/<sys>/*`, `components/*` | generated from patterns | ✅ |
| `views/dynamic/…` | `container-mapping/*-UC-XXX-containers.md` (container order, role) and the UC basic course for `notes` | ✅ at container level |
| `model/deployment/`, `views/deployment/` | §6 Scalability and deployment notes (prose), deploy checklist | ❌ no structured data: a skeleton with `[VERIFY]`, or written by hand |
| `layouts/*.snap` | — | never generated; warn when a model change will make a snapshot drift |

### Split between script and agent

- **`scripts/c4_gen.py`** (stdlib only, pytest) does the mechanical part: parse the tables, emit `.c4`, hash the sources, write `SOURCES.md`, and find stale files for `--check`.
- **Agent `iconix-c4`** (model sonnet) does the judgment part:
  - turns the Notes column, RBs and SDs into verb labels;
  - splits `↔` edges into one edge per direction;
  - writes `[VERIFY]` for gaps and conflicts (a container in a mapping but not in §2) instead of inventing;
  - orders dynamic-view steps when the mapping does not;
  - runs `npx likec4 validate`.
- **Write scope.** The agent reads the ICONIX artifacts and writes only under `architecture-c4/`. The `gate_guard` `agent_type` check can enforce this.

### Rules to carry over from the reference project

Put these in the agent or in a reference file such as `docs/iconix/templates/c4-likec4-reference.md`:

- Relations point from the initiator, following the data flow, not the dependency.
- One edge carries one intent; a two-way integration is two edges.
- Labels are specific verb phrases.
- `technology` goes on container-level edges only.
- Declare a relation once, at the most precise level known. Parent levels are merged by LikeC4. If a container has components, its edges hang on the components and the container-level edge is not emitted, otherwise the merged edge shows `[...]`.
- Fix a merged `[...]` edge in the view with `include a -> b with { title }`, never in the model, and never with `exclude`.
- A description states the element's purpose only.
- Each generated file opens with a header comment naming its sources and the commit.
- Traceability goes in `metadata`, for example `metadata { source "system-architecture.md §2", uc "<PREFIX>-UC-002", adr "<PREFIX>-ADR-003" }`.

### Hand edits: manifest, not a `manual/` folder

The reference project is hand-written and heavily annotated, so a "GENERATED, do not edit" header on every file goes against it.

- Keep the same tree. `SOURCES.md` lists every file the kit generated, with its hash.
- A file not in the manifest belongs to a person and is never touched.
- If a generated file was edited by hand (its hash differs), the command stops and reports it instead of overwriting.
- To enrich a generated element, a person uses `extend` in their own file. Verify with `likec4 validate` what `extend` may change (children, tags, metadata, links; probably not title or description).

### Open questions (answer before step 1)

1. **Which layout?** The company has two layouts: the reference repository (the tree above, free view titles) and the company SDLC design skill (`model/model.c4`, `model/views.c4`, `generated/`, `decisions/`, a `{PRJ}-ARC-{NNN}` handle in every view title). Leaning: the reference tree, with `<PREFIX>-ARC-NNN` handles in the titles.
2. **SDs as a source for component relations?**
   - Yes: L3 gets real labels in initiator direction.
   - No: L3 has package dependencies only, with `[VERIFY]` labels.

### Steps

1. Settle the two questions.
2. Add a **Label** column to `system-architecture` §3 and §4, and optionally a structured deployment table in §6. This is a template change and needs a light theory audit.
3. Write `c4_gen.py` with tests for L1, L2 and dynamic views. Dry-run it on BS with output to a scratch directory, never into BS.
4. Run `npx likec4 validate` on the output and settle how `extend` works.
5. Add the agent and the command. Kit surface:
   - agent and command counts (17 and 14);
   - README: command list, `## Project layout`, Model assignments table;
   - the state-machine page catalogues: a side tool, no new state;
   - VI copies;
   - both installers and their smoke tests;
   - CLAUDE.md counts.

LikeC4 facts as of 1.62.0:
- Use the `likec4` package (`npx likec4`); `@likec4/cli` is deprecated.
- Dynamic views support `variant sequence`.
- The flow blocks (alt, opt, loop, par) are experimental.
- An MCP server is available: `npx -y @likec4/mcp`.

---

## Lightweight mode

**Status:** Proposed (2026-05-16)
**Origin:** Cross-agent logic audit follow-up — see CHANGELOG v1.0.58 through v1.0.66
for the audit chain; the lightweight-mode discussion came after D4 was closed.

### Problem

The full ICONIX pipeline (PO → Analyst → Architect → Developer → Tester through M1/M2/M3
gates) is well-calibrated for features at the use-case granularity that ICONIX
historically targets — "Place a bet", "Check out cart", "Process refund" — multi-step,
multi-screen, inherently multi-alternate-course features.

It is **not** well-calibrated for sub-day work that modern dev workflow generates
constantly: "add a date filter to the orders list", "fix a typo in a label", "tighten
input validation". For these the overhead math is:

| Feature size | Pure code work | ICONIX overhead | Ratio |
|---|---|---|---|
| <1 day (filter, single endpoint, copy change) | 20–60 min | 2–3 h | ~6:1 |
| 1–3 days (new screen + backend + DB column) | 8–24 h | 3–5 h | ~20–40 % |
| 3+ days (sub-system, new flow) | 24 h+ | 4–8 h | ~15–25 % |

For sub-day work the overhead dominates. The kit currently has no skip-path: every
feature traverses the full chain. Anti-paralysis rules cap *iteration count per artifact*
but not *artifact count per feature*.

### Why this isn't a kit defect

ICONIX (Rosenberg & Stephens, 2007) assumed quarterly-release granularity where "use case"
meant something that fits a screen-flow story. Modern hourly/daily granularity didn't
exist in the methodology's design context. The kit inherits this assumption faithfully —
that's why the reference matrix still shows ✅ across the rules. The friction is real
but it's a *methodology fit* problem, not a *kit correctness* problem.

### Proposed solution

Add a parallel **lightweight mode** that the Product Owner (or Orchestrator router)
selects when the change is judged small. Lightweight skips diagram production but
preserves the traceability data that impact/risk analysis depends on, by declaring it
inline in the UC instead of deriving it from separate RB / container-mapping / NFR
artifacts.

#### Lightweight UC schema

```markdown
**ID:** UC-017
**Mode:** lightweight        ← new field, distinguishes from "heavy" (the default)
**Title:** Filter orders by date

## Basic Course
| User Action       | System Response          |
|---                |---                       |
| Selects date range | Filters order list      |
| Applies filter    | Shows matching orders    |

## Alternate Courses
- Invalid date → show validation error
- No results → show empty state

## Traceability (lightweight — data declared, not derived)
**Class-touch:** OrderListController.applyFilter, OrderRepository.findByDateRange
**NFRs:** NFR-005-list-latency
**Containers:** Web, API
**TCs:** TC-042 (basic), TC-043 (empty), TC-044 (invalid date)
**Parent UC:** UC-009 (View orders)
**ADRs:** none
```

The `Class-touch:` field is the linchpin — it carries the class-level data that
Analyst+Developer would have produced in heavy mode.

#### What still works under lightweight mode

| Impact / risk feature | Works under lightweight? | Why |
|---|---|---|
| `/iconix-impact UC-XXX` blast radius | ✅ | Walks declared `Class-touch:` list, same as walking RB-derived list in heavy mode |
| Concurrent-touch detection (M2 gate) | ✅ | Compares declared class-touch lists across in-flight UCs |
| NFR violation prediction | ✅ | NFR refs are inline in the UC |
| TC regression scope | ✅ | TC list is inline |
| Container/architecture impact | ✅ | Container list is inline |
| Test coverage gates (M3) | ✅ | TC links resolve to actual TC files |

#### What lightweight mode genuinely loses

| Capability | Lost because |
|---|---|
| GRASP reasoning visibility | No RB diagram to inspect |
| Formal stereotype validation | No Analyst to enforce boundary↔controller↔entity rules |
| Visual debugging of design | No RB / SD diagrams |
| **Class-touch correctness guarantee** | User/agent declared, not auto-derived |

The first three are documentation losses — acceptable for small features where design
visibility wasn't the point. The fourth is the real risk and needs mitigation (below).

#### Mitigation for the class-touch honesty risk

Heavy mode derives class-touch from the RB diagram (which has stereotype rules), so the
list is mechanically correct. Lightweight mode declares it directly, with two failure
modes:

1. **Declared list incomplete** — agent forgets a transitively-called class (UC calls
   `OrderService`, which calls `EmailNotifier`; `EmailNotifier` is missing from the list).
2. **Declared list hallucinated** — class name doesn't exist in the codebase.

Two cheap CI checks bring lightweight class-touch back to verified-on-commit quality:

- **Traceability validation at commit:** for each name in `Class-touch:`, grep `src/` for
  the class. If not found → flag `[VERIFY — class not found in codebase]` before the
  UC is committed.
- **Reviewer drift check at Phase 9.2:** Reviewer compares `Class-touch:` declared against
  the classes actually modified in the PR diff. If drift > 20 % (declared classes not
  touched, or touched classes not declared), BLOCK MERGE until the UC is corrected.

Both checks are mechanical, both are cheap, both shift the risk from "process compliance"
to "declaration honesty plus mechanical verification".

### Roadmap to implementation

Estimated ~3–5 commits. Order matters because each step is independently testable:

1. **Template** — `templates/use-case-template-lightweight.md` with the schema above.
   Update `README.md` Project layout to list it. CHANGELOG only.

2. **Product Owner agent** — add a "lightweight mode triage" step at intake. Heuristics:
   - ≤ 1 page of basic course
   - ≤ 2 alternate courses
   - Touches ≤ 3 classes (per PO's initial domain-model scan)
   - No new container, no new NFR, no new ADR required
   → propose lightweight; else propose heavy. User confirms which mode applies.

3. **Traceability agent** — extend the artifact parser to accept the `Mode: lightweight`
   header and the `Class-touch:` field. Add the class-name-exists validator. Update
   `/iconix-impact` to walk class-touch from the UC when `Mode: lightweight`, and from
   the RB+container-mapping when `Mode: heavy` (the existing path).

4. **Reviewer agent** — Pre-merge drift mode (Phase 9.2) gains a "lightweight UC
   class-touch drift" check that compares declared vs actually-modified classes in the
   PR diff. Existing Bug-fix verification mode is unaffected.

5. **Orchestrator pre-flight** — extend `# Pre-flight checks` (added in v1.0.66) to
   recognize lightweight UCs so it doesn't accidentally treat them as malformed heavy UCs.
   Phase 0 skips Analyst / Architect dispatch when the UC is `Mode: lightweight`; Phase 4
   M2 gate still runs but it expects no separate `container-mapping/UC-XXX.md` for
   lightweight UCs.

Heavy mode remains the default. Lightweight is opt-in via PO's triage prompt or via
explicit `--lightweight` flag at /iconix-next.

### Open questions

- **Should lightweight UCs require a Parent UC?** The schema above shows `Parent UC: UC-009`.
  If lightweight is mostly used for incremental change ("add filter to view orders"),
  forcing a parent link gives `/iconix-impact` a clean way to walk "what depends on
  this feature".
- **Can lightweight UC be promoted to heavy later?** Sometimes a feature grows. The kit
  would need a `/iconix-promote-uc UC-XXX --to=heavy` command that retroactively runs
  Analyst + Architect to fill in RB + container-mapping. Probably defer to a v2 of
  lightweight mode.
- **What about Tester?** Lightweight TCs can stay terse (1 TC per course) but still need
  to exist — Phase 9 implementation loop won't run without TCs. No change to Tester
  agent expected.
- **Methodology audit:** Rosenberg's book doesn't have a "lightweight mode" concept.
  Adding it makes the kit a *superset* of ICONIX rather than a faithful implementation.
  The reference matrix will need a new column or footnote acknowledging this. Decision
  point for the author.

### Rejected alternatives

- **Just skip the kit for small features.** Considered. Loses traceability —
  small-feature work would not appear in `/iconix-metrics` / coverage matrices,
  creating blind spots. The kit's value is exactly that everything is in the matrix.

- **Make heavy mode faster instead.** Considered. The fixed overhead is not from agent
  speed; it's from artifact count + gate count. No amount of model speed-up changes the
  ratio for sub-day work.

- **Single-agent "feature" agent that does PO+Analyst+Architect+Dev+Tester inline.**
  Considered. Tighter than lightweight mode but breaks the agent-prompt-discipline rules
  in CLAUDE.md (one agent = one responsibility). Lightweight mode keeps separation of
  concerns but reduces the artifact count per agent.

---

## SDK-based architecture (Anthropic Python SDK)

**Status:** Proposed (2026-05-17)
**Origin:** Architecture discussion — comparison with BMAD Method and evaluation of
prompt-based vs. code-based enforcement and token efficiency.

### Problem

The current kit is purely prompt-based: agent behavior is controlled entirely by
natural language instructions in Markdown files. This creates two structural
limitations:

**1. Soft enforcement only**

Gates (M1/M2/M3), routing, idempotency checks, ID assignment, and traceability
validation are all instructions the model is asked to follow — not code that enforces
them. The model can drift, misinterpret, or skip steps. There is no programmatic
guarantee that a gate was actually evaluated before proceeding.

**2. Context accumulation = token waste**

In a Claude Code session, each turn adds to the context window: previous messages,
tool results, agent responses. A full pipeline run (REQ → UC → RB → SD → Code →
Tests) can accumulate 100,000–200,000+ tokens by the end. The orchestrator agent
(~4,861 tokens) is loaded on every `/iconix-next` call — including for pure routing
decisions that could be done with zero LLM tokens in Python code.

### Token savings analysis

Switching to Anthropic SDK + Python orchestration saves tokens from four sources:

| Source | Current | SDK | Saving |
|---|---|---|---|
| Routing / pre-flight checks | ~5,000 tokens (orchestrator load) | 0 (Python code) | 100% |
| Context accumulation | 100K–200K+ per full pipeline | Fresh per call, ~5K–20K each | ~60–70% |
| Selective section loading | Full agent file always loaded | Only relevant phase section | ~60–80% per call |
| Prompt caching (repeat calls) | Not guaranteed | Native SDK `cache_control` — ~90% savings on repeat | ~90% on cache hits |

**Estimated total:** 60–70% token reduction for a full pipeline run on a large project
(many UCs, many containers). Savings scale with project size — the larger the project,
the larger the accumulation problem, and the larger the benefit.

### Enforcement gains

Python code replaces prompt instructions for all deterministic logic:

```python
# Today (prompt): "Check if phases_completed includes semantic before proceeding"
# SDK (code):
checkpoint = json.load(open("migration/checkpoint-*.json"))
if "semantic" not in checkpoint["phases_completed"]:
    raise GateError("Semantic phase not complete — run iconix-migration-semantic first")
```

- Gate checks: file existence, format validation, ID collision — all programmatic
- ID assignment: Python reads `ids.registry.md`, assigns `highest + 1`, writes back — no model counting
- Traceability chain: Python grep validates `REQ → UC → RB → SD → CLS → TC` — not model memory
- Routing: Python `if/else` on checkpoint state — no orchestrator prompt needed

### What does NOT change

The artifact generation content (writing UC text, RB reasoning, sequence diagram
logic, architecture decisions) still requires LLM reasoning. Python cannot draft
a use case or decide which container an RB Controller maps to. Prompts remain for:
- Product Owner intake and REQ generation
- Analyst UC + robustness diagram authoring
- Architect container mapping and ADR reasoning
- Developer code generation
- Tester TC derivation
- Migration semantic phase (UC drafting from code)

Code replaces prompts only for the **deterministic, mechanical** parts.

### Trade-offs

**Gains:**
- Hard gate enforcement (programmatic, not advisory)
- 60–70% token reduction at scale
- Reliable ID management and traceability validation
- Platform independence (runs anywhere Python runs, not just Claude Code)
- Testable orchestration logic (unit tests for gates and routing)

**Losses:**
- Installation complexity: users need Python runtime + `pip install anthropic`
- Separate process to run (not embedded in Claude Code session)
- Harder to customize per project (code changes vs. editing CLAUDE.md)
- Maintenance burden: Python code needs versioning, dependency management
- Non-technical users excluded (current kit is Markdown-only, very accessible)

### Hybrid alternative (lower risk)

Instead of a full rewrite, add Python only where it helps most and keep the Claude
Code agent architecture for content generation:

| Component | Current | Hybrid |
|---|---|---|
| Routing / orchestration | Orchestrator agent (prompt) | Python dispatcher (code) |
| Gate enforcement | Traceability agent (prompt) | Python validation script (code) |
| ID management | Traceability agent (prompt) | Python registry manager (code) |
| Artifact generation | Agents (prompt) | Agents (prompt) — unchanged |
| Checkpoint management | Agent writes JSON (prompt) | Python writes JSON (code) |

This preserves Claude Code UX and per-project config while adding hard enforcement
and token savings for the mechanical parts. Estimated ~40–50% token savings vs. full
SDK rewrite's 60–70% — but with a fraction of the implementation cost.

### Roadmap (hybrid path)

Estimated 4–6 commits. Full SDK rewrite is a separate, larger effort.

1. **Python routing script** — replaces orchestrator agent for `/iconix-next` routing.
   Reads checkpoint, detects state, invokes the right agent. Zero LLM tokens for routing.

2. **Python gate validator** — replaces traceability M1/M2/M3 checks. Greps artifact
   files, validates ID chain, reports missing links. Run as pre-invoke check.

3. **Python ID manager** — replaces model-driven ID assignment. Reads/writes
   `ids.registry.md` atomically. Eliminates ID collision risk entirely.

4. **Python checkpoint manager** — atomic JSON read/write for migration checkpoints.
   Eliminates misread/corrupt checkpoint issues.

5. **Prompt caching** — add `cache_control` to system prompts for agents that are
   invoked repeatedly (migration agents). Reduces per-call cost on repeat runs.

6. **CI integration** — Python gate validator runs in CI as a merge-gate check,
   complementing the existing `validate-traceability.sh`.

### Open questions

- **Full SDK rewrite vs. hybrid:** The hybrid approach delivers most of the value at
  a fraction of the cost. Full rewrite makes sense only if platform independence
  (running outside Claude Code) becomes a priority requirement.
- **Anthropic SDK version pinning:** SDK updates can change behavior. The kit would
  need a pinned dependency and an upgrade path.
- **Claude Code compatibility:** Hybrid Python scripts need to run inside Claude Code
  sessions via `Bash` tool. Full SDK scripts run outside Claude Code entirely —
  different UX model.
- **Token savings measurement:** Estimates above are based on architectural reasoning,
  not benchmarks. A proof-of-concept on the migration pipeline (highest-token phase)
  would validate before committing to full implementation.

### Rejected alternatives

- **Skills as lightweight pre-processors** — considered as a stepping stone. Skills
  run in the main model context and don't save tokens for routing (same model, same
  context). Useful for UX but not for token efficiency. Orthogonal to this entry.

- **Reducing agent file sizes further** — already done (v1.0.47–v1.0.59 extract
  round). Remaining agent content is behavioral, not extractable. Diminishing returns.

---

## DDD (Domain-Driven Design) Support

**Status:** Proposed (2026-05-16)
**Origin:** Discussion session — gap analysis between ICONIX methodology and DDD
tactical/strategic patterns. The kit faithfully implements ICONIX but that makes it
structurally incompatible with DDD end-to-end (see conversation context for full
gap analysis).

### Problem

The iconix-kit is a faithful implementation of ICONIX (Rosenberg & Stephens, 2007).
That faithfulness is also its DDD limitation: ICONIX and DDD make **opposite design
decisions** in three load-bearing places.

**Gap 1 — Domain model role**

| | ICONIX (kit today) | DDD |
|---|---|---|
| What the domain model is | Project glossary — drawn in ~2 h | The design — Aggregates enforce invariants in code |
| Must it match final class diagrams? | No (Ch2 #2 explicitly says "don't expect this") | Yes — the model IS the code |
| Used for | Shared vocabulary | Invariant enforcement, transaction boundaries |

The kit encodes Ch2 #2 in `iconix-analyst.md` rule 6 ("domain model evolves — don't
expect it to match final class diagrams exactly"). DDD directly contradicts this. No
amount of config tuning resolves the contradiction — it is a deliberate, load-bearing
rule in both methodologies.

**Gap 2 — No Bounded Context / Strategic Design**

DDD requires Strategic Design first:
- Identify Bounded Contexts (each with its own Ubiquitous Language)
- Draw a Context Map (ACL, Shared Kernel, Open Host, Conformist relationships)
- Each context is an autonomous model boundary

The kit has no equivalent concept. `iconix-architect.md` maps use cases to containers
(deployment units), but **container ≠ bounded context**. A bounded context is a
linguistic and model boundary; a container is a runtime deployment unit. They can
coincide, but the identity condition is different. The kit has no agent that identifies
or enforces linguistic boundaries between contexts.

**Gap 3 — No DDD tactical patterns in the traceability chain**

DDD tactical design requires specific patterns to appear in the codebase:
- **Aggregate** — consistency boundary that enforces invariants; only the Aggregate Root
  is accessible from outside
- **Value Object** — immutable, identity-less; equality by value
- **Domain Service** — logic that doesn't belong to any single entity
- **Domain Event** — something that happened in the domain; emitted by Aggregates
- **Repository** — abstraction for persistence (one per Aggregate Root)
- **Factory** — creates complex Aggregates

The current traceability chain (`REQ → UC → RB → SD → CLS → TC`) has no slot for any of
these. The robustness diagram distinguishes Boundary / Controller / Entity, but Entity
on an RB is any real-world object — not an Aggregate with enforced invariants. A
developer cannot derive "which classes should be Aggregate Roots" from the kit's current
output.

### Why this isn't a kit defect

The kit correctly implements ICONIX. ICONIX was not designed to produce DDD output —
Rosenberg's book predates Evans' DDD book (2003 vs 2007) but DDD was not on the ICONIX
radar. The gap is a *methodology fit* problem, not a kit correctness problem. Running
both methodologies end-to-end on the same project is not documented anywhere in either
book; this backlog entry is proposing new intellectual territory, not a bug fix.

### Why full automation is impractical

Before describing the proposed solution, three reasons the originally designed 8-commit
full-integration plan (two new agents + three modified agents + extended traceability
chain) is unlikely to deliver value proportional to its cost:

**1. DDD value lives in conversations, not artifacts**

Bounded Context identification and Aggregate design emerge from intensive, iterative
workshops (Event Storming, domain modeling sessions) with domain experts. The raw
material those workshops produce — which terms mean different things to different teams,
which invariants are non-negotiable, which state transitions are the core of the domain —
is not present in REQs and UCs. An agent deriving Aggregate Roots from robustness
diagram Entity nodes will produce artifacts that are syntactically correct DDD but
semantically shallow. A team reading `AGG-001: Order` with auto-derived invariants may
trust the artifact and skip the workshop that would have revealed the real complexity.
This is worse than having no DDD artifact at all.

Concrete example: REQs and UCs say "Customer places order". An agent assigns `Order`
as Aggregate Root. But in the real domain, `Cart` is the Aggregate Root that enforces
pricing invariants, and `Order` is just a point-in-time snapshot after checkout. The
agent cannot know this from the written artifacts — only domain expert discussion reveals
it.

**2. ICONIX pipeline gates conflict with DDD's iterative discovery**

The pipeline enforces: "every UC must be assigned to ≥1 BC before Analyst starts."
But BC boundaries often only become clear *during* robustness analysis — when you draw
the RB for UC-003 and discover that `Account` (owned by Billing) and `Customer` (owned
by Ordering) are actually the same object, and that resolving the ambiguity forces a BC
boundary decision. Making BC assignment a gate *before* RBs means the gate fires at
the worst moment: before the information needed to answer it exists. Forcing an answer
early produces premature, brittle BC boundaries that need to be revisited after M2.

**3. The complexity-to-target-audience mismatch**

Teams that truly need DDD typically already have DDD practitioners who would not trust
auto-derived Aggregates. Teams without DDD experience would be handed a new layer of
concepts (Aggregate Root, Value Object, Domain Event, Context Map) on top of an already
novel methodology (ICONIX). The cognitive load doubles while the guidance on *how to do
DDD correctly* is absent — the agent produces artifacts but cannot teach the team why
Aggregate boundaries matter.

### Revised proposed solution

The real gap in the current kit is narrower and more tractable: **`iconix-architect.md`
maps UCs to containers but gives no guidance on where container boundaries should be.**
Teams using the kit can produce technically correct container mappings that cut across
natural domain boundaries — splitting what should be one service, or merging what should
be two. A team walking away from Phase 4 without thinking about linguistic boundaries
has missed the most important architectural decision.

The fix is a **guided strategic design checklist embedded in `iconix-architect.md`**,
not a new agent. When the Architect is about to draw `docs/architecture/package-map.md`,
surface three DDD-derived questions:

> **Before assigning UCs to containers, answer these questions for each candidate
> service boundary:**
>
> 1. **Linguistic test** — Does any domain term in this container mean something
>    different to a different actor or team? If yes, that difference signals a boundary.
>    (e.g., "Customer" = Prospect in Sales, Account in Billing → boundary exists)
>
> 2. **Autonomy test** — Could this group of UCs be deployed or changed independently
>    without coordinating with the team that owns adjacent UCs? If yes → strong
>    candidate for a separate container.
>
> 3. **Invariant ownership test** — Which container is the authoritative enforcer of
>    the most critical business rules? That container is your core domain service.
>    Other containers that call into it are downstream — model their relationship
>    explicitly (ACL, Open Host, Shared Kernel) rather than letting it be implicit.
>
> Record the answers in the "Bounded Context reasoning" field of
> `docs/architecture/package-map.md`. An empty field is a signal that the boundary
> was not consciously chosen.

This approach:
- Adds zero new agents and zero new artifact types
- Does not touch the traceability chain
- Does not require a Ch2 #2 override (no change to domain model philosophy)
- Surfaces the right DDD questions at the right moment (when container boundaries
  are being decided, not before RBs exist)
- Teams with DDD practitioners can go deeper using the vocabulary the checklist
  introduces; teams without them get the minimum they need to avoid the worst mistakes

#### What changes

**`iconix-architect.md`** — add a `# Bounded Context reasoning` section before
`# Decision rules`. The section contains the three-question checklist above and
mandates a "Bounded Context reasoning" column in `docs/architecture/package-map.md`.

**`templates/architecture-package-map-template.md`** — add the new column.

**`docs/architecture/package-map.md` PDR readiness checklist** — add one entry:
`[ ] Every internal package row has a non-empty "Bounded Context reasoning" field
    (per Architect # Bounded Context reasoning)`.

No new folders, no installer changes, no config flag, no new agent names to register
in CI.

### Roadmap to implementation

Estimated ~2 commits. Both are tooling-adjacent, not methodology-surface.

**Commit 1 — `iconix-architect.md` + template**
- Add `# Bounded Context reasoning` section to `iconix-architect.md` with the
  three-question checklist (linguistic / autonomy / invariant ownership)
- Add "Bounded Context reasoning" column to
  `templates/architecture-package-map-template.md`
- Add PDR readiness checklist item for the new column
- Token budget check before and after
- CHANGELOG bump

**Commit 2 — Process reference matrix**
- Add row for "Bounded Context / Strategic Design guidance" in the Chapter 2 table
  of `docs/iconix/iconix-process-reference.md`
- Status: ⚠️ Partial — questions are surfaced but BC identification is not enforced
  as a gate condition (deliberate; see "Why full automation is impractical" above)
- CHANGELOG bump

### Open questions

- **Should the checklist become a soft gate at M2?** The PDR readiness checklist
  currently requires non-empty "Bounded Context reasoning" fields but does not block
  M2 if a team consciously leaves them empty with a note. A stricter version would
  make empty fields a hard M2 blocker. Risk: adds friction for small projects where
  one service makes the question moot.

- **Should teams that already did Event Storming be able to import results?**
  The checklist as designed is for teams that have not done Event Storming. Teams
  that have could provide a summary of their BC decisions and the Architect would
  simply record them. No change needed — the checklist is additive either way.

- **Methodology audit depth.** The DDD canon (Evans, 2003; Vernon, 2013) is not in
  the kit's reference set. The process reference matrix cites Rosenberg & Stephens
  only. The new matrix row should note "guided by DDD Strategic Design vocabulary
  (Evans, 2003)" without claiming full DDD compliance.

### Rejected alternatives

- **Full 8-commit integration: two new agents (`iconix-ddd-strategic` +
  `iconix-ddd-tactical`) + three modified agents + extended traceability chain.**
  Considered and rejected. The tactical agent auto-derives Aggregates from robustness
  diagram Entity nodes — a mapping that is too shallow to produce trustworthy DDD
  artifacts (see "Why full automation is impractical" above). The strategic agent fires
  a BC-assignment gate before RBs exist, which is the wrong moment: BC boundaries often
  only become clear *during* robustness analysis. The complexity cost (~8 commits,
  2 new agent files, 3 modified agents, 4 new templates, extended traceability chain)
  is not justified when the practical benefit is a checklist-level prompt, not genuine
  DDD enforcement. The full design is preserved in the v1.0.70 version of this entry
  for reference if future requirements change this assessment.

- **Replace ICONIX with DDD entirely.**
  Considered. DDD's Strategic Design is superior for microservice boundary
  identification. But ICONIX's Use Case pipeline is superior for requirements
  traceability and test derivation. The hybrid approach described above gets the
  most value from each; a full replacement loses ICONIX's traceability chain, which
  is the kit's primary value proposition.

- **Use Event Storming as the primary input instead of robustness diagrams.**
  Considered. Event Storming is a discovery workshop technique requiring live
  facilitation with domain experts. It cannot be mechanized into an agent. The kit
  can accept Event Storming *output* as input to the Architect's BC reasoning, but
  cannot replace the session itself.

---

## `--entry-point` — Target a specific entry point by name

**Status:** Done (v1.0.78)
**Origin:** User request — gap identified when using `--scope + --max-uc 1` batching: no way to target a specific entry point by name from `survey-phase1-<date>.md`.

### Problem

`--max-uc N` controls *how many* UC-DRAFTs are produced but not *which one*. The semantic agent picks by confidence order (EXTRACTED → INFERRED → AMBIGUOUS). If the entry point you want to draft is INFERRED, you must exhaust all EXTRACTED entry points first.

For teams doing selective migration ("we want to ICONIX-ify the payment flow first, not whatever the agent thinks is highest confidence"), there is no way to express that intent in the current kit.

### Solution implemented

`--entry-point <name>` added as a semantic-only filter — consistent with how `--max-uc` works. Structural still runs fully for all entry points in scope; only Phase 5 filters to the targeted entry point.

Two name formats supported (matched case-insensitively):
- Contains a space → `<HTTP-method /path>` (e.g., `POST /orders`)
- No space → `<class.method>` (e.g., `OrderController.PlaceOrder`)

Multiple targets via comma-separation: `--entry-point "POST /orders,POST /payments"`.

Takes precedence over `--max-uc`. If the named entry point is not found in the survey, STOP with valid names list. If already promoted, skip and log.

### Changes
- `agents/iconix-migration-infra.md` — parameter table, acknowledgement block, behavior description, checkpoint field `entry_point_filter`
- `agents/iconix-migration-semantic.md` — entry-point filter block in Phase 5 (code-walking)

---

## SDK Hybrid — Python scripts for deterministic parts (Claude Code-compatible)

**Status:** Partially Done — migration slice shipped v1.0.82/v1.0.83 (2026-06-01); orchestrator router + validate.py deferred
**Origin:** Architecture discussion — Option B from "SDK-based architecture" entry. Full SDK rewrite (Option A) sacrifices Claude Code UX; this entry targets the same enforcement and token-saving gains while keeping slash commands, sub-agent dispatch, and `.md`-only customization.

### Delivered (v1.0.82 / v1.0.83)

Migration-first slice — 8 scripts, 97 pytest cases, Linux + Windows CI green:

| Script | Status |
|---|---|
| `_common.py` | ✅ Shipped — shared config/prefix resolver, ID regex, checkpoint selector, JSON I/O |
| `checkpoint.py` | ✅ Shipped — migration checkpoint read/write/validate; fixes `max_uc` typing bug + Case-E corruption |
| `ids.py` | ✅ Shipped — ID allocation (highest+1, no reuse); reads/writes `ids.registry.md` |
| `migration_params.py` | ✅ Shipped — normalize `--scope/--max-uc/--entry-point` |
| `router.py` | ✅ Shipped — migration routing (Cases A-E from checkpoint); orchestrator routing deferred |
| `migration_preflight.py` | ✅ Shipped — pre-flight idempotency detection (infra Steps 0-4); human gate stays in prompt |
| `migration_promoted.py` | ✅ Shipped -- already-promoted entry-point check (semantic Phase 5) |
| `promote.py` | ✅ Shipped -- DRAFT scan, [VERIFY] gate, ID assign, rename, xref rewrite, registry append |

Installer: `iconix-init` / `iconix-init.ps1` copy `.claude/scripts/` to target projects. Python 3.10+ documented as optional prerequisite (fallback to in-prompt logic if absent; minimum raised from 3.9 in v1.0.90).

Known token savings (honest, post-audit): migration-side ~2,290 tokens/run + ~1,400/promote. Primary value is **determinism and correctness**, not token relief.

### Deferred

### Problem

*(Same root cause as "SDK-based architecture" entry — see that entry for full analysis.)*

Two symptoms addressed by Option B specifically:
1. **Soft enforcement only** — routing, gates, ID assignment are prompt instructions the model can skip or misinterpret. No programmatic guarantee a gate was evaluated.
2. **Token waste from routing** — Orchestrator agent (~4,861 tokens) loaded on every `/iconix-next` call, including pure routing decisions that need zero LLM reasoning.

### What stays in Claude Code

| Component | Stays as-is |
|---|---|
| Slash commands (`/iconix-next`, `/iconix-migrate`…) | ✅ |
| Sub-agent dispatch UI | ✅ |
| Agent `.md` files — edit and done, no deploy | ✅ |
| Content generation (UC drafting, RB synthesis, ADRs…) | ✅ |
| `iconix.config.yaml` per-project config | ✅ |

### What moves to Python

Python scripts live in `.claude/scripts/` — invoked via `Bash` tool from inside Claude Code agents and commands. No separate process, no `pip install`, no `ANTHROPIC_API_KEY` separate from Claude Code.

| Script | Replaces | Saves |
|---|---|---|
| `router.py` | Orchestrator agent routing logic | ~4,861 tokens per `/iconix-next` call |
| `validate.py` | Traceability M1/M2/M3 gate checks | ~3,000 tokens per gate call × 3 gates = **~9,000 tokens per full pipeline run** |
| `ids.py` | Model-driven ID assignment | ~1,000 tokens + eliminates collision risk |
| `checkpoint.py` | Agent-written migration JSON | ~500 tokens + eliminates corruption risk |
| `promote.py` | Traceability agent promote flow | ~2,000 tokens per `/iconix-promote` |
| `migration_preflight.py` | `iconix-migration-infra` Steps 0–4 | **~990 tokens per migration run** + eliminates timestamp/counting errors |
| `migration_promoted.py` | Semantic Phase 5 already-promoted check | ~100 tokens + eliminates re-draft risk; shared utility with `promote.py` |
| `migration_params.py` | Normalize + checkpoint write of parsed params | ~150 tokens (NL detection stays in infra prompt) |

**Estimated token savings:**
- **Greenfield pipeline run:** 40–50% (commits 1–5 only)
- **Migration run:** higher — commits 1–5 plus routing (~1,150) + preflight (~990) + params normalize (~150) = ~2,290 additional tokens saved per run. Savings scale with number of batches.

### Integration pattern

Commands and agents call Python scripts via Bash tool instead of spawning a full agent for deterministic work:

```
/iconix-next
  → Bash: python .claude/scripts/router.py --config iconix.config.yaml
    ← stdout: { "next_agent": "iconix-analyst", "phase": "M2", "scope": "UC-017" }
  → Dispatch iconix-analyst with scope from router output
```

```
[M1 gate — inside iconix-orchestrator]
  → Bash: python .claude/scripts/validate.py --gate M1 --config iconix.config.yaml
    ← exit 0: gate passes, print summary
    ← exit 1: gate fails, print missing links — Orchestrator freezes pipeline
```

### Remaining roadmap (deferred)

Commits 1-2 cover the general pipeline and are the highest-risk / lowest-token-payoff pieces:

1. **`router.py --next/--preflight/--phase9`** — general pipeline routing (PO→Analyst→Architect…) and phase-9 iteration. Requires parsing artifact state across multiple directories. Update `iconix-orchestrator.md` to call it. Deferred: orchestrator loads fully regardless, so token savings are ~1,650 not ~4,861 as originally estimated.

2. **`validate.py`** — M1/M2/M3 gate checks: greps artifact files, validates ID chain format (`REQ-XXX → UC-XXX → RB-XXX → SD-XXX → CLS-<Name> → TC-XXX`), reports missing links. Update Orchestrator gate steps to call it. Deferred: requires a `.puml` / `.md` parsing layer; highest complexity of all scripts. Potential CI step to replace/complement `validate-traceability.sh`.

Also open: `ids.registry.md` write-locking for multi-repo parallel promote (documented limitation; single-writer assumed for now).

### Migration pipeline — why it matters more than the general pipeline

The migration agents carry the highest deterministic-work ratio in the kit. A typical
`/iconix-next` call on a greenfield project routes to one agent and the LLM does meaningful
work immediately. A `/iconix-migrate` call on a large legacy codebase runs Steps 0–4
(~200 lines of file-scan instructions) before any real work begins — and those steps are
pure mechanical checks that a model can get wrong on edge cases (timestamp comparison,
file glob matching, entry-point name normalisation). Moving them to Python:

- Makes pre-flight deterministic and auditable (script is testable with `pytest`)
- **Quantified infra.md budget relief:** Steps 0–4 extraction (~990 tokens) + params normalization section (~150 tokens) = **~1,140 tokens removed from `iconix-migration-infra.md`**, reducing it from ~8,992 → ~7,852 tokens. Moves it back below the 10,000 soft warning with margin.
- Eliminates the most common failure mode: model skipping or mis-executing an idempotency check

### Open questions (resolved)

- **Installer:** ✅ `iconix-init` and `iconix-init.ps1` copy `.claude/scripts/` to all target projects (project + global scope).
- **Python version requirement:** ✅ Python 3.10+ documented in README as optional prerequisite (raised from 3.9 in v1.0.90); installer warns if absent; agents fall back to in-prompt logic.
- **CI integration for `validate.py`:** deferred -- out of scope until the script is written.

### Rejected alternatives

- **Option A — full SDK rewrite:** loses Claude Code UX entirely (`/iconix-next` becomes `iconix next` in terminal). See "SDK-based architecture" backlog entry for full analysis.
- **Skills as pre-processors:** skills run in the main model context — same tokens, no routing savings. Useful for UX, orthogonal to this entry.
