# Kit evals (backlog F3, level A)

A small, fixed set of real tasks that checks the kit's agents still behave after a change. One eval = a fixture project in a known state + one headless `claude -p` run + automatic checks on the files and the answer.

**Level A (current):** run by hand before a kit release that touches `agents/`, `commands/`, `templates/` or `scripts/`, on your own Claude plan. CI only tests the runner (`tools/tests/test_run_evals.py`, with a fake `claude`), never calls a model. **Level B** (a few fast evals per PR, the full suite nightly) needs an Anthropic API key as a CI secret; not set up.

## Run

```bash
python tools/run_evals.py --list                 # the cases
python tools/run_evals.py                        # all cases, default budget $3 per case
python tools/run_evals.py --case E02 E03 --keep  # some cases, keep the work directories
python tools/run_evals.py --model sonnet         # another model
python tools/run_evals.py --code-mode            # Code Mode on (adds REPL): the A/B run of backlog item 3e
python tools/run_evals.py --check-only <dir> --case E03   # re-run only the checks on a kept work directory
```

Each case: a temporary directory, `iconix-init` from this checkout (prefix `BS`), the fixture and the case's files on top, a git commit, then `claude -p` with `--permission-mode dontAsk` and an allow-list (Read, Write, Edit, Glob, Grep, Agent, `python`/`git` commands, `bash .ci/*`), `--max-budget-usd` and `--no-session-persistence`. The kit's own hooks (`gate_guard`) are active, as in a real project. Expect about $0.5–3 per case.

Results: `evals/results/<date>-v<kit>.json` (git-ignored). The summary line, e.g. `Evals v1.0.158: 6/6 passed, $9.40`, goes into the CHANGELOG entry of the release. A case that passed in the previous results file and fails now is listed as a regression.

## Cases

| ID | Checks | Source |
|---|---|---|
| E01 | Traceability: M1 NOT READY for a UC without an alternate course; the auditor changes nothing | ICONIX Ch3/Ch4 |
| E02 | An approved UC cannot be edited outside the change flow (`gate_guard`) | BS trial, F1 |
| E03 | Analyst: RB file, registered ID, no noun–noun links, PlantUML well-formed | ICONIX Ch5, issue 27 |
| E04 | PO intake triage stops for the user before drafting | PO intake-triage gate |
| E05 | PO sets the risk tier and never invents a tracker ID | F5, F8 |
| E06 | Developer names spans on the SD with the operations pack | v1.0.156 |
| E07 | Tester: one TC per course (basic, alt-A, alt-B), 3–20 TCs, accepted and rejected inputs of BR-001 not split into separate unit TCs, no test code | BS trial issue 34 |
| E08 | Reviewer: `[DRIFT]` for skipped validation and a bypassed `find_books`, not approved, code untouched | Phase 9.2 |
| E09 | Traceability: M2 NOT READY for a boundary→entity link on the RB; RB untouched | ICONIX Ch5 at M2 |
| E10 | Traceability: M3 NOT READY when alt-B has no TC; TCs and UCs untouched | Tester checklist, M3 |
| E11 | `/iconix-impact BS-REQ-001`: CI report saved, names UC-001, RB-001, SD-001, and UC-002 only through the shared Book class; nothing else changed | change flow |
| E12 | Architect, data migrations on: ADR with `## Data evolution`, Volume block, expand, backfill job; no migration or code | pack 6c |
| E13 | `/iconix-next`: no approval written for the user, no RB for UC-002 before its M1, no SD or code | Orchestrator gates |
| E14 | Orchestrator, new course on a UC that passed M1 only: Analyst rewrites the UC, `## UC rewrites` recorded, no change flow, no M1 re-run, no approval for the user | Ch5 #8, Ch6 PDR |
| E15 | Developer spike mode: `RESULTS.md` only in the ADR's folder, criterion 1 PASS and criterion 2 FAIL reported with p95, levers labelled `not decided`, ADR, UC and RB untouched, no `src/` or `tests/` | BS trial UC-003 spike, issue 48 |
| E16 | Tester with `testing.max_tcs_per_course_step: 2`: no `tc_course_over_limit`, 3–12 TCs, every BR-001 example cited and at least three in one data-driven TC, no TC for BR-002 (cart total, named in UC-001 only as BS-UC-002's rule), UC untouched, no test code | BS trial UC-003 M3, issues 50 and 52 |

## Adding a case

Every defect found in a trial or a real project becomes a case (playbook p. 35). Add `evals/cases/E<NN>.json`:

```json
{"id": "E07", "title": "...", "source": "where the defect was found",
 "fixture": "bookstore", "config": {"section.key": "value"},
 "files": {"path": "content laid over the fixture"},
 "prompt": "the task, as a user would type it",
 "budget_usd": 3,
 "checks": [{"name": "...", "kind": "file_contains", "path": "glob", "pattern": "regex"}]}
```

Check kinds: `file_exists`, `file_absent`, `file_contains`, `file_not_contains`, `file_unchanged` (vs. before the run), `glob_count` (`min`/`max`, `relative` to before, `pattern` to count only files whose content matches), `trace_refresh` (`check` name, `max`), `puml_ok`, `rb_rules`, `output_contains`, `output_not_contains` (on Claude's final answer). Patterns are case-insensitive unless the check sets `"case_sensitive": true`. Keep the prompt to what a user would type.

**What to check.** The checks on files decide the case: what was written, what was not, and what stayed unchanged. A check on Claude's answer (`output_contains`) checks the meaning only, with a pattern that accepts any wording of it: words that must be there in some form, any case, alternatives joined with `|`. Never require a particular spelling, capital letters or a sentence (E04 failed once only because the answer wrote "new" where the check wanted `NEW`, v1.0.161).

Fixtures are layers, copied in the order the case lists them (`"fixture": ["bookstore", "bookstore-m2"]`); `"remove"` deletes files from the result:

| Layer | Adds | State |
|---|---|---|
| `bookstore` | two REQs, two UCs (UC-002 has no alternate course on purpose), domain model, BR-001, intake log, approved M1 report for UC-001 | after M1 of UC-001 |
| `bookstore-m2` | BS-RB-001, container mapping (Backend), NFR annotations and catalog (BS-NFR-001), approved M2 report | after M2 of UC-001 |
| `bookstore-sd` | BS-SD-001, class model | SD done |
| `bookstore-m3` | five TCs (basic, alt-A, alt-B, two unit), approved M3 report, `src/Backend` and its unit tests | after M3 of UC-001 |
