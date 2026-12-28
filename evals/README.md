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

Check kinds: `file_exists`, `file_absent`, `file_contains`, `file_not_contains`, `file_unchanged` (vs. before the run), `glob_count` (`min`/`max`, `relative` to before), `trace_refresh` (`check` name, `max`), `puml_ok`, `rb_rules`, `output_contains`, `output_not_contains` (on Claude's final answer). Patterns are case-insensitive unless the check sets `"case_sensitive": true`. Prefer checks on files over checks on the answer text; keep the prompt to what a user would type.

The fixture `fixtures/bookstore/` is a project after M1 of BS-UC-001: two REQs, two UCs (UC-002 has no alternate course on purpose), the domain model, a business rule, the intake log and an approved M1 report.
