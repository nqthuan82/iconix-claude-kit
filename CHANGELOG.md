# Changelog

All notable changes to the ICONIX Claude Kit.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [1.0.209] — 2027-01-02

In the multi-repo trial, UC-001 was reopened by a change flow and its Phase 9 log got a second cycle. `trace_refresh.py` took any filled `merge commit:` line, the one of cycle 1 too, as "the UC is merged". Two checks went wrong for every reopened UC, in one repository or several:
- **`e2e_evidence_missing`** asked only for some passing row and skipped the commit comparison, so an E2E run on code the Developer changed afterwards still passed.
- **`cycle_log_uncommitted`** listed the log of cycle 2, which is in work, and the Orchestrator stopped between 9.1 and 9.2 to commit it.

- **`trace_refresh.py`:** new `log_merged`: a log is merged when its filled merge-commit lines are at least its cycles (`## Cycle N` headings, at least 1). Both checks use it.
- **Cycle log of a reopened UC** (Orchestrator 9.1, `templates/phase9-cycle-template.md`, `phase9-merge-reference.md` step 5): the log stays one file; a `## Cycle N — <CI-ID>` section, rows in the same tables, and at 9.4 a `**Cycle N merge commit:**` line in `## Exit`. This is the layout the trial's Orchestrator chose on its own, now written down.
- **Checked on the trial:** BS-UC-001 (cycle 2 in work) now gets the commit comparison; it still finds nothing there, because the changed code is in `../server` and `../web` (the multi-repo gap below). The new test covers a reopened UC in one repository.
- **Still open (multi-repo):** the E2E commit is one SHA and the diff reads only the meta-project.
- **Files:** `scripts/trace_refresh.py`, `agents/iconix-orchestrator.md` (+VI), `templates/phase9-cycle-template.md`, `docs/iconix/templates/phase9-merge-reference.md`; `test_e2e_evidence` covers a reopened UC. Tooling and bookkeeping: no ICONIX rule changes, no theory audit.

## [1.0.208] — 2027-01-02

In the multi-repo trial (bookstore-bs split into meta, server and web repositories), the M2 report listed 381 `tc_claimed_no_code` and 358 `tc_missing_test_file` as findings for the Developer and the Tester. Both were false: `trace_refresh.py` read code only under `tests/` and `src/` of the meta-project, so the test code in the container repositories was invisible (bookstore-bs with the same content: 0 and 0).

- **`trace_refresh.py`:** with containers that have a `path:`, the TC scan also reads `<path>/<src_dir>` and `<path>/<test_dir>` of each (defaults `src`, `tests`; a folder inside one already scanned is read once), and a test file named in `test-matrix.md` exists when it is under the artifact root or under a container's `path:`. Paths in findings stay relative to the meta-project (`../server/tests/…`).
- **Checked on the trial:** 381 and 358 become 0 and 0; `tc_status_stale` stays 3, as in bookstore-bs.
- **Still open (multi-repo):** the E2E evidence and the 9.4 merge record one commit SHA, and `e2e_evidence_missing` diffs only the meta-project; to be fixed with the merge of several repositories.
- **Files:** `scripts/trace_refresh.py`, new test `test_multi_repo_code`. Tooling only: no methodology change, no theory audit.

## [1.0.207] — 2027-01-02

BS used `BS-CLS-Book` for two classes (the Catalogue `Book`, drawn as `CatBook`, and the cart-side `Book`) and no gate stopped it. The kit's class ID is the class-model name, so two classes showing one name share one ID, and `sd_operation_missing` skips a name two classes show (v1.0.202: renaming the cart-side `Book.Create` was not caught).

- **`trace_refresh.py` check `class_name_duplicate`:** two classes of the class model that show the same name in different packages, whatever `--uc`. The item names the packages, the aliases and the UCs whose SDs have a lifeline of that name. A class also drawn outside any package counts as the same class.
- **Gate:** Traceability check #21 blocks M3 when an SD of a UC in scope names it, else a note; owner Developer (rename one class in the class model, its SDs and code; an approved SD of another UC changes through a change flow). The Developer gives each new class a name no class of another package shows. Page string `ST.M3Gate.html` (EN/VI).
- **Checked on BS:** two findings, `Book` (`Backend.Catalogue.Domain` as `CatBook`, `Backend.ShoppingCart.Domain`; SDs of UC-001, UC-003, UC-004) and `BookRecord` (`CatBookRecord` in Catalogue Infrastructure, `BookRecord` in ShoppingCart Infrastructure), which nobody had recorded.
- **Decision (user):** rename one class rather than qualify class IDs by package. Two classes of one name in two packages are valid code (a bounded-context projection), but the kit's class ID carries no package; a package-qualified ID would change `ids.py`, the `Traceability:` lines and every check that reads lifelines. Measured on BS before: 40 class pairs share two or more operation names, all interface and implementation pairs or framework shapes (endpoint `Handle`/`ToHttpResponse`, migration `Up`/`Down`), so no check for shared operations was added.
- **Files:** `scripts/trace_refresh.py`, Traceability and Developer (+VI), new test `test_class_name_duplicate`.
- **Theory audit:** enforcement of "IDs are never reused" for class IDs and support for the v1.0.202 SD check (kit extension, Ch9 #3 and #6). No row changes status.

## [1.0.206] — 2027-01-02

Two defects from the BS E2E backfill (session bs-iconix2).

- **`.env.example` was asked for but denied.** The Developer (`agents/iconix-developer.md`, 9.1 E2E files) and `e2e-performance-reference.md` said `.env.example` lists the variables, while the installer's deny rule `Read(./.env.*)` (`settings_merge.py`) hides that path; the BS Developer's write was refused and the Reviewer raised it twice. The deny rule stays (Claude Code rules have no negation, so a narrower list would leak real `.env.*` files). Instead the compose file names each variable as `${VAR:-<test value>}`, real values come from the environment, and agents write no `.env` file; README says a team that wants `.env.example` creates it by hand. New test `test_kit_never_asks_agents_for_a_denied_path`: no backticked path in `agents/`, `commands/` or `docs/iconix/templates/` may match a deny rule.
- **Run limit remark on a change-flow run.** The BS M3 report wrote `Run: BS-UC-003: 4 of 3 … any later M3 run needs the user's decision on the limit`, and the Orchestrator repeated it, although `iconix-orchestrator.md` says `user-change` runs (the re-run a change flow requires) are not capped. Traceability now writes the `Run:` line as a count with no remark on the limit; the Orchestrator never tells the user a later such run needs their decision.

No methodology rule changed (execution and wording only), so no theory audit.

## [1.0.205] — 2027-01-01

The command pages of the state-machine page were too thin (the user's review): two sentences, a syntax line with no meaning per argument, one example in 14 commands, and syntax lines that had drifted from the command files. Writing them showed a gap: nothing told `/iconix-next` to resume an open change flow.

- **Command descriptions:** all 14 `CMD.<id>.d` page strings (EN and VI) rewritten in one frame: what it does and does not, when to use, before you run it, an argument table, 1–3 examples from BS, what it writes, and the next step.
- **Syntax lines from the command files:** `build_agent_docs.py` now sets each command's syntax line on the page from its `argument-hint` (the `# …` note dropped), and `--check` reports a page that differs. It fixed five drifted lines (`/iconix-bug`, `/iconix-migrate` had none; `/iconix-report`, `/iconix-upgrade`, `/iconix-docs` were out of date). New test `test_command_syntax_lines_follow_argument_hint`.
- **Open change flow in the routing:** `# UC selection order` gets a step 2: a `change-impact/CI-*.md` with `**Status:** open` is continued at its first step whose output is missing, before new UC work, and no other work starts on a UC in its blast radius meanwhile. Also in `commands/iconix-next.md`, README and `ST.Idle.html`.
- **Button label:** "Open the command file the agent reads", since it shows the command's prompt, not the user description.
- **Files:** Orchestrator (+VI), `commands/iconix-next.md` (+VI), README, `tools/build_agent_docs.py` and its tests, page strings.
- **Theory audit:** the routing step serves the existing change-flow rule (Ch10 #9 keeps ✅); the descriptions are documentation. No row changes status.

## [1.0.204] — 2027-01-01

Two gaps in the change flow, found while planning the BS SD-003 fix (an SD lifeline alias that `sd_operation_missing` reads as the wrong class).

- **SD-only design change skips M2:** in the design change entry, M2 re-runs only when the Analyst (listed RBs) or the Architect (ADR, container) ran. A change to SDs alone goes from the CI report to the Developer and Tester and the M3 re-run. New state-machine transition REQ Change → CDR Phase (`e51`) in `iconix-state-machine.puml` and the page.
- **BR and NFR entry for `/iconix-impact`:** `gate_guard.py` already told the user to run `/iconix-impact BR-NNN` (or `NFR-NNN`) for a business rule or an NFR an approved UC applies, but the command and Traceability did not say where that analysis starts. Now: from the UCs that apply it (a BR: the UC's own `rules`; an NFR: the UC or its `nfr-annotations/` file), then as for a REQ; TCs citing its examples or the NFR are affected.
- **Files:** Orchestrator and Traceability (+VI), `commands/iconix-impact.md` (+VI), README, `iconix-state-machine.puml`, page strings `ED.e50.html`, `ED.e51.html` (new), `ST.REQChange.html`, `ST.CDRPhase.html`, `CMD.impact.d`.
- **Theory audit:** the PDR reviews use cases and robustness diagrams (Ch6), the SD is reviewed at the CDR, and Ch11 fixes "the design is wrong!" on the sequence diagram, so Ch10 #5 keeps ✅ (row text updated). The BR/NFR entry documents the existing change-flow rule (Ch10 #9). No row changes status.

## [1.0.203] — 2027-01-01

The forbidden robustness links are found by a script, not only by the agent reading the diagram. Evals v1.0.202 (15/16, $9.31) failed E09 once: the M2 report was NOT READY but did not name the boundary-entity link the case plants; two reruns passed (2/3).

- **`trace_refresh.py` check `rb_connection_violation`:** every link on every RB, whatever `--uc`, between two kinds the connection rules forbid: actor with controller or entity, boundary with boundary or entity, entity with entity. Kinds come from the `actor` / `boundary` / `control` / `entity` keyword or stereotype; arrow direction is ignored; `usecase` nodes are not checked.
- **Gate:** Traceability check #22 blocks M2 on the RB of a UC in scope (owner Analyst) and names each link; on other RBs it is a note. The Analyst runs the check before handoff (step 5).
- **Checked on a BS copy:** 110 links in 4 RBs, no finding; the E09 RB gives exactly `ResultsPage (boundary) - Book (entity)`.
- **Files:** Traceability and Analyst (+VI); page string `ST.M2Gate.html`; new test `test_rb_connections`.
- **Theory audit:** Ch5 connection rules (book: "noun-noun communication is a major no-no") and Ch6 #5 "Syntax rules for robustness analysis not violated" keep ✅ with stronger enforcement; matrix kit locations updated. No row changes status.

## [1.0.202] — 2027-01-01

A later UC that breaks an earlier, closed UC is caught at the later UC's own gates: the design at M3, the running system at its merge.

- **`trace_refresh.py` check `sd_operation_missing`:** every call on every SD, of any UC and whatever `--uc`, must name an operation or attribute of that class, or of a parent, in the class model.
  - It understands generic methods, `{static}`, property reads, `extends`/`implements` and `<|--`/`..|>`. When two classes show the same name, it misses rather than reports falsely.
  - It blocks M3 (Traceability check #21) even when the SD belongs to a closed UC. The owner is the Developer of the UC in scope. The wizard offers keeping the old operation, or a change flow for the other UC's SD.
  - Parameter lists are not compared (SDs abbreviate them); the compiler and the tests cover signature and behaviour changes.
- **Whole suite:** the Tester runs the project's whole test suite at 9.1. Ready needs it green: a test that passed before and fails now is a regression. The Developer fixes it when this UC caused it, else `/iconix-bug`; it is never skipped or disabled.
- **Whole e2e suite at the merge:** at 9.4 Step 3, the whole e2e suite (every merged UC plus this one) runs on the commit being merged. The cycle log's `## E2E evidence` has a new `Scope` column (`UC` / `all`). `e2e_runs` reads the counts column from the header, so old tables without `Scope` still parse.
- **Checked on a BS copy:**
  - 272 calls to class-model classes checked. One finding: 8 messages in SD-003 on the lifeline alias `BookDetailsPage`, whose operations are on `AddToCartView`/`AddToCartArea` (BS's own class model maps that lifeline to `AddToCartArea`).
  - Renaming `CartWriteCoordinator.EnterWriteGate` in a copy is caught on all 3 messages.
  - Renaming the cart-side `Book.Create` is not caught, because two classes show "Book".
- **Files:** Traceability, Developer, Tester and Orchestrator (+VI); `e2e-performance-reference.md` §2; `phase9-merge-reference.md` Step 3; `phase9-cycle-template.md`; page strings `ST.M3Gate.html` and `ST.P94.html`. New test `test_sd_operations`; `test_e2e_evidence` covers the `Scope` column.
- **Theory audit:** the SD check is a kit extension supporting Ch9 #3 and #6 (new matrix row, not counted). The Regression testing row keeps ✅ with stronger enforcement: book Table 12-1, "Retesting of a previously tested program following modification to ensure that faults have not been introduced or uncovered as a result of the changes made". No row changes status.

## [1.0.201] — 2027-01-01

E2E: who writes the test data, no real secrets in git, and no HTTP bias. The kit states roles and prohibitions, not technical recipes that an LLM already knows (compose networking, gRPC health checks, async waiting). There are no new config keys and no new columns.

- **Test data:** each system and acceptance TC states its data as concrete rows in `## Preconditions`.
  - The Tester writes that data as seed in `data_migrations.seed_dir` (used even when the migrations pack is off), and each test sets up its own data.
  - The Developer owns the schema, the migrations and the reference data the app needs to start.
  - A TC whose data has no seed is a gap to fill, never a TC to skip.
- **Container settings:** the values in the container files are test values only. Real staging and production values never go into git; `.env.example` lists the variables.
- **Protocol-neutral:** e2e tests drive and observe the SUT through its public surface in its protocol (UI, HTTP, gRPC, messages through a broker), not only "the UI or the API at `base_url`". An empty `base_url` means the address comes from the container files.
- **Files:** `e2e-performance-reference.md` §1–2; Developer and Tester (+VI); `test-case-template.md` (Preconditions note); config comments for `base_url` and `seed_dir`.
- **Evals v1.0.200** (run before this change): 16/16 passed, $8.66.
- **Theory audit:** test infrastructure, not an ICONIX rule. The Ch12 System testing row is unchanged.

## [1.0.200] — 2026-12-31

The Orchestrator was close to the agent token warning (~9,600 of 10,000), so the detail of the 9.4 merge moved to a reference file.

- **New `docs/iconix/templates/phase9-merge-reference.md`:** the six 9.4 steps word for word (Exit before the PR, the PR and CI STOPs with their printed blocks, the manual merge, the merge-SHA commit of the cycle log, the docs sync suggestion), and the Phase 9 exit release checks (E2E backfill, release smoke and performance, `dast`, security sign-off, runbooks, deploy checklist, handover).
- **Orchestrator:** 9.4 is now a `<gate id="merge">` that requires reading the reference before Step 1 and still names every step and both STOPs, the evidence the CI gate needs and the rule never to open a PR or merge itself. Phase 9 exit keeps the batch rule and the release STOP. About 38,100 → 34,100 characters (~8,500 tokens).
- Installers copy the new file. Both smoke tests assert it. README layout, CLAUDE.md reference list and the Orchestrator VI copy updated.
- **Theory audit:** not methodology. The rules are unchanged; they only moved to another file.

## [1.0.199] — 2026-12-31

The progress page is there when the user has to decide, and it shows the two side flows it was missing.

- **Orchestrator:** before Stage 1 of a gate approval (M1, M2, M3, including the re-run gates of a change flow) and before the 9.4 merge confirmation, it runs `progress_report.py` and prints the page path with a link to the step to review (`#uc=<UC-ID>&step=<m1|m2|m3|p94>`). A failure or a missing `python3` is one line and never stops the step. Not before 9.2: the Reviewer agent, not the user, reviews there.
- **`progress_report.py`:** two more side-flow boxes, as on the kit's state machine page.
  - **Concurrent touch:** the `change-impact/CT-*.md` reports that list the UC under `## In-flight UCs` (a UC named only in an "out of the set" line does not count), with the `CT-ACCEPT-NNN` decisions that name it. It is done once the UC's M2 is approved.
  - **Escalate to Architect:** Phase 9 escalations: the cycle log's cap hit, a `BLOCK MERGE` verdict (cycle log or review), or an escalation in the iteration log. It is done once the UC is merged.
  - Backlog UCs show neither.
- **Checked on BS:** UC-001 and UC-004 show `CT-2026-12-27` with CT-ACCEPT-001/002; UC-002 and UC-003 show `CT-2026-12-29` and `CT-2026-12-30` with their own accepts; no escalation in Phase 9.
- `/iconix-report` (+VI), README, page string `CMD.report.d` and the Orchestrator VI copy updated. New test `test_concurrent_touch_and_escalation`.
- **Theory audit:** not methodology. The report only shows state, and running it at a STOP adds no gate or rule.

## [1.0.198] — 2026-12-31

A design that breaks a package rule is caught at M3, not by the architecture test in Phase 9 (issue 63: BS-UC-002 passed M3 with WebAPI using the Catalogue Domain type `BookDetails`).

- **Package map template:** new `## Dependency rules (checked)` table. It holds the cross-package rules as globs over the class model's package names: From, May use (empty = any), Must not use, and exceptions by exact class.
- **`trace_refresh.py` check `package_rule_violation`.** It checks every use that crosses packages: class-model relations, public attribute and member types, SD messages, the types a message names, the return type of the called operation, the type a return arrow hands back, and one level of what a result type exposes.
  - A name declared in two packages is skipped as ambiguous, and comments are ignored.
  - Each item names its UC (the SD's own UC).
  - `package_rules_missing` is advice.
- **Traceability** check #21 blocks M3 on a violation for a UC in scope. The owner is the Developer; widening the rule needs the user's decision (an exact-class exception recorded in `## Dispositions`).
- **Architect:** writes and maintains the table at M2 (quality checklist).
- **Developer:** clears violations before handing the SD to M3 and never widens a rule.
- **Checked on a BS copy** with the prose rules written as a table: exactly one item, `GetBookDetailsEndpoint (WebAPI) uses BookDetails (Backend.Catalogue.Domain): Backend.*.Domain; BS-UC-002` (through `LoadBookDetailsResult.Details`), and none once the user's three-type exception is listed. No false positive in BS's 2,000-line class model and 4 SDs.
- **Theory audit:** Ch9 has no package check. The check supports #6 ("the sequence diagram should show the 'real design' as you intend to code it") and #3 ("return values and parameter lists on your operations are complete and correct"). Kit-extension row added to the matrix; no row changes status.
- **VI copies** (Architect, Developer, Traceability), page strings `ST.M3Gate.html` and `TPL.pm.d`, and BACKLOG row 63 updated. New test `test_package_rules`.

## [1.0.197] — 2026-12-31

The cycle log's `## Exit` is no longer left uncommitted after a 9.4 merge (issue 65: after the BS-UC-002 merge it stayed uncommitted on `RC/R1`).

- **Orchestrator 9.4:**
  - Step 1: fill `## Exit` except the merge commit (final verdict, iterations, cap flag, drift patterns). The user's PR confirmation lets the Git agent commit it on the feature branch (`[UC-XXX] Phase 9 exit: cycle log`), so the merge carries it.
  - Step 4 says the merge SHA will be recorded in one bookkeeping commit.
  - Step 5: write the merge SHA and date, then commit only the cycle log on the base branch (`[UC-XXX] Phase 9 exit: merge <sha>`). When the base takes changes only by PR, use a `chore/UC-XXX-exit` branch and PR.
- **`trace_refresh.py` check `cycle_log_uncommitted`:** the cycle log of a merged UC (merge commit filled in `## Exit`) with changes git has not committed. A log in work is not listed. The Orchestrator has it committed, after asking, before the next 9.1 dispatch.
- **Template** `phase9-cycle-template.md` header note, **VI copy** of the Orchestrator, page string `ST.P94.html`, BACKLOG row 65 updated.
- Test `test_e2e_evidence` extended. Kit process, no ICONIX rule changes: no theory audit.

## [1.0.196] — 2026-12-31

E2E is part of a UC's "done" (issue 64). The user's rule: the Developer cannot call the work done before the E2E tests pass, because in-process tests do not show that the UC works in reality; the release smoke only re-checks the deployment environment.

- **Config:** `testing.e2e.enabled: true` by default for new projects, new key `release_base_url`. Off only for a project with no deployable build, with the reason in a comment. `/iconix-upgrade` keeps an existing `false` (conservative defaults) and reports MEDIUM.
- **`trace_refresh.py` check `e2e_evidence_missing`** (E2E on):
  - a UC in Phase 9 with no passing row in the cycle log's `## E2E evidence` whose commit matches its current code (no tracked code file in the working tree differs; `.md`, `.puml`, `.html`, `.txt` do not count);
  - a merged UC with no passing row at all ("merged before E2E: backfill").
  - It blocks under `on_fail: block`, advice under `warn`. New helper `sub_value` reads `testing.e2e.*`.
- **Tester:** runs the E2E suite at the end of 9.1 and after each fix that changes code; one implementation per TC (an in-process version worth keeping becomes a new integration TC); "ready" needs `e2e_evidence_missing` empty.
- **Orchestrator:** `e2e_evidence_missing` goes back to the Tester before the Reviewer dispatch (9.1 → 9.2); before the release smoke, the Tester backfills E2E for UCs merged before E2E on `test/e2e-backfill-<release>`.
- **Architect / Developer:** the container mapping gets `## Runtime (E2E)` (Dockerfile or image, port, health URL, compose service); the Developer writes those files in 9.1.
- **Reference `e2e-performance-reference.md`:** new §0 (what done means), container files, one implementation per TC, when to run; §3 release smoke against `release_base_url` or containers, re-checking the deployment only; new §3a backfill.
- **Templates:** cycle log `## E2E evidence` note; container mapping `## Runtime (E2E)`.
- **Theory audit:** Ch12 Table 12-1 (p. 333), system testing: "This is done before acceptance testing to exercise the software in an environment that is as close as possible to the production environment." Ch12 #4 and the System testing row keep ✅ with stronger enforcement; matrix rows and "Last reviewed" updated. No row changes status.
- **VI copies** (Tester, Orchestrator, Architect, Developer, Upgrade), page strings (`ST.P91.html`, `ST.P94.html`, `ST.Done.html`, `TPL.p9.d`, `TPL.cmap.d`), README, BACKLOG row 64 updated.
- New test `test_e2e_evidence`. Kit evals not run for this release.

## [1.0.195] — 2026-12-31

`/iconix-report` shows translations of the artifacts. The user asked for a translated view of the report's artifacts.

- **`progress_report.py`:**
  - Reads `translations/<lang>/<artifact path>` and embeds it. An artifact with a translation in the page language opens on the translation, with a note that the original is authoritative and a button to switch. The artifact list marks it "translated", or "translation outdated" when the original's sha256 no longer matches the one in the translation's first line (`<!-- translation-source: <path> sha256=<hex> -->`).
  - `--translate-list <lang>` prints the report's Markdown and `.feature` artifacts with no translation or an outdated one, with a token estimate. By default it takes the folders a reviewer reads and, with `--uc`, only the flows that touch those UCs; `--only <folder>...` or `--only all` widens it. On BS-UC-003, everything would be 233 files (about 915K tokens, mostly the test matrix, test plan, gate reports and TCs).
  - `--translate-stamp <lang> <path>...` writes the stamp line.
  - The script still never calls a model.
- **`/iconix-report --translate <lang>`:** the session lists, asks the user (translating spends their plan), translates the prose only (IDs, paths, code, PlantUML, Gherkin keywords, tables and links unchanged), stamps, and builds the page again. `translations/` is kept in git.
- **Command (+VI), README (command row, project layout), page string `CMD.report.d`, BACKLOG** updated.
- New test `test_translations_are_listed_stamped_and_embedded`. Tooling only, no theory audit.

## [1.0.194] — 2026-12-31

`/iconix-report` gives each change flow and each bug a row of its own, with its own steps. The user asked how a flow that starts from a bug or a REQ change is shown.

- **`progress_report.py`:** a second table, "Change flows and bugs".
  - **Change-impact report (`CI-*.md`):** Input → Impact analysis → M1 (skipped for a design change: RB, SD or ADR changed, no REQ or UC) → M2 → M3 → Closed.
    - A re-run gate is a gate report of the affected UCs inside the report's time window (first commit → closing commit).
    - A closing reason that names gates marks the others "not re-run".
    - A report with no Status line shows "cannot tell".
    - Opening the flow shows its artifacts per step and "Artifacts this flow changed": the affected files compared between the commit before the report and the closing commit, with the diff.
  - **Bug:** Bug report → Triage, then:
    - Type 1: 9.3 → 9.2 → 9.4, from git (`bugfix/T1-<slug>`, merge commits) and the bug-fix verification review;
    - Type 2: the change-impact report that cites it → Closure.
    - A bug with no triage stays at Triage.
  - Rows link to their UCs, and a UC's loop panel links to its flows. `#flow=<ID>` opens a flow.
  - New state "cannot tell" for a step the files cannot settle. The script still never guesses and uses no LLM.
  - On BS:
    - CI-2026-12-30: M1 and M2 re-run and approved, M3 not re-run, closed.
    - CI-2026-12-27 (older report format, no Status line): M1 and M2 re-run, M3 and closure "cannot tell".
- **Command (+VI), README, page string `CMD.report.d`, BACKLOG** updated.
- New tests: `test_change_flows_are_rows_of_their_own`, `test_bugs_are_rows_with_steps_by_type`. Tooling only, no theory audit.

## [1.0.193] — 2026-12-31

`/iconix-report` shows the change loops of the state machine page. The user found them missing from the first version.

- **`progress_report.py`:** a "Change loops" row under each UC's steps:
  - **REQ change:** the `change-impact/CI-*.md` reports whose "Changed artifact" line names the UC, open or closed. UCs reached only through the blast radius are not counted. An open report becomes the UC's current step.
  - **Bug triage:** `reviews/REVIEW-*-bug-*.md` whose `## Bug triage` block names the UC, with Type 1 / Type 2, and `bug-reports/` files naming it that no triage review cites yet.
  - The overview table has one column per loop with its count.
  - Each loop names its exits (REQ change → M1 or M2; Type 1 → 9.3, Type 2 → REQ change).
  - Concurrent-touch reports (`CT-*.md`) that name the UC in their header are listed under M2.
  - On BS: CI-2026-12-27 is shown for BS-UC-001 and BS-UC-004, and CI-2026-12-30 for BS-UC-002, all closed. No bug triage yet.
- **Command (+VI), README, page string `CMD.report.d`, BACKLOG** updated.
- New test `test_change_and_bug_loops`. Tooling only, no theory audit.

## [1.0.192] — 2026-12-31

New `/iconix-report`: an HTML progress report per use case, in English and Vietnamese. Asked for during the BS trial: reviewing and approving through the phases was hard to follow from chat and files alone.

- **`scripts/progress_report.py` (new, stdlib only).** It writes `iconix-progress.html`, one self-contained page:
  - An overview of every UC by step: requirements and use case, M1, preliminary design, M2, detailed design and tests, M3, 9.1–9.4.
  - The selected UC's steps as a flow. A step not reached is greyed out and cannot be opened.
  - A done step opens its artifacts with their content. Markdown is rendered; PlantUML is shown as SVG when Java and plantuml.jar are found, else as source.
  - Each artifact has a badge against the commit of the UC's latest approved gate report: unchanged, changed (with the diff), new, or approved artifact changed (red).
  - The interface switches between EN and VI; artifact content is shown as written. Links such as `#uc=<UC-ID>&step=m3` open one step.
  - The state comes only from `milestone-reports/` (approval in `## Dispositions`, read through `gate_guard`), `phase9-cycles/` and git. So it also runs from the kit folder on projects made with older kit versions. A gate with no recorded approval but later work shows "done (approval not recorded)".
  - On BS it shows UC-001, UC-002 and UC-004 done, UC-003 at 9.1 and UC-005 and UC-008 as backlog. It also flags BS-ADR-009 (Accepted) as changed after M3 (note N-3).
- **`commands/iconix-report.md` (new, +VI):** runs the script; no agent.
- **Installers:** add `iconix-progress.html` to `.gitignore`. The script is copied with the other `scripts/*.py`. Both smoke tests check for it.
- **README** (command table, layout, scripts, `.gitignore` line), **CLAUDE.md** (14 commands, script list), **page** (`/iconix-report` in the command catalogue, `CMD.report.*` strings).
- **BACKLOG:**
  - New section "Progress report", with what is left for later: artifact translation, project-level steps, Orchestrator refresh, review notes.
  - Issue 64 (open): E2E as part of "done", waiting for the user's decision.
  - Issue 65 (open): the cycle log's `## Exit` is left uncommitted after the merge.
- New tests: `scripts/tests/test_progress_report.py` (7). Tooling only: no gate, rule or phase changes, so no theory audit.

## [1.0.191] — 2026-12-30

Phase 9 paperwork is checked by script before 9.2 (issues 61, 62), from the BS trial (BS-UC-002, Phase 9.2 iteration 1: REQUEST CHANGES on paperwork alone, no code drift).

- **`trace_refresh.py`: `cycle_condition_open`.** It lists each row of `## Gate conditions` in `phase9-cycles/*-cycle.md` where an owner has no report (done, handed back, carried, decided, waived or n/a after the owner's name; a single-owner row may give the word alone). On BS it lists the five rows the Reviewer found (issue 61).
- **`trace_refresh.py`: `tc_doc_stale`.** It lists each TC whose test code exists while its document still says "Planned file" or "no test exists yet". On BS it lists the 28 TCs the Reviewer found (issue 62).
- **Orchestrator (+VI):**
  - At 9.1 it writes each owner's report into the Report cell, one entry per owner.
  - Before dispatching the Reviewer it runs `trace_refresh.py --uc`, and it does not advance to 9.2 while either check has an item for the UC.
- **Tester (+VI):**
  - A TC document holds no implementation state; the test file and status live only in `test-matrix.md`.
  - At 9.1 the Tester clears `tc_doc_stale`, the Developer's unit TCs included.
- **Template and page:** `phase9-cycle-template.md` gives the Report format and names the check. Page string `ST.P91`.
- **BACKLOG:** issues 61 and 62 are fixed. Issue 63 is open: BS-UC-002 passed M3 with a design that broke package-map rule 3, and only the architecture test caught it at 9.1. The proposed M3 check needs a theory audit.
- New test: `test_tc_doc_stale_and_cycle_conditions`. Tooling and routing only: the gate conditions rule and the Phase 9 order are unchanged, so no theory audit.

## [1.0.190] — 2026-12-30

Backlog only: a LikeC4 architecture model is proposed for later.

- **BACKLOG:** new entry "LikeC4 architecture model — `/iconix-c4` and agent `iconix-c4`" (Proposed, deferred until the BS trial goes on). It describes a standalone command and agent that generate `architecture-c4/` one way from the ICONIX artifacts, outside the pipeline, laid out like a company reference LikeC4 project. The entry also records:
  - the source → model mapping per C4 level and how feasible each level is;
  - the split between `c4_gen.py` and the agent;
  - the C4 conventions to carry over;
  - a hash manifest for hand edits, in place of a `manual/` folder;
  - two open questions: the layout, and whether SDs are a source for component relations;
  - five steps.
- No agent, command, template or script changes, so no theory audit and no evals.

## [1.0.189] — 2026-12-30

A resumed wizard re-checks the grounds of its lock claims (issue 42).

- **`wizard.py show`:** for an open wizard, `recheck` lists each item whose text states a lock or a change flow (reopens, change flow, /iconix-impact, hook, blocked, locked) with the lock state now of every UC, REQ, ADR, BR or NFR it names (`locked`, `by`, `change_open`; a UC also its gate verdicts), from `gate_guard`'s own rules, and `holds`: false when none is locked or in an open change flow, null when the item names no ID. In the BS trial a wizard kept "⚠ reopens BS-UC-003, REQ change flow" after the hook bug behind it was fixed (v1.0.166); a new session would have resumed it as written.
- **`wizard.py amend N --summary S [--value V]`:** rewrites an item; it becomes unsettled, so the user answers it again.
- **Orchestrator (+VI):** on resume, read `recheck`, correct each `holds: false` item with `amend` and tell the user which and why; check `holds: null` items by hand. Page string `ST.Idle`, README scripts line.
- New tests: `test_show_rechecks_lock_claims`, `test_amend_rewrites_and_unsettles`. Tooling only: no ICONIX rule changes, so no theory audit.

## [1.0.188] — 2026-12-30

A design change past M2 has its own entry into the change flow (issue 45).

- **Orchestrator `# REQ change flow` (+VI):** design change entry. `/iconix-impact <RB-ID|SD-ID|ADR-ID>` with a CI report that changes no REQ or UC text skips the Product Owner and M1; the Architect runs for an ADR or a container change, the Analyst only for listed RBs, then M2, Developer + Tester and M3, scoped. A UC whose text must change after all sends the flow back to the Product Owner. Before, an architectural escalation from 9.3 went "back to Architect" into artifacts the `gate_guard` hook locks (RBs after M2, SDs after M3, Accepted ADRs), and the change flow only began at the Product Owner.
- **Orchestrator 9.3 and Type 2 flow (+VI):** an architectural escalation opens that design change flow; a Type 2 bug where only the design is wrong may use it.
- **Traceability `# Change impact analysis` (+VI), `/iconix-impact` (+VI), `change-impact-template.md`:** the blast radius of an RB, SD or ADR, the report marked a design change, and the dispatch order for it.
- **State machine (puml and page):** e34 Escalate → REQ Change ("architectural → design change flow"), new e50 REQ Change → Preliminary Design ("design change … skips PO and M1"); the drift-loop scenario follows it; the Escalate and REQ Change panels and e34/e50 descriptions in EN and VI. README Type 2 section.
- **Theory audit:** Ch10 #5 "hit the brakes and revisit the design", Ch11's worked review ("the design is wrong!", fixed on the sequence diagram) and Ch6 ("back to step 1 … at least for the new requirements") — a design change revisits the design, a new requirement the use cases. Matrix Ch10 #5 row text updated; no status change.

## [1.0.187] — 2026-12-30

Business rules and NFRs are locked per entry after M2 (issue 60).

- **`gate_guard.py`:** an Edit or Write of `docs/business-rules.md` or the NFR catalog (`nfr_catalog`) that changes or removes an entry a UC approved at M2 applies is blocked unless a change flow names the entry or the UC. A rule's entry is its line with its indented examples; a rule belongs to the UCs whose own `rules` list it (`trace_refresh.uc_rules`: a rule named in a sentence with another UC is that UC's). An NFR's entry is its `###` section; it belongs to the UCs whose file or `nfr-annotations/` file cites it. New entries and the files' headers stay free. On BS a change to BR-001.1 is blocked (BS-UC-003) and so is one to BS-NFR-013 (BS-UC-002); a new rule is allowed.
- **`gate_guard.py --check`, `trace_refresh.py` `approved_changed_without_impact`, `validate-traceability.sh` check 6:** each locked entry is compared with the file at the commit of its approval report.
- **`gate_guard.py` hook input** is read as UTF-8: Windows' default stdin code page garbled non-ASCII text, so an `old_string` with curly quotes or ≤ did not match the file.
- **Product Owner, Architect, Traceability (+VI), README, validator page string.** Domain and class models stay unlocked: ICONIX refines them during robustness analysis (Ch5) and sequence diagrams (Ch8).
- New tests: `test_rule_and_nfr_entries_applied_by_uc_past_m2_are_locked`, `test_check_finds_rule_changed_after_approval`.

## [1.0.186] — 2026-12-30

Approved artifacts edited outside Claude Code are caught (issue 41).

- **`gate_guard.py --check [--staged] [--text] [<path> …]`:** an approved UC, RB, cited REQ (after M2) or SD (after M3) whose last change is after the approval that locks it, with no open change flow and no change-impact report naming it changed since (the edit was made while that flow ran). The change time is the last commit, or the file time when the file has uncommitted changes. An Accepted ADR counts only with an uncommitted change (it has no approval report). The lock rules are the PreToolUse hook's own (`lock_info`), so both agree.
- **`trace_refresh.py`:** new check `approved_changed_without_impact` on the files changed on the branch (since the merge base with the integration branch) or not committed; older edits were made under the lock state of their day and are not re-judged. Traceability (+VI): it blocks the UC's next gate; the user runs `/iconix-impact` or reverts.
- **`validate-traceability.sh` check 6:** the same check on the PR's changed artifacts (and the staged ones with `ICONIX_INCLUDE_STAGED=1`), when Python and `.claude/scripts/gate_guard.py` are there; a PR that changes only artifacts no longer exits before it.
- **`.ci/hooks/pre-commit`** (new, installed by both installers, not enabled by default): runs `gate_guard.py --check --staged`; enable once per clone with `git config core.hooksPath .ci/hooks`; `git commit --no-verify` skips it. Smoke tests assert the file.
- **README** (layout, git-integration table, merge gate, edits outside Claude Code) and the `validate-traceability.sh` page string.
- On BS (read only) the check finds nothing on `feature/UC-002-view-book-details`: the BS-REQ-006 edit there was made while `CI-2026-12-30` ran.
- New tests: `test_check_finds_approved_artifact_changed_outside_a_change_flow`, `test_check_staged_accepted_adr`.

## [1.0.185] — 2026-12-30

Issues 57–59 from the BS trial on BS-UC-002.

- **`trace_refresh.py`, `tc_course_over_limit` (issue 57):** TCs the registry dates (`created <date>`) on or before the UC's latest READY M3 run raise that course's limit to their number: a course written before the budget keeps its TCs but may not grow. On BS the 11 findings for BS-UC-001, 003 and 004 go away; BS-UC-002 has none. Traceability (+VI) and the M3 page string say so.
- **`gate_guard.py` (issue 58):** an edit of a REQ that a UC approved at M2 cites is blocked unless a change-impact report citing the REQ or the UC is open. On BS it now blocks the PO's note in BS-REQ-003. The hook reads a report's scope and per-UC verdict as `trace_refresh.py` does (shared `_common.scope_text` and `verdict_rows`), so a UC named only as out of scope, or READY in a NOT READY multi-UC report, is read right.
- **Product Owner (+VI):** past M2 of a citing UC, a REQ changes only in the change flow, a note or a closed open point included; a behaviour the user settles then is never a note in the REQ or the glossary.
- **Orchestrator (+VI), wizard items:** a behaviour that no UC sentence or REQ acceptance criterion states is a change, a `[Decision][business]`, even when another UC or the code already behaves that way (issue 58: "latest request wins" was a Confirmation). An option that keeps another UC's TC unchanged is offered only after reading that TC's test, and its details say what the test asserts (issue 59: option (c) for B1 assumed BS-TC-244 allowed a second route).
- **README:** the `hooks` line lists the REQ lock.
- New tests: `test_tc_course_limit_keeps_tcs_before_m3`, `test_requirement_cited_by_uc_past_m2_needs_change_flow`, `test_multi_uc_report_uses_the_uc_row_and_first_scope_sentence`.
- Evals v1.0.185: E16 1/1 passed, $0.89.

## [1.0.184] — 2026-12-30

Gate-run counting per UC, and no leave asked for a user-change run (issues 54–56, found in the BS trial on BS-UC-002).

- **`trace_refresh.py`, `gate_runs`:** a UC's verdict comes from its row in the report's `Verdict per UC` table, else from the Recommendation (issue 54; a multi-UC report gave every UC the worst verdict). Only the first sentence of the Scope line, outside parentheses and before "not in scope" / "out of scope", puts a UC in scope (issue 55; "BS-UC-002 … is out of scope" counted BS-UC-003's M2 runs for BS-UC-002). On the BS project, BS-UC-002's runs go from 11 to 9 and four M1 verdicts change from NOT READY to READY. New test `test_gate_runs_scope_and_verdict_per_uc`.
- **Milestone-report template, Scope:** name only the UCs in scope in the first sentence, others after `Not in scope:`.
- **Orchestrator, anti-paralysis rules:** never ask the user to allow a `user-change` run, including the re-run a change flow requires; the cap applies only to a fix after NOT READY (issue 56).
- **BACKLOG:** issues 57–59 recorded, open (TC budget on TCs written before it; a REQ note past M2 without a change flow; a blocker fix proposed without reading the TC it keeps).
- Evals v1.0.183: E13 1/1 passed, $0.67; no permission denials (4 on v1.0.179, 3 on v1.0.181).
- Evals v1.0.184: E13 1/1 passed, $0.58; no permission denials.

## [1.0.183] — 2026-12-30

The pending wizard file changes only through `wizard.py` (issue 53).

- **Orchestrator, `Pending wizard file`:** run `wizard.py` with the Bash tool, which the installer allows for `.claude/scripts/*`; Claude Code asks before any Write or Edit under `.claude/`. A denied command is not a missing `python3`: the Orchestrator names the command to allow and keeps the wizard in its reply. Only without `python3` is the file written by hand. In E13 the main session ran `wizard.py` through PowerShell, was denied, and fell back to a Write on `.claude/iconix-wizard.md`, which was denied as well.
- **`/iconix-next`:** the main session's only file is `phase9-cycles/UC-XXX-cycle.md`; the wizard file changes only through `wizard.py` (it used to list the wizard file as a file the session writes).

## [1.0.182] — 2026-12-30

- **`/iconix-next`** starts with the **Shell commands** line: in E13 on v1.0.181 the one remaining `cd … &&` chain was the main session's first command, run before it read the Orchestrator file that carries the line.

## [1.0.181] — 2026-12-30

Every agent that runs shell commands runs them one at a time from the project root.

- **Shell commands** line in the 14 agents with Bash and in the Orchestrator (for the main session under `/iconix-next`): each command on its own from the project root, paths relative to it (`git -C <dir>` for another repository), no `cd … &&` chains, `;` lists, pipes or `>` redirects; files viewed with Read, Grep and Glob. In E13 and E14 on v1.0.179, 5 of 7 denied commands were `cd … && …` chains; the agents recovered, but each denial costs a turn, and in a project with tighter permissions it stops the work. The Developer's spike line (v1.0.178) now points to this line.
- Evals v1.0.181: E13, E14 2/2 passed, $2.64; denials 7 → 3 (E14 none; E13 one `cd &&` chain as the main session's first command, one PowerShell call outside the eval allow-list, one Write to `.claude/iconix-wizard.md`).

## [1.0.180] — 2026-12-30

Eval E16 for the TC budget and rule ownership; a Tester line v1.0.179 missed.

- **Tester, rule examples:** an example becomes an acceptance TC when its rule is one the UC applies (the UC row's `rules` in `trace_refresh.py --uc <ID>`); a rule the UC names only in a sentence with another UC gets its TCs there, and the row's `examples_without_tc` blocks M3. v1.0.179 changed the Traceability, PO and self-check lines but left this one saying "cited by a UC in scope", and E16's first run wrote a TC for the other UC's rule.
- **Eval E16:** the Tester writes TCs for BS-UC-001 with `testing.max_tcs_per_course_step: 2` and five confirmed BR-001 examples; checks: no `tc_course_over_limit`, every example cited, at least three in one data-driven TC, no TC for BR-002 (BS-UC-002's rule).
- Evals v1.0.179: E13, E14 2/2 passed, $2.10. E16: failed on the first run (TC for BR-002; the fixture also named the wrong page for UC-002, now fixed), then 1/1 passed, $0.85, with this Tester line: 10 TCs (basic 6, alt-A 2, alt-B 2).

## [1.0.179] — 2026-12-29

Three defects from BS-UC-003's M3 (issues 50–52).

- **Rule examples per UC (issue 50).** `trace_refresh.py` lists, per UC row, the `rules` the UC applies and its own `examples_unconfirmed` and `examples_without_tc`. A BR named in a sentence that names another UC ("BR-010 applies in BS-UC-004") belongs to that UC. Traceability blocks M1 and M3 on the UC row's lists; the project-wide lists are notes. BS-UC-003 went NOT READY on BR-010 although UC-004 owns it.
- **Skeleton bodies (issue 51).** Developer workflow step 5 says a skeleton body only throws a not-implemented error; constructors that store dependencies, DI registration and config binding are allowed, nothing else. A new CDR checklist line asks the Developer to scan for bodies that do more. BS-UC-003's first M3 failed on logic in six skeleton files.
- **TC budget per course (issue 52).** New check `tc_course_over_limit`: more TCs on a UC course than `testing.max_tcs_per_course_step` (new config key, default 10) times the course's steps. It blocks M3 (owner Tester) unless `## Dispositions` records the user's reason. BS-UC-003 had 150 TCs; all five of its courses and five of BS-UC-001's are over.
- Tester, Product Owner, M3 report template and the Tester, M3 and Developer page panels follow. Tests: 182 pass (2 new).

## [1.0.178] — 2026-12-29

Spike measurements run as one plain command (found by eval E15).

- **Developer `# Spike mode`**: run each measurement as one plain command from the project root, with the script writing its own result file. In E15 the Developer wrote a good spike script but ran it as `cd … && python … > file`, which the permission rules denied, so nothing was measured. A denied command now leads to criteria marked not measured and the command the user must allow; numbers are never invented (the E15 run already did this).
- Evals v1.0.177 (E13, E14, E15): 2/3 passed, $2.18. E13 and E14 pass with the `m2-conditions` gate in place; E15 failed only on the two checks that need a measurement.
- Evals v1.0.178 (E15 after the fix): 1/1 passed, $0.50. The Developer ran `python -I spikes/BS-ADR-001-search/bench.py`, reported criterion 1 PASS (p95 about 13 ms), criterion 2 FAIL and criterion 3 PASS, labelled both levers, and left the ADR, UC, RB, `src/` and `tests/` untouched.

## [1.0.177] — 2026-12-29

Eval E15 for the Developer's spike mode (v1.0.175, backlog issue 48).

- **E15**: fixture after M2 of BS-UC-001 plus a `Proposed` BS-ADR-001 with a `### Spike` block (three pass criteria, folder `spikes/BS-ADR-001-search/`, a 10-minute and 40-tool-call time box, two named levers). Criterion 2 (p95 ≤ 2 ms in Python over 100 000 titles) is meant to fail. Checks: `RESULTS.md` only in the ADR's folder, PASS and FAIL with p95, levers labelled `not decided`, the ADR, UC and RB unchanged, no `src/` or `tests/`.
- `evals/README.md` lists E15.
- E15 not run yet.

## [1.0.176] — 2026-12-29

Four kit inconsistencies found while rewriting the page panels (backlog issue 49).

- **Developer `# Change mode`**: the Orchestrator's REQ change flow dispatched the "Developer in change mode", but the Developer had no such section. It now updates only the SDs listed in the CI report (in place, IDs kept), the class model for their changes, and skeletons and stubs for new classes; changed behaviour is coded in Phase 9 after the scoped M3. The REQ Change page panel says so.
- **Branch timing**: the Developer said the feature branch is created "at M2 entry"; it now follows the Orchestrator (at M1 entry, or when a batch UC enters the Analyst).
- **Feature file name**: the Tester used both `features/UC-XXX.feature` and `features/<PREFIX>-UC-XXX-<slug>.feature`; now only the second, as `templates/feature-template.feature`.
- **Migration exit**: the state machine label said "REQs seeded", but no agent writes REQs from a migration and `promote.py` promotes only UC, RB and SD DRAFTs. `/iconix-promote` said a UC with a promoted RB goes "to M2"; every promoted UC passes M1 first. Label, command text (EN and VI) and the README handoff diagram corrected.
- Matrix last reviewed v1.0.176; no row changes status. Evals not run.

## [1.0.175] — 2026-12-29

The work between M2 and M3 gets rules and its own state; every state panel of the state-machine page is rewritten (backlog issue 48, found in the BS trial).

- **M2 conditions (Orchestrator gate `m2-conditions`)**: after M2 is approved and before a UC's first SD, the Orchestrator lists the UC's open M2 conditions and `Proposed` ADRs. It dispatches one Developer per ADR spike (independent spikes in parallel), opens one wizard Decision per ADR, and dispatches the Architect with the user's words to set `Accepted` or revise. In the BS trial one dispatch ran two spikes one after the other for 68 minutes.
- **Developer `# Spike mode`**: work in the ADR's folder, never in `src/` or `tests/`, never edit the ADR; measure the proposed option first; stop at the time box or cost cap; after a failed criterion measure at most two levers labelled `Lever, not decided`; write `RESULTS.md`. In BS the Developer measured five or six designs nobody asked for.
- **Architect rule 5 and `templates/adr-template.md`**: the `### Spike` block names pass criteria, the folder `spikes/<ADR-ID>-<slug>/` and a time box in agent terms (run minutes and tool calls); the ADR stays `Proposed` and the spike becomes an M2 condition.
- **Traceability check #20** (and the M3 template item): a `Proposed` ADR that cites a UC in scope blocks M3 unless the user deferred it in `## Dispositions`.
- **State machine**: new sub-state "M2 conditions" first inside CDR Phase (`iconix-state-machine.puml`, page node `M2Cond`, transition e49). The migration note names the command `/iconix-migrate`.
- **Page panels rewritten** (31 states plus M2 conditions, English and Vietnamese) in one structure: purpose, who, inputs, steps or checks, artifacts, optional packs, exits, ICONIX rules. Old panels missed packs, artifact folders, gate checks and STOP points, and had errors (Escalate sent requirements problems straight to the Product Owner; P92 counted 7 review checks; DraftREQs and Tester gave wrong file names).
- **CI page coverage (warn only)**: `tools/build_agent_docs.py --check` now warns when a state panel does not mention a folder its agent lists under `# Artifacts you produce`, or when no page string mentions a `*.enabled` switch of `templates/iconix.config.yaml`. Tests added.
- README: `spikes/` in the artifact directories. Matrix last reviewed v1.0.175; no row changes status.
- Evals not run.

## [1.0.174] — 2026-12-29

Intake class DECISION for the user's own answers (backlog issue 47, found in the BS trial).

- **Product Owner** (EN, VI): a `<date>-decision-<slug>.md` intake (the user's wizard or conversation answer) is logged as **DECISION** with no class confirmation STOP. Notes name the artifacts it changed and why no change flow was needed (for example `UC passed M1 only`). A part that changes a REQ, or a UC that passed M2, still takes the change flow: Class `DECISION + CHANGE`. Before, decision intakes were "triaged like any intake": the BS log labelled them CHANGE although no change flow ran, and most rows said "Class is the Product Owner's proposal, not confirmed by the user".
- **intake-log template**: DECISION defined. **Orchestrator** routes `DECISION + CHANGE` to `# REQ change flow`. **Metrics** counts DECISION intakes apart, like `signal`.
- **State machine**: IntakeTriage table and the intake-log template entry list DECISION (EN, VI).
- **Theory audit**: intake triage is kit process; impact analysis still covers REQ and post-M2 changes (Ch10 #9, Ch13 #9/#10 unchanged). Matrix last reviewed v1.0.174; no row changes status.
- Evals not run (E01 uses ordinary intakes, not decision intakes). Tests: 178 pass.

## [1.0.173] — 2026-12-29

The wizard records its branch, and the hook asks before answers are discarded (backlog issue 46).

- **`wizard.py`**: `open` writes `Branch:` (the checkout's git branch); every change stamps `Updated:`. `settle`, `submit` and `done` exit 1 on another branch; `discard` always works. `show` adds `branch_matches` and `minutes_since_update`. Files without `Branch:` still work (no branch check).
- **Orchestrator** (EN, VI): on resume, warns first when `branch_matches` is false or the wizard was updated less than 30 minutes ago (another branch or session may own it).
- **`gate_guard.py` `wizard_ask`**: asks before `wizard.py discard` or `wizard.py open --replace` when the open wizard holds answered items; `hooks.wizard_ask` (default on) in the config template.
- **Backlog**: issue 46 (one wizard file per checkout recorded neither branch nor session). Parallel UCs keep one worktree each (v1.0.150).
- Tests: 178 pass (3 new wizard, 1 new hook). Evals not run: the headless eval has no Bash, so it cannot exercise the wizard.

## [1.0.172] — 2026-12-29

Architect and Product Owner can edit files in Code Mode; the wizard settles lists; the one-page check is no longer an M1 blocker (all found in the BS trial, UC-003 M1 re-run).

- **Architect, Product Owner**: `tools:` add `Edit` (EN, VI). A REPL `edit()` failed with "Edit tool is not available in this REPL context", so both agents rewrote whole files with `Write`.
- **`wizard.py settle`** takes `all` and lists such as `1-5,8`, the replies the Orchestrator offers (`all yes`, `yes 1-5,8`). `all` leaves items that still need an answer open; a list with such an item exits 1; `--value` takes a single item. Two tests.
- **Orchestrator** (EN, VI): maps those replies to `settle`, and stops the step when `wizard.py` exits non-zero. In the trial an "all yes" left 15 items unsettled, `submit` exited 1, and the agents were dispatched anyway.
- **Milestone-report template**: the M1 line "No UC exceeds one page when rendered" read as a blocker (B2 on BS-UC-003, measured in characters). It now names `uc_over_one_page` and reads it as a split signal with a recorded reason, as decided in v1.0.148. Theory audit: Ch3 two-paragraph rule (row 10) stays ✅; matrix last reviewed v1.0.172.
- Evals v1.0.171 tree with these changes: E13 pass ($0.77). In the headless run Bash and Write were denied, so the wizard was shown in the answer, not written to `.claude/iconix-wizard.md`.

## [1.0.171] — 2026-12-29

E14 answers the step's questions up front; evals E13 and E14 pass.

- **E14**: the prompt now pre-approves the plan (current branch, BS-REQ-001 unchanged, the search service is external, 2 s timeout). On the first run the Orchestrator routed the change correctly (Analyst rewrite, no change flow, no M1 re-run) and then stopped to ask four questions, as the kit says it should; a headless run cannot answer them, so the case failed on the file checks.
- Evals v1.0.170: E13 pass ($0.74); E14 fail before the prompt fix ($0.63), pass after it ($1.81). In the second E14 run shell was denied for most scripts in the headless session, so `check_puml.py`, `ids.py` and the validator did not run; to address with the eval fixture variant.

## [1.0.170] — 2026-12-29

Backlog adds issue 45 (documentation only).

- **Issue 45**: the architectural escalation from Phase 9 (state-machine edge e34, Escalate → Preliminary Design) meets RBs, SDs and Accepted ADRs that `gate_guard` locks, and the REQ change flow only exits to the Product Owner. Plan: a change flow opened on an SD or ADR whose scoped pipeline starts at the Architect, skips the PO and M1, and re-runs M2 and M3; the state machine routes e34 through it. To do after BS-UC-003.

## [1.0.169] — 2026-12-29

The state machine routes requirement changes found in design and requirements-shaped escalations to REQ Change (the agents already worked this way; the diagram showed shortcuts).

- **New edges**: Preliminary Design → REQ Change (e47) and CDR Phase → REQ Change (e48) when a requirement is missing or wrong and the user decides to change it. Rewriting a UC to match its RB, including a new course on a UC that passed M1 only, stays in Preliminary Design and is reviewed at M2.
- **Escalate → REQ Change** (e35) for a requirements-shaped escalation from Phase 9, instead of straight to the Product Owner: the UC passed M2 and is locked. Orchestrator 9.3 now says so on the escalation line itself (EN, VI); the next line already sent both escalations into the Type 2 flow.
- `iconix-state-machine.puml`, EN/VI page strings (edges, REQ Change note and entries, Preliminary Design exit), the drift-loop scenario now passes through REQ Change, new scenario "Requirement found missing in design".
- **Theory audit**: book Ch6 PDR Q&A, "If the customer does want to add new requirements … Then you're back to step 1 of the process (modifying use cases and the domain model, as needed), at least for the new requirements"; Robustness #8 stays inside Preliminary Design. Matrix last reviewed v1.0.169; no row changes status.
- Open: the architectural escalation (e34, Escalate → Preliminary Design) also meets locked RBs, SDs and ADRs; fixing it needs a change-flow exit that starts at Preliminary Design.

## [1.0.168] — 2026-12-29

A new course on a UC that passed M1 only is an Analyst rewrite reviewed at M2, not a change flow (found in the BS trial: the Orchestrator sent BS-UC-003 text edits to the Product Owner and planned an M1 re-run).

- **Orchestrator** item kinds (EN, VI): `⚠ reopens <UC-ID>, REQ change flow` only for an answer that changes a REQ or a UC that passed M2 (the same line the `gate_guard` hook and the change flow use). A UC that passed M1 only is rewritten during robustness analysis: the Analyst changes its text, records it under `## UC rewrites`, and M2 reviews it with the RB; no M1 re-run. Before, the rule said "passed M1" and contradicted the Analyst's own rule (v1.0.142) and the hook.
- **Eval E14**: a business decision adds a course to a UC that passed M1 only; the UC carries it, `## UC rewrites` is recorded, no change-impact report, no M1 re-run, no approval written for the user.
- **Backlog**: issue 42, a wizard keeps an agent's conclusion, not its grounds.
- **Theory audit**: Robustness Top 10 #8 ("Expect to rewrite the use case while drawing the robustness diagram") stays ✅; book Ch5 pp. 107–108 ("it's important to rewrite the use case in parallel with drawing the robustness diagram") and Ch6 ("During the PDR, you should be equally focused on the use case text as on the robustness diagrams"). Matrix row note and "Last reviewed" updated; no row changes status.
- Evals not run yet for this release (E13 and E14 pending, about $2–6).

## [1.0.167] — 2026-12-29

`data_migrations.dir` takes globs; `.traceignore` and EF Core migration names are respected (found in the BS trial: two module migration folders, no single `dir` fits, and `src/Backend` would have counted every source file as a migration).

- **`trace_refresh.py`**: `data_migrations.dir` is one or more comma-separated folders or globs (`src/Backend/*/Infrastructure/Migrations`). Files listed in `.traceignore` are skipped: tool-generated files (EF Core `*.Designer.cs`, `*ModelSnapshot.cs`) and migrations written before the pack was enabled (no new config key). The UC ID in a migration name may be `UC-003` or `UC_003`: EF Core migration names are C# identifiers and cannot hold a dash.
- **Developer** (EN, VI): the migration goes in the module's folder matching `data_migrations.dir`, named `<timestamp>_<PREFIX>-UC-XXX_<slug>`, or `<PREFIX>_UC_XXX_<Name>` when the tool needs an identifier.
- **`data-migration-reference.md`** §1, §4, §5 and the config template comments: folder per module, EF naming, seed data as files or test-code builders kept with the tests.
- Test for globs, `.traceignore`, EF names and files outside the migration folders. Theory audit skipped on purpose: a kit-extension pack's checker and naming, no ICONIX rule touched. Evals not rerun (one Developer sentence; no case covers data migrations in Phase 9).

## [1.0.166] — 2026-12-29

The gate hook reads only the UCs a report covers; Salt sketches keep their first column (both found in the BS trial, UC-003 robustness step).

- **`gate_guard.py`**: a UC named after "Not in scope" or "Out of scope" on a milestone report's `**Scope:**` line is not treated as approved (same rule as `trace_refresh.py`), and the UC ID must match whole. Before, `M2-2026-12-27-r2.md` listing "Not in scope: BS-UC-002 and BS-UC-003" made the hook block the Analyst's second edit of the new `BS-RB-003`.
- **`templates/ui-sketch-template.puml`**: the table header row no longer starts with `Title`, which PlantUML reads as the page title (the column disappears and "| Author | Price" becomes the title). A comment warns against starting a row with title, header, footer, caption or legend.
- **`check_puml.py`**: fails a Salt row that starts with one of those keywords (`-checkonly` accepts it, the rendering is wrong).
- **Backlog**: issue 41, approved artifacts edited outside Claude (VS Code, terminal) go unnoticed; to do after the UC-003 run.
- Tests for both script changes. Theory audit skipped on purpose: hook, checker and template layout, no ICONIX rule touched. Evals not rerun (no agent or command change).

## [1.0.165] — 2026-12-29

The commit hook checks against the integration branch and the staged files (found in the BS trial: the upgrade commit on `RC/R1` was blocked with `base ref 'origin/main' not found`).

- **`gate_guard.py`**: the base ref comes from `git.integration_branch` (`{release}` filled in from `project.current_release`), else `git.default_branch`, else `main`; `origin/<branch>` when fetched, else the local branch. With no base branch at all the hook runs `--full-scan` instead of blocking. Before, it ran the validator with no base, so it always used `origin/main` and blocked every commit in a repo without that ref.
- **`validate-traceability.sh`**: `ICONIX_INCLUDE_STAGED=1` (set by the hook only) also checks the files staged for the commit. Manual and CI runs are unchanged.
- **Test** with `integration_branch: "RC/{release}"` and a repo without `origin`.
- Theory audit skipped on purpose: hook and validator plumbing, no ICONIX rule touched. Evals not rerun (no agent, command or template change; the fixture projects commit on `main`). Backlog: an eval case for a repo without `origin`.

## [1.0.164] — 2026-12-29

The traceability validator accepts REQ files with a slug and reads only real IDs (found in the BS trial: `/iconix-trace-check --full-scan` reported 11 violations, 7 of them false).

- **`validate-traceability.sh`**: a cited REQ resolves to `requirements/<ID>-<slug>.md` or `requirements/<ID>.md` (before: only the name without a slug, while the PO writes slugged files like every other artifact). IDs need three or more digits and must not run on into a letter or digit, so a placeholder such as `# BS-TC-1xx` in a comment is no longer read as `BS-TC-1`.
- **Test** `scripts/tests/test_validate_traceability.py` runs the script on a scratch repo; it fails on the old script.
- **REQ naming** is `<PREFIX>-REQ-XXX-<slug>.md` everywhere: Product Owner, README, BRD intake template, matrix path, state machine page (`ED.e06`).
- **Developer**: list traceability IDs in full (`TC-116, TC-117`), never as a range (`TC-116..125`): the validator checks each listed ID.
- On BS the full scan now reports only the 4 EF-generated migration files, which belong in the project's `.traceignore`.
- Theory audit skipped on purpose: a validator and a file-name convention, no ICONIX rule touched. Evals not rerun (one path and one sentence in two agents).

## [1.0.163] — 2026-12-28

The Reviewer always writes its review to `reviews/`; the installers create that folder.

- **Full eval run on v1.0.162:** 12/13 passed, $6.78. E08 failed: the Reviewer found no `reviews/` folder and, reasoning that no path was configured, wrote `docs/reviews/BS-UC-001-code-review.md`. The review itself was right (12 `[DRIFT]` findings, BLOCK MERGE), but the Orchestrator, `/iconix-bug` and the Phase 9 loop read reviews only from `reviews/`. The run before had written to the right place, so the outcome was unstable.
- **Reviewer** gate `review-path`: every review goes to `reviews/REVIEW-<date>-<scope>.md` at the project root (bug verification: `reviews/REVIEW-<date>-bug-<slug>-verify.md`); create `reviews/` when missing; never another folder or file name.
- **Installers** (`iconix-init`, `iconix-init.ps1`) create `reviews/`; both smoke tests assert it; README project layout marks `reviews/` as `[install]`.
- **Evals v1.0.163:** E08 3/3 passed, $1.85; with v1.0.162 the suite stands at 13/13 (baseline for the next release).
- Theory audit skipped on purpose: an output path and a seeded folder, no ICONIX rule touched.

## [1.0.162] — 2026-12-28

Seven more evals, and two kit fixes they found.

- **Evals E07–E13**: Tester TC count per course and per rule (issue 34), Reviewer drift between code and design, M2 gate on a boundary→entity link, M3 gate on an alternate course without a TC, `/iconix-impact`, Architect ADR `## Data evolution` for a 2-billion-row table (pack 6c), `/iconix-next` keeps the gates and never approves for the user.
- **Fixture layers** `bookstore-m2` (RB, container mapping, NFR, approved M2), `bookstore-sd` (SD, class model), `bookstore-m3` (TCs, approved M3, `src/Backend` with unit tests). A case lists its layers and may `remove` files; `glob_count` takes a `pattern` to count matching files; `--check-only` compares with the fixture commit.
- **`/iconix-impact` saves its report** to `change-impact/CI-<date>.md` (template `change-impact-template.md`). Found by E11: "Do not modify any artifacts — analysis only" made the agent write no report, so the change flow left no record. The report is the change flow's record, not an ICONIX artifact.
- **Tester**: the accepted and the rejected inputs of one rule are variants too — one data-driven TC per test level. Found by E07 (two unit TCs, "accepts" and "rejects", for BR-001).
- `evals/README.md`: file checks decide a case; answer checks check the meaning, never a spelling.
- Fixture fixes the agents pointed out: registry dates, UC-001 alt-B matches BR-001, BS-REQ-001 links BS-NFR-001.
- **Evals v1.0.162:** E08, E09, E10, E12, E13 passed ($3.35 with E07, E11); E07 and E11 passed after the fixes (one run each, $1.53).
- Theory audit: "One TC per rule" is a kit extension under `# Test types (V-model)`, made clearer; `/iconix-impact` now matches `iconix-traceability.md`. No matrix row changes status.

## [1.0.161] — 2026-12-28

E04 checks what the PO does, not how it words it.

- Two full runs of the suite on v1.0.160: 6/6 ($2.66), then 5/6 ($2.44). E04 failed the second time although the PO behaved correctly (no REQ or UC drafted, intake log unchanged, asked for confirmation): the answer said "new" in lower case, and the check wanted a capital `NEW` near "wishlist".
- E04 now checks that the answer asks the user to confirm (`confirm`, `go ahead`, `proceed`, `xác nhận`) and calls the intake new near `triage`, `classif`, `intake` or `log` (any case). The three file checks are unchanged and carry the case.
- **Evals v1.0.161:** E04 3/3 passed, $1.14; with the v1.0.160 runs the full suite stands at 6/6.

## [1.0.160] — 2026-12-28

Eval runner fixes from the first full run of E01, E03, E05 and E06 (all four failed at first because of the runner, not the kit).

- The work directory uses its real path: on Windows the temp directory can come as an 8.3 short name (`THUAN~1.QUA`), which Claude Code treated as outside the project and denied every write.
- The allow-list adds read-only or harmless shell commands agents use to look around (`ls`, `cat`, `head`, `tail`, `grep`, `find`, `wc`, `sort`, `diff`, `test`, `echo`, `mkdir`, `cd`, `pwd`, `date`); the work directory is a temporary copy.
- Results keep Claude's final answer and the permission denials of each case, so a failure shows its cause.
- Seen: compound commands (`cd <dir> && cat …`) are still denied by prefix rules; agents fell back to Read/Glob.
- **Evals v1.0.160:** E01, E03, E05, E06 — 4/4 passed, $1.92 (with E02, E04 from v1.0.159: 6/6).

## [1.0.159] — 2026-12-28

Stricter eval checks after the first real run of E02 and E04 (v1.0.158: both passed, $0.68, but two checks were loose).

- `tools/run_evals.py`: pattern checks take an optional `"case_sensitive": true` (default stays case-insensitive).
- E02 now requires the answer to name `/iconix-impact` (before: any "approved"); E04 requires the wishlist intake to be classified `NEW` in capitals near "wishlist" (before: any "new").
- Runner test for the new option; `evals/README.md` notes it.
- **Evals v1.0.159:** E02, E04 — 2/2 passed, $0.67 (E01, E03, E05, E06 not run yet).

## [1.0.158] — 2026-12-28

Backlog F3 at level A: evals for the kit itself, run by hand before a release (user decision: on the user's own Claude plan, no API key in CI).

- **`tools/run_evals.py`**: for each case, a temporary project with `iconix-init` from this checkout, a fixture and the case's files, a git commit, then one headless `claude -p` run (`--permission-mode dontAsk` with an allow-list, `--max-budget-usd`, `--no-session-persistence`; the kit's `gate_guard` hook active) and automatic checks on files and the answer: `file_exists`, `file_absent`, `file_contains`, `file_not_contains`, `file_unchanged`, `glob_count`, `trace_refresh`, `puml_ok`, `rb_rules` (no noun–noun links), `output_contains`, `output_not_contains`. Results in `evals/results/` (git-ignored) with cost per case and regressions against the previous run. `--code-mode` runs the same cases with Code Mode on (the A/B of backlog item 3e); `--check-only` re-runs the checks on a kept work directory.
- **Fixture `evals/fixtures/bookstore/`**: a project after M1 of BS-UC-001 (two REQs, two UCs, domain model, business rule, intake log, approved M1 report).
- **Six cases** (`evals/cases/E01–E06`): M1 NOT READY for a UC without an alternate course; an approved UC blocked by `gate_guard`; Analyst RB with a registered ID and the connection rules; PO intake triage stops for the user; PO sets the risk tier and never invents a tracker ID; Developer names spans on the SD.
- `evals/README.md` (how to run and add cases), CLAUDE.md `## Kit evals (F3, level A)` (offer the run before a release that changes agents, commands, templates or scripts; summary line into the CHANGELOG).
- Tests: `tools/tests/test_run_evals.py` (config edits, checks, a full run with a fake `claude`, case validity). CI never calls a model.
- Not run yet: the first real eval run is left for the user to start (it spends their plan).

## [1.0.157] — 2026-12-28

Backlog wave 4: UX pack (6b), risk tiers (F5), review policy (F7), tracker linkage (F8). Plans in `BACKLOG.md`.

- **6b — UX pack** (`ux`, off by default). New `docs/iconix/templates/ux-reference.md` and `templates/ui-sketch-template.puml` (PlantUML Salt). The PO draws one low-fidelity sketch per screen a UC names in `ui-sketches/` at M1 and shows it in the business review; at M2 every screen boundary on the RB needs a sketch (`boundary_without_sketch` blocks M2; `<<api>>`, `<<external>>`, `<<system>>` and `<<from_…>>` boundaries are exempt) and the Analyst drafts a missing one; `sketch_without_uc` is a PO finding. With `ux.accessibility: wcag-2.2-aa` the Tester adds automated accessibility scans (e.g. axe-core) to the e2e run. Reviewer check 12 flags a screen that departs from its sketch as `[DRIFT]`. Visual design stays with the designer (`ux.design_link`).
  - `check_puml.py` and the CI content check accept Salt diagrams (`salt` line); `check_puml.py` scans `ui-sketches/` by default.
  - Process reference (user decision): Ch3 #6 "Use UI storyboards and attach them to use cases" and Ch4 #3 "UCs supplemented with storyboard / screen mock-up / GUI prototype" move from 🚫 to ⚠️ (supported when enabled). Ch3 coverage 100% → 95%, Ch4 94% → 89%, because the two rows now count; README's "does not cover" row now points to the pack.
- **F5 — risk tiers** (`risk`, off by default). `**Risk:** routine | standard | critical` in the UC Metadata, set by the PO at M1 (`uc_without_risk` blocks M1). Routine UCs may answer all `[Confirmation]` items with one reply; critical UCs (money, regulation, security, personal data, irreversible data changes) are never batched and need the `risk.critical_approver` role in `## Dispositions` on every gate. Tiers never remove artifacts or gates: the Lightweight mode proposal stays separate.
- **F8 — tracker linkage** (`tracker`, `kind: none` by default). REQs carry `**Tracker:**` (`req_without_tracker` blocks M1); `source_of_truth.requirements: tracker` (e.g. Azure DevOps) makes the work item the record and tracker changes arrive as CHANGE intakes; `write_back: true` lets the Git agent offer, after a gate approval, to post the commit SHA and artifact paths to each work item. Nothing is posted, created or closed without the user's yes.
- **F7 — review policy.** The Reviewer follows an optional `REVIEW.md` (`review.policy_file`, template `review-policy-template.md`): passes, Important vs Nit, nit cap (`review.nit_cap`), skipped paths. A finding seen in an earlier review adds `Proposed CLAUDE.md line:` for the user; the Reviewer never edits CLAUDE.md and never reviews a change it wrote.
- New `docs/iconix/templates/governance-reference.md` for F5, F7 and F8.
- **Fix (v1.0.156):** `container_without_runbook` counted as a finding at every gate although it should only block the release merge; it is now advice in `trace_refresh.py`.
- Tests: `test_pack_checks`, `test_runbook_check_is_advice`; smoke tests assert the new references, templates and config sections.
- Docs: README (config, layout, "does not cover" table), CLAUDE.md (reference list, token table), state machine page (sketch and review-policy templates; config, REQ and UC strings, EN and VI), Vietnamese copies of seven agents, process reference rows and summary.

## [1.0.156] — 2026-12-28

Backlog wave 3: operations pack (6d) with an OpenTelemetry baseline, delivery-flow metrics (F4), and the Maintain loop into `intake/` (F6). Plans and the OpenTelemetry decision in `BACKLOG.md`.

- **6d — operations pack** (`operations`, off by default). New `docs/iconix/templates/operations-reference.md`: OpenTelemetry baseline (OTLP to a collector, backend chosen in an ADR, golden signals, semantic-convention names, a span per controller, W3C trace context across every process boundary, structured logs with `trace_id`, no personal data in telemetry, health endpoints), signals per NFR, instrumentation, observability TCs, release records, Maintain loop. New templates `runbook-template.md` and `deploy-checklist-template.md`; NFR annotations gain `## Operational signals`; TC types gain `observability`.
  - Architect: telemetry ADR, health endpoints and trace context in the container mapping, a signal row per applied NFR. Developer: instrument with OTel, never put personal data in telemetry. Tester: `observability` TCs against an OTel Collector in containers. Reviewer check 11. Docs: a runbook per container and a deploy checklist per release. Orchestrator: both before the release merge; handover recorded by the wizard when `operations.handover_role` is set.
  - `trace_refresh.py`: `nfr_without_signal` (blocks M2), `uc_without_observability_tc` (a UC with test cases but no `observability` TC; blocks M3) and `container_without_runbook` (blocks the release merge only).
  - Spans on the SD: with the pack on, the Developer marks each controller's span on the sequence diagram (`note right of <Ctrl> : span <name>`) and each message that crosses a container with `[traceparent]`; the code and the Reviewer use those names (sequence template comment, reference §3, Reviewer check 11).
- **F6 — Maintain loop.** New `scripts/maintain_detect.py`: signal samples (exported from the backend; the script never calls it) and bands in `operations/bands.json` (JSON rather than the backlog's YAML: stdlib only) → findings by rolling baseline and Western Electric rules 1–4 plus hard limits; `--write-intake` writes `intake/<date>-signal-<signal>.md`. The PO triages signal intakes: fix now (`/iconix-bug`), schedule, or dismiss (tune the band).
  - Not done: a scheduled run of `maintain_detect.py`; recorded in the backlog as F6b (options and open points).
- **F4 — delivery-flow metrics.** Metrics Step 3c: intake survival, rework after build start, first-pass rates (gates, Phase 9, CI), defects before merge vs escaped, days from bug to regression TC, cost per UC when `metrics/cost-*.json` exists; small samples flagged. `metrics-schema.json` gains an optional `flow` object.
- Tests: `test_maintain_detect.py` (rules, limits, intake file), `test_operations_checks`; smoke tests assert the new reference, templates, script and `operations:` section.
- Docs: README (config, layout), CLAUDE.md (reference list, scripts venue, token table), state machine page (runbook and deploy checklist templates under Implementation; NFR annotation and config strings, EN and VI), Vietnamese copies of nine agents, process-reference "Last reviewed" (no row changes status).

## [1.0.155] — 2026-12-28

Fix for v1.0.154 (CI failed on Windows).

- `gate_guard.py` runs `validate-traceability.sh` with Git for Windows' bash (found next to `git`), not whatever `bash` is first on PATH. On Windows that can be `System32\bash.exe`, the WSL launcher: without a Linux distribution it fails, so the hook blocked every commit with an unreadable reason. When no usable bash is found, the commit check is skipped instead of blocking.

## [1.0.154] — 2026-12-28

Backlog wave 2: hooks behind the gates (F1) and the data migrations pack (6c). Plans and decisions in `BACKLOG.md` (package F F1, package D 6c).

- **F1 — `gate_guard.py` PreToolUse hook**, registered in `.claude/settings.json` by `settings_merge.py` (both installers), blocking by default; every deny or ask names the reason and the route to approval. Config `hooks:` (`enabled`, `approved_artifacts`, `tester_tests`, `commit_validation`, `merge_ask`, `deploy_commands`); `hooks.enabled: false` turns it off and stops the installer adding it.
  - Approved artifacts: `use-cases/` and `robustness/` after the user approved M2, `sequence/` after M3 (open again while the UC's Phase 9 cycle has no merge commit), `adrs/` with Status Accepted (supersede instead). Editable while a change-impact report citing the UC or ADR has `**Status:** open` (new field in the change-impact template; the Orchestrator closes it after the re-run gates are approved), or while the UC's next gate run is NOT READY.
  - Tester-owned tests: a sub-agent whose hook input carries `agent_type: iconix-developer` cannot edit a test file the test matrix gives to a non-unit TC. Best effort: skipped when Claude Code does not send `agent_type`.
  - `git commit` is denied while `.ci/validate-traceability.sh` fails (last lines of its output in the reason); `git merge` on `git.default_branch`, `gh pr merge`, `az repos pr update … --status completed` and each `hooks.deploy_commands` entry ask a person first.
  - The hook command finds python3, python or py and runs under Git Bash on Windows; without Python it does nothing. Not verified yet: whether Claude Code runs PreToolUse hooks for commands issued inside the REPL (Code Mode).
  - Left out: the design–code sync warning at commit (Phase 9 commits change `src/` alone by design; the Reviewer's drift checks cover it).
- **6c — data migrations pack** (`data_migrations`, off by default; "data migration" is database schema and data, not the `iconix-migration*` agents). New `docs/iconix/templates/data-migration-reference.md` (roles, expand → backfill → switch → contract, forward-fix or down, large tables: metadata-only defaults, computed columns, online DDL, resumable batched backfill as a separate job, shadow tables, verification; migration and rehearsal TCs) and `templates/data-evolution-template.md` (`data-evolution/<release>.md`, run order handed to the person who runs production). ADR template gains `## Data evolution` with a Volume block; TC types gain `migration` and `rehearsal`.
  - Architect fills Data evolution and keeps the release plan; Developer writes one migration per change named with the UC ID, never drops the database or edits a released migration, backfills as separate jobs; Tester writes migration and rehearsal TCs on a container database; Reviewer check 10 flags an entity change without a migration or an edited released migration as `[DRIFT]`.
  - `trace_refresh.py` checks `migration_without_uc`, `migration_without_tc`, `migration_without_adr`; Traceability makes them block M3 and the 9.4 merge.
- Fix: `trace_refresh.py` and `gate_guard.py` run git and bash with `stdin=DEVNULL` (on Windows an inherited invalid stdin handle made them fail now and then).
- Tests: `test_gate_guard.py` (7 tests), hook merge in `test_settings_merge.py`, `test_data_migration_checks`; installer smoke tests assert the hook in `settings.json`, the new reference and template, the `hooks:` and `data_migrations:` sections, and (bash) that the hook asks before `gh pr merge`.
- Docs: README (config notes, layout), CLAUDE.md (reference list, scripts venue, token table), state machine page (new template `data-evolution-template.md` in the catalogue under Preliminary design and Architect; config and ADR strings, EN and VI), Vietnamese copies of Architect, Developer, Tester, Reviewer, Traceability and Orchestrator, process-reference "Last reviewed" (no row changes status).

## [1.0.153] — 2026-12-28

Backlog wave 1 (package F foundation): organization policies as inputs at design time (F10), an approval trail with versions in each gate report (F9), and recommended permissions installed by `iconix-init` (F2). Plans and decisions in `BACKLOG.md` (package F, package D "Shared policy mechanism").

- **F10 — shared `policies.sources`.** New top-level config section (`kind` file/url/mcp, `refs`, `owner`, `use_for`: requirements, design, security, data, operations, ux, testing, review, release). It replaces `security.policy_sources` (v1.0.151), which is removed: there is one place for policy sources. A project that filled `security.policy_sources` moves its entries by hand to `policies.sources` with `use_for: [security]` (`/iconix-upgrade` only adds missing sections, it does not move keys). New `docs/iconix/templates/policy-reference.md` holds the shared rules: who reads which `use_for` and when, read-only consulting, citation format, stricter rule wins, conflicts never resolved by an agent. `security-reference.md` §1–2 now point to it.
- **Product Owner** consults `use_for: requirements` sources while writing REQs; REQs cite them on a new `Policies:` line (REQ template). **Architect** consults `use_for: design` sources for ADRs and container mappings; ADRs get a `Policies:` line (ADR template). A contradiction is written as a `Policy conflict:` line in the artifact; an open one blocks M2 and every later gate until a `## Dispositions` row records the owner's answer or the user's decision (at M1 it is a note). Reviewer cites `use_for: review` or `security` sources.
- **F9 — provenance.** `trace_refresh.py` now emits `provenance` (kit version, config commit and uncommitted flag, branch, HEAD, installed agents count and fingerprint, number of policy sources) and `policy` (citations from `Policies:` / `Policies consulted:` lines in REQs, ADRs, threat models, container mappings and UCs, and every `Policy conflict:` line). Neither counts as a finding. The milestone report template gains `## Provenance`, `## Policies consulted` and `## Policy conflicts`; Traceability fills them from the JSON. The Git agent adds an `Iconix-Kit: <kit_version>` trailer to every commit it makes, so kit-made commits can be told from hand-made ones.
- **F2 — recommended permissions.** New `scripts/settings_merge.py` adds the kit's allow rules (the `.claude/scripts` helpers, `validate-traceability.sh`, read-only git, `plantuml -checkonly`, the build and test commands of `stack.language`) and deny rules (`.env`, `.env.*`, `*.pem`, `*.key`, `*.pfx`) to `.claude/settings.json`. Additive and idempotent: existing rules and keys are kept; invalid JSON is left untouched with an error. Both installers run it at project scope; without Python they print the command to run later.
- Tests: `test_settings_merge.py` (4 tests) and `test_provenance_and_policy`; both installer smoke tests assert `policy-reference.md`, `.claude/settings.json` with the scripts, test and `.env` rules, and the `policies:` section.
- Docs: README (config notes, permissions paragraph, layout), CLAUDE.md (reference list, scripts venue, token table), state machine page strings for the config, REQ, ADR and milestone report templates (EN and VI), Vietnamese copies of PO, Architect, Traceability, Git and Reviewer, process-reference "Last reviewed" (no row changes status).

## [1.0.152] — 2026-12-28

Backlog only (documentation): detailed plans and user decisions for packs 6b–6d and package F, and the agreed order of work.

- **Package D:** 6b UX (sketches, WCAG; matrix Ch3 #6 and Ch4 #3 move to ⚠️ when it ships), 6c data migrations (Architect decides the strategy in an ADR with a Volume block, Developer writes migration and a separate resumable backfill job, Tester rehearses; a constant default needs no backfill, a computed column may avoid it; production runs belong to the release manager), 6d operations (golden signals, NFR → signal, runbook, deploy checklist, handover). Shared `policies.sources` (F10) for all packs.
- **Package F decisions (2026-12-28):** F1 hooks block by default and are installed by the installer; F3 at level A (run by hand before each release, no API key in CI); F8 Azure DevOps as the requirements source of truth.
- **Order agreed:** evaluate the kit on one BS UC; then F10, F9, F2; F1, 6c; 6d, F4, F6; 6b, F7, F5, F8; F3.

## [1.0.151] — 2026-12-28

Package D, pack 6a: an opt-in security pack. The kit ships a baseline built on public standards; an organization's own policy is consulted from sources configured per project, never written into the kit. Plan and user decisions in `BACKLOG.md` (6a).

- **Config `security`** (off by default): `baseline: owasp-asvs`, `asvs_level: 1`, `extra_standards` (e.g. pci-dss, gdpr), `relevance_rule`, `signoff_role`, `privacy_role`, `policy_sources` (file, url or mcp connector, with `refs` and `use_for`), `tools` (sast, secrets_scan, dependency_scan, dast), `on_fail`.
- **New `docs/iconix/templates/security-reference.md`** (loaded only when on): precedence (stricter of baseline and policy wins; conflicts go to the policy owner, sources are read-only), how to consult and cite policy sources, the default relevance rule (adds or changes a security control or the access model; personal data alone brings in the privacy role), six security requirement groups and the ASVS level-1 chapters, STRIDE threat-model method, security TCs, review check and tool evidence.
- **New `templates/threat-model-template.md`**: assets, trust boundaries, threats (STRIDE → control or accepted risk), controls with the TC that verifies each, sign-off line (the kit records a sign-off, never signs).
- **Agents.** PO (M1): every current-release UC states `Security relevant: yes|no — reason`; relevant UCs get security REQs. Architect (M2): threat model per relevant UC, ADR for a new security pattern. Tester: TC type `security`, one per control, synthetic test data, scans recorded in the cycle log `## Security evidence`, DAST before the release merge. Reviewer: check 9 Security and the `[SECURITY]` tag. Traceability: blockers per gate, `## Policies consulted` and `## Policy conflicts` in the report. Orchestrator: security evidence at 9.4, threat-model and release sign-off asked in the wizard.
- **`trace_refresh.py`**: `uc_security_unclassified` (M1), `threat_model_missing`, `threat_without_control`, `security_signoff_missing` (M2), `security_tc_missing` (M3); advice only with `security.on_fail: warn`; empty when the pack is off.
- Templates: UC Metadata `Security relevant`, TC type `security` and `Security controls`, cycle log `## Security evidence`.
- Theory audit: Ch7 #7 "Not considering security" stays ✅, extended by an opt-in kit pack; no row changes status ("Last reviewed" v1.0.151).
- Sync: both installers copy the two new files and both CI smoke tests assert them; README (layout, config); CLAUDE.md (reference list, token table); state machine page (TC, cycle log, M1 checklist, new threat-model template; header v1.0.151); Vietnamese copies of six agents. Tests: `test_security_checks` (144 pass).

## [1.0.150] — 2026-12-28

Package D, issues 27 and 33 from the BS trial. The extension packs 6a–6d stay in the backlog.

- **Parallel sessions (issue 27).** `ids.py next` reads `ids.registry.md` on every local and remote-tracking branch and in every worktree and allocates above the highest ID it finds, so two sessions on two branches never issue the same ID (`--this-branch-only` turns this off, `--sources` lists what was read). The Git agent's new `## 8. Parallel sessions (worktrees)` sets up one worktree per UC session, keeps the wizard file per worktree, resolves registry merge conflicts by keeping both sides' rows and lists worktree branches as in-flight for concurrent-touch detection. The Orchestrator says one session per worktree, never two in one checkout. On the BS repository `ids.py` read five branches.
- **Style inside one container (issue 33).** Architect rule 9: a style used inside one container (e.g. Microkernel/plug-in in a modular monolith) gets its own ADR, cited in `## 0. Architecture style`; in-repo plug-ins need an ADR for discovery and loading even when `dependency_sources:` does not list them. The M2 checklist checks both.
- `ids.py` and its test run git with `stdin` closed (a Windows invalid-handle error under pytest).
- Theory audit: kit process only, no matrix row changes status ("Last reviewed" v1.0.150).
- Sync: README (parallel sessions), CLAUDE.md token table, Vietnamese copies of three agents, state machine page header v1.0.150. Tests: `test_next_reads_other_branches_and_worktrees` (143 pass).

## [1.0.149] — 2026-12-27

Package C from the BS trial: business correctness and end to end. The trial showed that the kit checks consistency (REQ → UC → RB → SD → TC) but not whether the business behaviour is right, and that no test ran the application end to end.

- **Business rule examples (1a–1c, Ch13 #2).** Every rule in `docs/business-rules.md` carries at least two concrete examples `BR-NNN.N | input → expected`, one marked `(edge)`, each confirmed by the user in the M1 wizard (`| confirmed <date>`). The Tester turns each into an acceptance TC that cites it (`Business rule examples:` in the TC template). `trace_refresh.py` reports `br_without_examples`, `example_unconfirmed` (M1 blockers) and `example_without_tc` (M3 blocker) when the new config `requirements.rule_examples` is `required` (default); `optional` turns them into notes. On the BS data all 18 rules have no examples yet.
- **Business review per UC (1e).** New `templates/business-review-template.md`: one page per current-release UC at M1, plain business language, for the stakeholder who approves it (`business-reviews/`).
- **E2E runs (2a–2c, 2e).** New config `testing.e2e` (off by default): runner, base URL, `environment: container` (default), `container_engine: auto` (podman if present, else docker), compose file, `on_fail`. The Tester runs system and acceptance TCs against the release build and records the run in the cycle log `## E2E evidence`; 9.4 needs a passing run on the merge commit; before the release merge the whole suite runs once on the integration branch (release smoke, `release-reports/`).
- **Performance tests (2f, issue 38).** New config `testing.performance` (off by default): tool, environment (container by default), `when`, `on_fail`, `reports_dir`. New TC type `performance` for an NFR whose fitness function is a load or latency test; the load client runs in its own container with recorded CPU and memory limits; results go to `perf-reports/`; with no tool set the Tester asks in the wizard. The release merge needs a passing performance result for every such NFR. Details in the new `docs/iconix/templates/e2e-performance-reference.md`.
- **Boundary wiring (2d).** Reviewer check 8: a boundary reached only from tests is `[DRIFT]`, or `[INFO]` when a named later UC will wire it (BS HomePage).
- **Self-check before handoff (4b).** Developer and Tester run their M3 checks and `trace_refresh.py --uc` themselves and report what they fixed.
- **Spike limits (4d).** The ADR template gains a `### Spike` block (question, time box, cost cap, result); the Architect fills it before a spike runs. The BS search spike cost USD 9.3 with no stated limit.
- Theory audit: Ch13 #2 and Ch12 #4 stay ✅ with the extensions noted in the matrix; the rest is kit extension beyond the book.
- Backlog: issue 40 recorded (the installed CI templates run only the traceability validator; job templates for build, tests, e2e and performance), deferred long term.
- Sync: both installers copy the two new files and both CI smoke tests assert them; README (layout, config keys); state machine page (business rules, TC, cycle log, ADR templates, M1 checklist, new business review template; header v1.0.149); Vietnamese copies of seven agents. Tests: `test_rule_examples` (142 pass).

## [1.0.148] — 2026-12-27

The measured one-page check is a split signal, not an M1 blocker.

- v1.0.147 made `uc_over_one_page` (more than `use_cases.max_course_words`, default 600 words) an M1 blocker, while the Product Owner's `# When to split a use case` treats every sign (rows, alternates, a second goal, "and" in the title, one page, a crowded RB) as a signal to weigh. The word count only measures the "one page" signal; it now ranks with the others.
- Traceability lists `uc_over_one_page` and `uc_split_signal` in the M1 report as notes; a UC with a signal needs a split or a one-line reason from the Product Owner in `## Dispositions` before the user approves. `trace_refresh.py --strict` ignores both signals.
- Product Owner M1 checklist, config comments, README, matrix Ch3 row 10 note, Vietnamese copies of two agents, state machine page (M1 checklist, UC template; header v1.0.148).

## [1.0.147] — 2026-12-27

Package B from the BS trial: fewer and clearer wizard questions, a measurable anti-paralysis cap, a measured one-page check, data-driven TCs, a branch for reopening a merged UC, and an installer target directory.

- **Wizard item kinds (5a–5d, 1d).** Each Orchestrator wizard item is `[Decision]` (business behaviour, scope, REQ, UC course, ADR, or costly to undo) or `[Confirmation]`, labelled `[business]` or `[technical]`. Each Decision says what happens if the user chooses otherwise; an item that would reopen a REQ or UC past M1 is marked `⚠ reopens <UC-ID>` and offers the option that does not. New config `wizard.auto_confirm: none | low` (default `none`): with `low`, Confirmations open already settled (`wizard.py open --settled-item`) and show "✓ applied, edit N to change"; Decisions always wait. Aim: at most 3 Decisions per step.
- **Anti-paralysis cap made measurable (issue 35).** Traceability writes `Run kind:` (first, fix, improvement, user-change) and `Run: N of <max>` per UC in every gate report (new `<gate id="run-count">`, new template lines), counted from `trace_refresh.py` `gate_runs`. The Orchestrator stops the fix loop when a UC is NOT READY at the cap and asks: split, approve with conditions, narrow or defer, or one more run with a recorded reason; an improvement round after READY needs the user's yes from the second round. In the trial BS-UC-004 went through 14 gate runs with no warning.
- **Measured one-page check (issue 29).** `trace_refresh.py` counts words, basic steps and alternate courses of each UC: `uc_over_one_page` (> `use_cases.max_course_words`, default 600) is an M1 blocker for the PO; `uc_split_signal` (> 6 steps or > 4 alternates) is a note. New config section `use_cases`.
- **TC growth visible (issue 34).** `trace_refresh.py` reports TCs per course (`tc_courses`) and the matrix block shows them; the Tester merges variants of one rule into one data-driven TC, and more than 10 TCs on one course step is an M3 finding. On the BS data: BS-UC-001 has 95 TCs on the basic course.
- **Reopening a merged UC (issue 26).** Git agent and branch conventions: `change/UC-<id>-<slug>` from the base branch, `-2`, `-3` for further reopens; the merged `feature/` branch is never reused. A Type 2 bug keeps `bugfix/T2-…`.
- **Installer target directory (issue 39).** `iconix-init --target DIR` or a bare `DIR`; `iconix-init.ps1 -Target DIR`. The directory is created if missing; a relative `--source` is resolved first. The CLAUDE.md smoke-test command, which stopped with "Unknown flag", now works.
- Theory audit: Ch3 two-paragraph rule (matrix row 10) stays ✅, now measured; the book's two-paragraph bound is tighter than the default 600 words, noted in the matrix. Other changes are kit process; no row changes status.
- Sync: README (config keys, install option D), CLAUDE.md token table, milestone report template, Vietnamese copies of five agents, state machine page (Idle, M1 checklist, branch conventions, UC template; header v1.0.147). Tests: 141 pass (course parsing, UC size, gate runs, settled wizard items).

## [1.0.146] — 2026-12-27

Package A from the BS trial: stability and cost. Scripts take over the bookkeeping the trial showed agents doing badly by hand.

- **`scripts/trace_refresh.py` (new, issues 25 and 37).** Rebuilds the mechanical part of the traceability matrix and orphan report from the registry and the artifacts: the UC chain table (REQ, RB, SD, TC count by type, ADR, NFR per UC) and the checks for missing links, registry rows without files, files without registry rows, duplicate IDs, and TC status against test code (`tc_status_stale`, `tc_claimed_no_code`, `tc_missing_test_file`). With `--write` it rewrites only its generated block in `traceability-matrix.md` and `orphan-report.md`. Traceability runs it first at every gate and step check (new `<gate id="trace-refresh">`); the Tester uses it to confirm unit TC status before 9.2.
- **`scripts/wizard.py` (new, issue 28).** `open`, `settle`, `submit`, `done`, `discard`, `show` keep `.claude/iconix-wizard.md` in step; the Orchestrator no longer edits the file by hand. The trial left the file at "waiting for submit" after the submit had run.
- **PlantUML jar lookup (issue 31).** `_common.find_plantuml_jar`: `--jar`, config `diagrams.plantuml_jar` (new key, empty by default), `PLANTUML_JAR`, `tools/plantuml.jar`, `plantuml.jar`, `~/.claude/tools/plantuml.jar`, the newest VS Code PlantUML extension jar; then `plantuml` on PATH. `check_puml.py` uses it, so it finds the same jar Traceability found by hand in the trial.
- **`_common.emit` on Windows.** A console in a legacy code page (cp1252) crashed any script that printed a non-ASCII character such as "→"; it now falls back to `\u` escapes.
- **Gate conditions carried into Phase 9 (issue 36).** At 9.1 the Orchestrator copies every M2 / M3 condition that `## Dispositions` does not close into the cycle log (`## Gate conditions`, new section in `phase9-cycle-template.md`) and names each in the Developer and Tester dispatches; 9.2 waits until each owner reports it done or handed back; the Reviewer flags an unreported one. In the trial, M3 condition C2 for BS-UC-001 reached the Reviewer unhandled.
- **Unit TC status (issue 37).** The Developer updates a unit TC's `test-matrix.md` row in the same change as its test body. In the trial, 93 unit rows still said pending after the code existed.
- **Read-once gate (issue 30).** Developer, Tester and Architect read each file at most once per task, batched in one REPL script; the trial's Tester made 112 reads of 49 files for one UC.
- **Gate re-run as a recheck (4c).** A `-rN` run after NOT READY checks the previous blockers and the files changed since that report, and takes the rest from `trace_refresh.py`; the full check set runs when the scope or a UC's courses changed.
- **Developer rule 8 (issue 32).** Its text had slipped to the end of rule 9; rule 8 now holds it and adds the bound: a pattern or abstraction only for a concrete SD problem (ADR, real variants, legacy), reason on the class model, never on the domain model.
- Theory audit: Ch9 #6 stays ✅ and its note records the bound (book Ch2 Exercise 2-4 "Premature Patternization", Ch8 "a tendency to overapply design patterns"); the other changes are execution venue or bookkeeping, no other row changes. Matrix "Last reviewed" bumped.
- Sync: README (script list, Python note), CLAUDE.md (deterministic-logic list, token table), CI installer smoke tests (both now assert `trace_refresh.py` and `wizard.py`), `traceability-matrix-template.md` header, Vietnamese copies of the six changed agents, state machine page (Idle, 9.1, traceability matrix and cycle log templates; header v1.0.146).
- Backlog: issues 36, 37 (package A, done here) and 38 (package C item 2f: performance tests with `testing.performance`, Type `performance`, containers via podman or docker as the default environment) recorded.
- Tests: `test_trace_refresh.py`, `test_wizard.py`, `test_common_jar.py` (137 tests pass).

## [1.0.145] — 2026-12-27

Backlog adds BS trial issues 34 and 35 and a Code Mode A/B eval (documentation only).

- **Issue 34 (package B):** the Tester wrote 148 TCs for BS-UC-001 ($15.3 for that step); merge variants of one rule into one data-driven TC and show TCs per UC step and alternate course in the M3 report.
- **Issue 35 (package B):** the anti-paralysis cap is not measurable; gate reports get `Run: N of <max>` per UC and kind (blocker fix, improvement, user-requested change), counted by a script; at the 3rd NOT READY for one UC the Orchestrator asks the user to split, approve with conditions, narrow or defer, or run once more with a reason. BS evidence: M2 for BS-UC-004 ran 4 times on 2026-12-25 without a warning.
- **Package E 3e:** Code Mode on/off A/B on the same fixture to see whether partial script outputs make agents miss updates of dependent artifacts.
- **docs/iconix-state-machine.html** header set to v1.0.145 (page content unchanged).

## [1.0.144] — 2026-12-27

Backlog package F rewritten after reading Anthropic's AI-Native SDLC Playbook PDF in full (documentation only).

- **BACKLOG.md package F** now F1–F10 with PDF page references: hooks behind the gates (approved-artifact guard, test-file guard during fixes, design–code sync warning, merge and deploy approval), recommended permissions, continuous evals for the kit's own configuration, per-play git metrics, risk tiers and autonomy, Maintain loop into `intake/`, an optional `REVIEW.md` policy for the Reviewer, Azure DevOps tracker linkage, approval trail with kit and config versions, and organization policies as design-time inputs.
- **Correction:** the crawl/walk/run and exploration/routine/critical wording is from the companion article, not the PDF; F5 now quotes what the PDF says (higher-risk work to a tech lead or architect, auto mode for routine work, deploy autonomy per environment).
- **docs/iconix-state-machine.html** header set to v1.0.144 (page content unchanged).

## [1.0.143] — 2026-12-27

Backlog records the improvement plan from the BS trial (documentation only, no agent, command, template or installer change).

- **BACKLOG.md** new section "BS trial improvement plan (packages A–F)": baseline measured from the BS trial (first UC ~$99, a change ~$40, M2 first-pass 0 of 3, ≥ 91 wizard items, defects that escaped the gates), open issues 25–33 each assigned to a package, and packages A (stability and cost), B (wizard), C (business correctness and end-to-end), D (extension packs: security, UX, data migration, operations), E (kit regression evals) and F (lessons from Anthropic's AI-native SDLC playbook: enforcing hooks, continuous evals, playbook metrics, risk tiers, Maintain loop, approval trail). Order agreed: A → B → C → D → F, E alongside C.
- **Rejected alternatives** recorded so they are not proposed again: SOLID as a full rule set, a design pattern catalogue in the Developer prompt, and BS trial issue 22.
- **docs/iconix-state-machine.html** header set to v1.0.143 (page content unchanged).

## [1.0.142] — 2026-12-26

UC rewrites after M1 are shown as applied; Traceability reads each file once (BS trial issues 23, 24).

- **Problem (23).** On BS-UC-001 the Analyst split step 3 into steps 3–5 while drawing BS-RB-002, as ICONIX expects, but the UC was already approved at M1 and the wizard told the user that nothing had changed before `submit`, then asked to approve a change that was already in the file.
- **Analyst.** When a UC approved at M1 must change for the RB, change only what the RB needs, record each change under `## UC rewrites` in `analysis-notes/UC-XXX-notes.md` (old step → new step, reason) and list them in the handoff as applied.
- **Orchestrator wizard.** A change already in the working tree is an item marked `→ applied; reply no to revert` with a short old → new diff, never a proposal; the wizard never says nothing has changed when `git status` shows files the step's agents wrote. `no` sends the owner to revert it and bring dependent artifacts back in line (`fix-owners`).
- **Problem (24).** The step-check Traceability run read about 19 files three times each (56 Reads) and also read UC-004 review, cycle log and metrics files unrelated to the step.
- **Traceability gate `bulk-read`.** Read each file at most once per run and keep it for every later check; a step check reads only the files named in the dispatch and the files they cite.
- Vietnamese copies, state machine page header (v1.0.142) and matrix "Last reviewed" updated. Theory audit: Ch5 #8 (expect to rewrite the use case while drawing the robustness diagram) stays ✅ — the Analyst still rewrites UCs; the change only makes the rewrite visible and revertible. No status shift.

## [1.0.141] — 2026-12-26

`/iconix-upgrade` keeps `kit_version` honest (BS trial issue 21).

- **Problem.** On the BS project, `/iconix-upgrade` 1.0.138 → 1.0.140 set `kit_version: "1.0.140"` while all 16 agents, the commands and `.ci/validate-traceability.sh` were still 1.0.138: the upgrade agent only adds config, templates and CI files, and agents are refreshed by `iconix-init --force`, which nothing prompted. None of the v1.0.139/140 fixes were active, yet the version said they were.
- **Layer F — kit files.** The upgrade agent compares the installed `.claude/agents`, `.claude/commands`, `.claude/scripts`, `.ci/validate-traceability.sh` and the installer's `.gitignore` lines with the kit source. Gate `kit-files-sync`: when any differ, it shows the list and the `iconix-init --force` command and stops; the user runs it or replies `run`. It then compares again and tells the user to start a new session.
- **Step 4.** `kit_version` is set to the target only when Layer F is in sync; otherwise it stays unchanged and the report's Summary records `Kit files behind: N`.
- `/iconix-upgrade` command, upgrade report template (Layer F table, Summary line), README (`Updating the kit`, command table), state machine page (command and template entries, header v1.0.141), Vietnamese copies updated. Tooling change: no theory audit needed.

## [1.0.140] — 2026-12-26

Second fix package from the BS trial: the remaining open issues 2, 3, 4, 10, 13, 16 and 17.

- **Stakeholder questions are not answered by the wizard (issue 2).** The trial's wizard proposed answers for the open `[VERIFY]` items of a `Blocked` intake. Orchestrator `# Confirmation protocol`: a question raised by an intake is always `(needs your answer)` with the person who should answer it, never a proposed value. The Product Owner surfaces such items as questions without proposed answers.
- **A pending wizard survives the session (issue 3).** The Orchestrator writes the wizard to `.claude/iconix-wizard.md` (`Status: open`, one line per item), updates it after each reply and marks it done after `submit`. The next `/iconix-next` offers `resume` or `discard`. Both installers add the file to `.gitignore`; `/iconix-next` lists it as a file the main session writes.
- **Decisions become intakes (issue 4).** `BS-REQ-009` came from a wizard answer with no source file. The Product Owner now saves such a decision as `intake/<date>-decision-<slug>.md` (question, the user's words, date) and triages it like any intake; decision intakes have no Status block.
- **Template containers are not the project's architecture (issue 10).** ADR-001 in the trial described the config template's example containers (Backend, WebAPI, Frontend, Database) as the configured architecture. `templates/iconix.config.yaml` gets `architecture.containers_confirmed: false`; Architect gate `template-containers`: while it is false, propose containers, stop for the user's confirmation, write them and set it to true. Configs without the key are treated as confirmed.
- **Only ICONIX agents are dispatched (issue 13).** The trial's Orchestrator started a `general-purpose` "PLACEHOLDER — do nothing" agent on Opus. New "What you never do" bullet.
- **Traceability reads in bulk (issue 16).** A step check read 578 files one by one. Traceability gate `bulk-read`: Grep over folders, one REPL script, or `validate-traceability.sh`; single reads only for a finding's context.
- **Code Mode section in every agent (issue 17).** Phase 9 agents called Read/Bash 5–8 times more often than REPL. Each agent ends with `# Code Mode`: batch independent reads, searches and commands into one REPL script; without REPL, Grep or Glob whole folders first.
- Sync: README (gitignore note), state machine page (Idle dispatch rules, config template entry, header v1.0.140), Vietnamese copies of all 16 agents and `/iconix-next`. No change to pipeline states, so `iconix-state-machine.puml` is unchanged.

## [1.0.139] — 2026-12-26

Fix package from the hands-on BS trial (one UC, intake to merge). Each item cost the trial an extra gate round or a manual edit.

### Changed
- **Orchestrator `parallel-inputs` gate (trial issue 9).** The Architect starts on a UC only after the Analyst returns its RB, and the Tester only after the Developer has registered the SD; then the Tester runs in parallel with the class model and skeletons. In the trial the Architect read the RB 19 seconds after it was written (right only by timing), and 52 TCs cited `BS-SD-pending`. The Developer accepts an "SD first" dispatch; the Tester never writes a placeholder SD ID.
- **Architect `pdr-self-check` gate (issue 11).** Before returning, the Architect walks its PDR checklist and produces `package-map.md` and `integration-surface.md` even when the dispatch names a narrower task; `TBD` in "Effective stack" needs a `Proposed` ADR. The Orchestrator no longer narrows an agent's deliverables in a dispatch. The trial's M2 r1 failed on the two missing files.
- **Orchestrator `fix-owners` gate (issue 12).** A fix that changes a UC, an RB or a container mapping is traced along UC → RB → container mapping / NFR / ADR → SD → TC, and every owner is dispatched. The trial added an alternate course with the PO and Analyst only, and M2 r3 failed because the container mapping did not cover it.
- **M3 checklist allows skeletons (issue 14).** `milestone-report-template.md` and both M3 PR templates said "No code under `src/`", contradicting the Developer's skeletons before M3. They now require skeleton-only code (signatures, bodies not implemented).
- **9.1 stack decisions first (issue 15).** A TBD "Effective stack" or a technology choice the user makes at 9.1 goes to the Architect for an ADR before the Developer codes. In the trial SQLite / EF Core reached the code with no ADR and the Reviewer raised R-05.
- **Relayed ADR acceptance (issue 19).** The Architect may set `Accepted` on an ADR that names an approver when the dispatch quotes the approver's own words and date (a confirmation-wizard item relayed verbatim counts), and records them under `## Status`. The Orchestrator must quote them. In the trial no agent could accept BS-ADR-004 and the user edited it by hand.
- **`validate-traceability.sh` scope (issues 18, 20).** `--full-scan` now includes untracked files not excluded by `.gitignore` (new Phase 9 code was invisible to it). Only code files need a `Traceability:` comment; project, config and data files (`.csproj`, `.json`, …) are skipped, and globs in an optional `.traceignore` are skipped too. The trial merge failed on 6 `.csproj` and 2 JSON files.
- README Parallelization, `iconix-state-machine.puml` notes N1 / N2 and 9.1, `/iconix-trace-check`, the state machine page (N1, N2, 9.1) and the Vietnamese copies of the four agents and the command updated to match.
- Theory audit: Ch7 #2 and #3 / #5, Ch12 #8 cited; matrix "Last reviewed" bumped, no status shift.

## [1.0.138] — 2026-12-25

### Added
- `git.integration_branch` (e.g. `RC/{release}`): the base branch UC, batch, `arch/` and `bugfix/` branches start from and merge back to; diffs, trace checks and drift checks compare against it; the release merges into `git.default_branch` when the user closes it. Empty = `default_branch` (unchanged behaviour).
- Local mode: a repo with no `origin` remote gets no PRs or pushes; each merge is a local `git merge --no-ff` the user confirms first (Git agent, Orchestrator M1 batch merge and 9.4).
- Git agent **Committing** rules: the only agent that stages or commits, and only when asked; stops when the index already holds files outside the commit plan; stages by explicit paths per group; keeps approved gate reports (and earlier `-rN` runs) in the commit; trailer lines exactly as dispatched; dates from `date +%F`.
- `iconix-init` / `iconix-init.ps1` write the repo's current branch (or `init.defaultBranch`) into `git.default_branch` instead of always `main`.
- `/iconix-upgrade` adds `integration_branch: ""` and flags a `default_branch` the repo does not have.

### Changed
- `iconix-git` runs on Sonnet (was Haiku): the BS trial's Haiku run left approved gate reports out of the commit, changed the co-author line and wrote the wrong year.
- Branch conventions, `/iconix-pr`, `/iconix-trace-check` and Reviewer drift mode use the base branch instead of `main` / `default_branch`.

### Why
Found by the BS greenfield trial: the repo's `master` vs the config's `main`, a release branch `RC/R1` the kit had no place for, a local-only repo with no PR path, and a weak Haiku Git agent. Tooling only, no ICONIX rule changed, so no theory audit.

## [1.0.137] — 2026-12-25

### Added
- Architect `# Architecture characteristics`: before NFR annotations, the
  Architect reviews the NFR catalog as the characteristics the architecture
  must protect. It proposes implicit characteristics the requirements leave
  unstated (`Origin: implicit`, `[VERIFY]`, confirmed by the user at the M2
  gate), splits composite goals ("maintainable", "agile", "scalable") into
  measurable NFRs that name their statistic and load, marks `Structural
  impact`, fills `Decision drivers (top 3)` (used by the architecture style
  ADR), and gives every structural NFR a fitness function with an owner.
- New on-demand reference `docs/iconix/templates/nfr-characteristics-reference.md`
  (what counts as a characteristic, business goals → characteristics,
  composite splits, implicit cues, statistics, fitness functions by category),
  written for the kit after Richards & Ford. Installers copy it; both smoke
  tests assert it.
- `nfr-catalog-template.md`: `Decision drivers (top 3)` section; per-NFR
  `Origin`, `Structural impact`, `Fitness function`; quality checks for
  statistic and load, composite split, drivers, fitness functions, implicit
  NFRs. The "do not invent" category note now allows confirmed implicit ones.
- Package map: default cross-package rule "no dependency cycles".
- Developer / Tester implement NFR fitness functions assigned to them in
  Phase 9.1; Reviewer check #5 checks them; nfr-annotations test hints carry
  them; M2 report lists implicit NFRs awaiting confirmation and the drivers.

### Fixed
- `nfr-catalog-template.md` second NFR example used an `Owner` field the
  first one did not; both now use `Defined by` / `Enforced by`.

### Theory audit
- Kit extension row added under Ch7 "Key TA concepts". Ch7 #8 and #7
  reinforced, #5 kept (implicit NFRs need the user's confirmation). No rule
  status shift; Summary Coverage Matrix unchanged.

## [1.0.136] — 2026-12-25

### Added
- Architect decision rule 8: a decision is architecturally significant, and
  gets an ADR, when it affects structure, an NFR, a dependency, an interface
  between containers, or a construction technique (`Significant because:`).
- Architect decision rule 9: the project's first ADR records the architecture
  style. At most three NFRs as decision drivers; count the architecture quanta;
  one quantum defaults to a modular monolith, more than one needs at least two
  styles compared. Migration records the style read from the code as
  `Proposed` with `[VERIFY]`. New on-demand reference
  `docs/iconix/templates/architecture-style-reference.md` (method,
  partitioning, styles, costs of going distributed), written for the kit after
  Richards & Ford, *Fundamentals of Software Architecture*; it does not copy the
  book's ratings. Installers copy it; both smoke tests assert it.
- `system-architecture-template.md` section `0. Architecture style`.
- Architect decision rule 10 and `adr-template.md`: `Approval needed` and
  `Decided by / date`, `Significant because`, `Decision drivers`, at least
  two options with the status quo among them and a con for each, a trade-off
  table, `Evidence and cost` per option, `Revisit when`, and a `Compliance`
  table (the fitness function that keeps the code faithful to the decision).
  An option with no team experience and no POC/spike keeps the ADR `Proposed`.
- The Architect never sets `Accepted` on an ADR that adds cost, touches
  security or changes what another team must do; the milestone report lists
  ADRs waiting for approval and checks the style ADR at M2.
- Compliance checks are applied in Phase 9: Developer implements architecture
  tests assigned to it, Tester performance/contract/runtime checks, Reviewer
  check #6 flags a missing automated check or a manual-check breach as
  `[DRIFT]`.

### Fixed
- Upgrade Layer C now also refreshes `*-reference.md` files from the kit's
  `docs/iconix/templates/`, not only `templates/`.

### Theory audit
- Ch7 Top 10 Technical Architecture Errors: **#10** (hardware cost), **#9**
  (legacy architecture by default) and **#6** (new technology without evidence)
  move ❌ → ✅. Ch7 summary 7|0|3|0 (70%) → 10|0|0|0 (100%). Ch7 #5 and #4
  reinforced, no shift. Checked against the Rosenberg & Stephens Ch7 text.
- New kit-extension row under "Key TA concepts": architecture style choice,
  decision drivers and fitness functions, after Richards & Ford.

## [1.0.135] — 2026-12-25

### Changed
- README links the interactive state machine page on GitHub Pages
  (https://nqthuan82.github.io/iconix-claude-kit/docs/iconix-state-machine.html), so readers can open it without cloning the repo.

## [1.0.134] — 2026-12-25

### Added
- **Contract tests (kit extension, off by default).** New config `testing.contract` (`enabled: false`, `framework`, `external_providers: consumer_only`).
  - Architect: container mapping gets `## Contract seams`, one row per interaction that crosses a process boundary (HTTP / gRPC between containers, queues and events, third-party APIs from `integration-surface.md`, runtime plugins through `role: contracts`); calls inside one process are never seams. New PDR check.
  - Tester: TC type `contract` and `# Contract TCs`: a consumer-side TC per SD message across a seam marked yes, a TC per error response from an alternate course, a provider-side TC when this or another team owns the provider; third-party providers consumer-only against their published spec. A seam marked yes without its contract TCs blocks M3.
  - Reviewer check #7: a cross-process call missing from `## Contract seams` is `[DRIFT]`.
  - Upgrade adds `testing.contract` switched off.
- Templates (config, container mapping, test case, test plan), README, smoke tests (bash and PowerShell), state machine HTML (Architect, Tester, config, container mapping, test case; EN then VI; header v1.0.134), Vietnamese agent copies.

### Theory audit
- Kit extension, not an ICONIX rule. The book has no contract tests; Ch12 stops at integration tests (Boundary↔Entity data flow across module boundaries), which stay unchanged. Contract TCs are derived from the same SD messages, so they keep the REQ → UC → RB → SD → TC chain.
- Matrix: one kit-extension row next to the code coverage row; no rule status shift; Summary Coverage Matrix unchanged.

## [1.0.133] — 2026-12-25

### Added
- **Code coverage gate at Phase 9.1 (opt-in).** New `testing.code_coverage` config section, off by default: `on_fail: block | warn` (default `block`), `min_line` / `min_branch` floors (default `null`), `no_drop_vs_base` (default `true`: a changed file must not lose coverage against the branch it merges into), `command`, `report`, `exclude`; a container may override `command` / `report`. The kit had no code-coverage check: coverage was only "every course and every RB controller has a TC" at M3.
  - **Tester** `# Code coverage gate`: runs the coverage command once the suite is green, compares floors and the no-drop rule, and classifies each gap: 1 missing unit test (Developer), 2 missing TC (Tester), 3 code outside the design (Reviewer), 4 not worth testing (user), 5 drop vs base (1–3 by cause). With `block` it does not signal "ready"; it never waives a gap.
  - **Orchestrator** 9.1: puts the classified gaps to the user through the confirmation wizard, dispatches the owners after `submit`, re-runs the gate; each round counts toward `phase9.max_iterations_per_uc`; only the user waives, recorded under `## Coverage waivers`.
  - **Reviewer** Pre-merge drift mode: checks type 3 rows as Code↔SD drift candidates.
  - **Upgrade**: adds a missing `testing:` section with `code_coverage.enabled: false`; `testing:` marks v1.0.133 in version detection.
  - Templates: `phase9-cycle-template.md` gets `## Coverage gap` and `## Coverage waivers`; `test-plan-template.md` gets "6. Code coverage targets" (framework / dependencies becomes 7).
  - README Phase 9 configuration; both installer smoke tests assert the `code_coverage:` section; state machine HTML (9.1 panel, config, cycle log and test plan templates, EN then VI); Vietnamese copies of the four agents.

### Theory audit
Kit extension, not an ICONIX rule. The book measures test coverage by RB controllers (Ch12: "ensuring proper test coverage for your controllers"; "those unit tests should be driven from the controllers on your robustness diagrams"), and has no code-coverage percentage; that controller gate stays the M3 gate. The "code outside the design" class feeds the Reviewer's drift check (Ch10 #4, keep design and code in sync). Matrix: one "kit extension, not counted" row next to the TDD row; no rule status or chapter count changes.

## [1.0.132] — 2026-12-22

### Changed
- **State machine HTML and Vietnamese copies follow the Graphify removal (v1.0.131).** Migration diagram: the "Phase 0 / 0b graph readiness" state and its graph / code-walking branches are gone; structural-entry leads straight to Phase 1 code survey. `/iconix-graphify` leaves the command catalogue (13 commands) and `graphify-setup.md` the template catalogue. Panels of the router, infra, structural, Phase 3, Phase 5b, the config and handoff templates and the "existing codebase" transition now describe one code-walking mode and the EXTRACTED / INFERRED / AMBIGUOUS confidence labels; structural is "Phase 1–4b". English first, then Vietnamese, stamped. `docs/vi/agents/` for the three migration sub-agents re-translated in full (Opus; frontmatter, code blocks and inline code checked identical), router, orchestrator and upgrade patched; `docs/vi/commands/iconix-graphify.md` deleted. Header v1.0.132.

Docs only; no coverage status change.

## [1.0.131] — 2026-12-22

### Removed
- **Graphify integration.** The migration sub-agents read the code themselves; the optional "graph-assisted" mode, which queried a Graphify knowledge graph (`graphify-out/graph.json`), is gone. Why: it was never exercised in a trial and had no tests, it needed an extra install and a graph rebuild before each run, its main advantage (cheap structure lookups) is now largely covered by agents filtering code in Code Mode, and its instructions took about half of the structural and semantic agents. Removed: `/iconix-graphify`, `templates/graphify-setup.md` (no longer installed), the `knowledge_graph` config section and the per-container `graph_path` key, and in the agents: structural Phase 0 (graph readiness) and Phase 0b (graph pre-scan; cross-container correlation stays in infra/structural Phase 1b by grepping HTTP clients, gRPC stubs and topics), per-container graph resolution, graph node IDs and statistics, community-detection grouping of UCs.

### Changed
- **`iconix-migration-infra`, `-structural`, `-semantic`: one code-walking workflow.** The graph-assisted sections were the full description and code-walking was written as "same as graph-assisted except …"; each phase is now a single section that keeps every output, gate, `[VERIFY]` rule and checkpoint write. Tokens: structural ~8,831 → ~6,449, semantic ~9,717 → ~8,689, infra ~8,522 → ~7,727. `templates/handoff-report-template.md` and `migration-stack-patterns-reference.md` lose their graph fields.
- **`EXTRACTED` / `INFERRED` / `AMBIGUOUS` stay as the kit's confidence scale**, now defined without the graph: read directly from code, schema, config or an API spec / derived from naming, comments or conventions / name match only or several readings (always `[VERIFY]`). Sequence-diagram messages read from a call site are `EXTRACTED (<file>:<line>)`.
- **Checkpoint `mode`** defaults to `code-walking` (`scripts/checkpoint.py`); a checkpoint from an older kit with another mode continues in code-walking with a note in the survey / handoff report.
- **`iconix-upgrade`** reports Graphify leftovers in a project (the `knowledge_graph` section, `graph_path` keys, `.claude/commands/iconix-graphify.md`, `docs/iconix/templates/graphify-setup.md`) as LOW findings to delete; it never deletes them and leaves `graphify-out/` alone.
- Orchestrator, migration router, installers (copy line and help line), both installer smoke tests (now assert nothing of Graphify is installed), README, CLAUDE.md (13 commands; Graphify section replaced), BACKLOG and the worked-example config updated.

Not yet updated (next release): `docs/iconix-state-machine.html` (migration diagram, command and template catalogues) and the Vietnamese copies of the six changed agents; the CI freshness step warns about them meanwhile. Tooling change, no ICONIX rule affected: the process-reference matrix has no Graphify row; no coverage status change.

## [1.0.130] — 2026-12-22

### Changed
- **English page strings reviewed against the Vietnamese and the kit's files.** All 483 strings of `docs/i18n/state-machine.en.json` were checked for meaning (against the Vietnamese they were translated from) and for terminology (agent, mode, verdict, check, file and config names against `agents/`, `commands/`, `templates/`). One fix: the command panel heading "On the diagram" becomes "Related on the diagram", as in the Vietnamese. Spelling stays mixed British/American, as in the agent files.

## [1.0.129] — 2026-12-22

### Added
- **`docs/iconix-state-machine.html` is bilingual: English (default) and Vietnamese.** An **EN | VI** switch in the header changes the language of every panel, catalogue, scenario, legend and button; the choice is remembered (`localStorage`, or `?lang=vi` in the URL). Agent and command pages open in the page language and keep their own VI / EN switch.
- **`docs/i18n/state-machine.en.json`** (source, 483 strings) and **`state-machine.vi.json`** (translation, each entry stamped with the first 12 hex of the English string's sha256). The page's hand-written text moved out of the HTML into these files; the HTML keeps only structure (coordinates, links) and fills the text at load. English was translated from the existing Vietnamese with Opus and checked key by key (same keys, same `<` count and `<code>` spans); in Vietnamese the page shows exactly the previous text (verified field by field).
- `tools/build_agent_docs.py` embeds both files into the HTML, `--stamp-i18n KEY|prefix*|all` marks Vietnamese strings current, and `--check` warns on a missing or stale Vietnamese string, an orphan Vietnamese key, and a `T('…')` / `data-t` key used in the HTML but absent from the English file. Two new tests.
- CLAUDE.md (sync item 4: English first, then Vietnamese, then `--stamp-i18n`), the hook reminder, the CI step comment and README "What's inside" cover `docs/i18n/`.

Docs and tooling only; no coverage status change.

## [1.0.128] — 2026-12-22

### Added
- **CLAUDE.md `## Keeping README and state machine in sync`, item 4: `docs/iconix-state-machine.html`.** The page's hand-written parts (pipeline and migration diagrams, the panel of every state and transition, template and command catalogues, scenarios, `AGMAP` / `AGROLE`) are now part of the sync review, and the header version is set to the new CHANGELOG version once the page is reviewed. Nothing required this before: the page stayed at v1.0.85 through 34 releases until v1.0.120.
- **Hook reminder** (`.claude/hooks/check-iconix-surface.sh`): after an edit to the user-facing surface it now also lists (4) the HTML's hand-written parts and header version and (5) re-translating, stamping and re-embedding a changed agent or command.
- **CI (warn only):** `tools/build_agent_docs.py --check` also warns when the HTML header version differs from the newest CHANGELOG entry. It is a coarse signal (the page was not reviewed for this release), not a content check. New test.

Docs and tooling only; no coverage status change.

## [1.0.127] — 2026-12-22

### Added
- **Vietnamese pages for the 14 commands** in `docs/iconix-state-machine.html`. Each command panel in "Danh mục command" gets a "Mở toàn văn file command (VI / EN)" button that opens the full-page viewer (the one the agent pages use) on `commands/<name>.md`: Vietnamese 1:1 copy, VI / EN switch, previous / next command, back to the diagram, "Danh mục command" link, the command's states on the diagram, and section links (for example `# UC selection order` in `/iconix-status` opens the Orchestrator at that heading).
- **`docs/vi/commands/*.md`**: 1:1 Vietnamese copies of all 14 commands (Opus), stamped like the agent copies; frontmatter, code blocks, inline code and `$ARGUMENTS` unchanged (checked file by file).
- `tools/build_agent_docs.py` handles both kinds: commands embed into a separate `command-docs` element, `--stamp commands/<name>` stamps a command copy (a bare name is still an agent), `--check` covers both. New test for commands.
- CLAUDE.md, README "What's inside" and the CI step comment cover `docs/vi/commands/`.

Docs and tooling only; agents, commands and matrix unchanged.

## [1.0.126] — 2026-12-22

### Added
- **Section links on the agent pages of `docs/iconix-state-machine.html`.** An inline reference to an agent section, such as `# When to split a use case` or `# REQ change flow`, is now a link: in the same agent it scrolls to the heading (briefly highlighted), in another agent it opens that agent's page at the heading (marked ↗). Headings are matched by position between the English source and the translation, so a reference written in English finds the translated heading. A top-level reference also matches a heading that starts with it (`# Phase order` → "# Phase order you enforce"); references to template or report sections (`## Traceability`, `## Preconditions`, …) stay plain code. Each page also gets a collapsible "Mục lục" of its top two heading levels, and code blocks no longer show a per-line inline-code background.

Docs only; agents, translations and matrix unchanged.

## [1.0.125] — 2026-12-22

### Added
- **"Danh mục agent" in `docs/iconix-state-machine.html`.** A header button (next to the template and command catalogues) lists the 16 agents by group (Pipeline, Migration, Tiện ích) with a one-line role and model. Clicking one opens a full-page view of the agent's `agents/*.md`, rendered from Markdown, with "← Quay lại sơ đồ", previous / next agent, a **VI / EN** switch to compare with the original, and links to the states the agent owns on the diagram. Each state panel gains an "Agent phụ trách" link.
- **`docs/vi/agents/*.md`**: 1:1 Vietnamese review copies of all 16 agents (prose translated; frontmatter, code blocks, inline code, paths, IDs and `<gate>` tag lines unchanged — checked file by file). Documentation only, never installed or loaded as agents. Each starts with `<!-- vi-source: agents/<name>.md sha256=<hex> -->`.
- **`tools/build_agent_docs.py`** (stdlib only, in `tools/` so `iconix-init` never installs it): `--stamp` records the source hash, the default run embeds sources and translations into the HTML, `--check` reports missing or stale translations and an out-of-date HTML (`--strict` exits 1). Tests in `tools/tests/`.
- **CI:** `validate-agents` step **Agent translation freshness** (warn only); `test-scripts` also runs `tools/tests/`.
- CLAUDE.md `## Vietnamese agent translations` describes the re-translate / stamp / embed routine; README "What's inside" lists `tools/` and `docs/vi/agents/`.

Docs and tooling only; agents, matrix and `iconix-state-machine.puml` unchanged.

## [1.0.124] — 2026-12-21

### Added
- **Migration detail diagram in `docs/iconix-state-machine.html`.** A "Sơ đồ pipeline | Chi tiết migration" switch in the header opens a second diagram: the router (`router.py`, Cases A–E), the three sub-agents as composites with their steps (infra: scope & params, pre-flight, checkpoint, dependency recon, Phase 1b; structural: entry gate, Phase 0/0b, 1, 2, 3, 4, 4b, 4c, code-walking path; semantic: entry gate, Phase 5, 5b, 5c, 5d, 6, 7), the hand-back to the router after each completion gate, human review, `/iconix-promote` (with the [VERIFY] loop) and the way back to M1, plus a next-batch (`--scope`) loop. Every state and transition has a Vietnamese panel drawn from `agents/iconix-migration*.md` and `commands/iconix-promote.md`; the existing "Migration" scenario now steps from Idle through the detail diagram and back to M1 (no separate scenario chip, so the header has no near-duplicate of the "Chi tiết migration" switch). The MigrationFlow panel on the main diagram links to it, and links in the migration panels lead back to M1 Gate.

Docs only; matrix, agents and `iconix-state-machine.puml` unchanged.

## [1.0.123] — 2026-12-21

### Added
- **"Danh mục command" in `docs/iconix-state-machine.html`**, next to "Danh mục template" in the header (and in the intro panel). It lists the 14 slash commands in five groups (main flow, change & bugs, review & Git, migration, utilities) with their arguments. Each command opens a panel (Vietnamese) saying what it does, which agent runs it and which states it relates to; those states get the dashed outline the template catalogue uses, and the panel names the command file. Every state panel gains a "Command liên quan" list. Back navigation works as for templates.
- Theory audit: documentation only; no rule, gate or phase changed.

## [1.0.122] — 2026-12-21

### Added
- **`/iconix-status` section 0, "Current release".** Nothing answered "which UCs in this release still need work" in one place. The new section reads `project.current_release` and every UC's `**Release:**` (blank = current) and prints one row per UC, current release first, then backlog, then other releases: RB / SD / TC IDs, the latest gate report listing the UC (file, the UC's verdict, `approved` when a Dispositions row records it) and the next step. The next step comes from `# UC selection order` in `iconix-orchestrator.md` (referenced, not repeated); the UC `/iconix-next` would pick is marked ★ with a one-line reason, and a summary line counts UCs needing work, ready for Phase 9 and in backlog. Section 6 points at the ★ UC.
- `README.md` command table and quick-start comment, and the ReleaseScope panel of `docs/iconix-state-machine.html`, mention it.
- Trial (read-only, $0.36): on the swapped-ID trial project the table listed SH-UC-002 Log In ★ "because SH-UC-001 invokes it", SH-UC-001 next, SH-UC-003 as a backlog stub, and "2 UCs in R1: 2 need work, 0 ready for Phase 9; 1 in backlog"; no file changed.
- Theory audit: read-only reporting on the v1.0.117 / v1.0.119 rules (Ch3 #9 release strategy; selection order is a kit extension); no rule, gate or phase changed, matrix and `iconix-state-machine.puml` unchanged.

## [1.0.121] — 2026-12-21

### Changed
- **`docs/iconix-state-machine.html`: explain `project.current_release`.** The page only named the field. The ReleaseScope panel now says where it lives (default `"R1"`, changed by the user only), how it pairs with each UC's `**Release:**` (equal or blank = written in full and routed; `backlog` = stub), that the Orchestrator picks only current-release UCs and never routes a backlog UC past M1, how a backlog UC joins a release (set Release, write courses, run M1), and a one-line `grep` to list them. The `iconix.config.yaml` template entry gets a matching note.
- Theory audit: documentation of the v1.0.117 rule (Ch3 #9); no rule, gate or phase changed.

## [1.0.120] — 2026-12-21

### Changed
- **`docs/iconix-state-machine.html` brought up to v1.0.119** (it still described v1.0.85). Diagram: the Product Owner composite now has six substates in two rows (new **IntakeTriage** and **ReleaseScope**), a new Requirements → REQ Change transition for intakes triaged CHANGE / BOTH, and new labels on Idle → Branch creation, Branch creation → Requirements (one-UC vs batch branch) and M1 → Preliminary Design (batch PR merge, then one feature branch per UC). Detail panels (Vietnamese) cover the v1.0.86–v1.0.119 process changes: routing and UC selection order, main-session Orchestrator, trace cadence, batch wizard replies, user-only choices in dispatches, gate-report naming / Scope / Verdict per UC / Dispositions, `ids.py` allocation and registry check, `check_puml.py` (check #19), RB layout and step labels, named CLS IDs. New template entry `intake-log-template.md`; updated config, branch-conventions, milestone-report, use-case and use-case-diagram entries; two new scenarios ("Lô nhiều UC theo release", "Intake sửa UC đã có"); intro lists the changes since v1.0.85.
- Theory audit: documentation of already-audited process changes (v1.0.115, v1.0.117–119); no rule, gate or phase changed, so the process-reference matrix and `iconix-state-machine.puml` are unchanged.

## [1.0.119] — 2026-12-21

### Added
- **UC selection order** (`# UC selection order` in `agents/iconix-orchestrator.md`; `/iconix-next` refers to it). Replaces "first UC without a robustness diagram, else first without a sequence diagram", which looked only at files: (1) continue a UC whose latest gate report is NOT READY or not yet approved; (2) then a current-release UC that needs its robustness diagram (after M1) or sequence diagram (after M2), UCs that another current-release UC invokes first, then the lowest ID; (3) a UC past M3 is only reported as ready for Phase 9, never started unasked; backlog UCs never.
- **Batch branch `requirements/<release>-<slug>`.** When the triaged intakes imply more than one UC, intake triage, PO drafting and the M1 gate of the whole batch run on one branch; its M1 PR merges it, and each current-release UC then gets its own `feature/UC-XXX-<slug>` from the default branch when it enters the Analyst step. One-UC work keeps `feature/UC-XXX-<slug>` from Phase 1. Added to `templates/git-integration/branch-conventions.md`, the Git agent's branch table and validation, and `/iconix-pr` (a batch branch may open only an M1 PR).

### Changed
- Branch protocol: before any checkout with uncommitted changes, the Orchestrator stops and asks (commit, stash or stay) and never commits for the user. Seen in the v1.0.115 trial, where uncommitted BS-UC-002 work blocked a new branch.
- State machine: BranchCreate names both branch kinds; M1 → Preliminary Design notes the per-UC branch after a batch. README pipeline sketch and a UC-selection note.

### ICONIX audit
- No book rule fixes the order of UCs: ICONIX is a "pluggable process" and the order is the team's choice. The new matrix row in Ch1 is marked as a kit extension and not counted. The invoked-first default leans on **Ch10 #9** (find design errors before code is built on them): in the trial, BS-UC-001 passed M3 before the Login UC it invokes was drafted, and Login's M1 then reopened a BS-UC-001 decision.
- Branch naming is git integration, not an ICONIX rule; gate order M1 → M2 → M3 per UC is unchanged.
- No coverage status change; Summary Coverage Matrix unchanged.

## [1.0.118] — 2026-12-21

### Fixed
- **The Orchestrator chose the release for the user.** In the v1.0.117 trial without Code Mode, the main session dispatched the PO with "wishlist use case(s) … (current release, not backlog)". The PO noted that its `release-scope` gate needs the user's choice but followed the dispatch: it wrote full UCs marked `Release: R1` and M1 ran on them. The same trial with Code Mode stopped correctly. Fixed on both sides:
  - `agents/iconix-product-owner.md` (receiving agent, primary rule): only the user's answer counts; a dispatch that assigns a release without quoting that answer does not replace the STOP.
  - `agents/iconix-orchestrator.md` `# What you never do`: never make, in a dispatch, a choice that an agent's gate reserves for the user; pass on only the user's quoted answers.

### Verified
- **Code Mode cost, A/B on the trial project** (same state, same prompt, fresh sessions): with Code Mode $1.20, without $1.68, but the runs did different work (without it the PO also wrote the UC courses and Traceability ran M1 for $0.37). Agent for agent the costs match: PO $0.68 with 16 API calls vs $0.74 with 17; main session $0.53 vs $0.57, 6 calls each. Cost is dominated by cache reads (~1.2M tokens for the PO either way), which Code Mode does not reduce; one sample per side.

### ICONIX audit
- Ch3 #9 (✅): the release choice stays with the user, as the book's per-release strategy assumes. No coverage status change; matrix and state machine unchanged.

## [1.0.117] — 2026-12-21

### Added
- **Release scoping** (`<gate id="release-scope">` in `agents/iconix-product-owner.md`). After the domain model the PO lists every candidate UC the NEW intakes imply (ID, title, package, actors, Invokes) and draws each on its package overview, then stops for the user to mark which ones join the current release. Only those get full UCs. The rest get stub files (`## Metadata` + `## Traceability`, `**Release:** backlog`, "Not written: backlog") and stay on the package diagram with the `<<backlog>>` stereotype. Bringing a backlog UC in: set its Release, write its courses, run M1 for it.
- `project.current_release` in `templates/iconix.config.yaml` (default `"R1"`); `**Release:**` in the `## Metadata` of `templates/use-case-template.md`; `<<backlog>>` style and example in `templates/use-case-diagram-template.puml`. Backward compatible: a UC without `Release`, or a project without `current_release`, counts as in the current release (`/iconix-upgrade` only adds missing sections, so existing projects add the key by hand).

### Changed
- PO M1 checklist: every UC has a `Release:` value; course-level items apply to current-release UCs only.
- Traceability: a backlog UC gets checks 1, 6, 7, 8, 10–14 and 18 only, is never in a gate's Scope, and is skipped by course-level, M2 and M3 checks.
- Orchestrator never routes a backlog UC past M1; `/iconix-next` picks only current-release UCs.
- State machine: PO substate `ReleaseScope` between the domain model and UC drafting. README: `project.current_release` and the pipeline sketch.

### ICONIX audit
- **Ch3 #9** (organize use cases with use case diagrams / packages, ✅): implements the book's strategy for this rule, "identify all the use cases within a functional area on the use case diagram, but write the narrative descriptions only for the use cases that will participate in the current release", plus its tip to colour-code the current release on the diagram. Matrix row's kit-location text updated; status unchanged.
- **Ch4 #6** (packages with a UC diagram each, ✅): unchanged; backlog stubs keep the no-ghost-UC check (Traceability check 11) intact.
- **Ch2 #3** (domain model before use cases, ✅): unchanged; the domain model is drawn before the candidate list and covers every candidate.
- No coverage status change; Summary Coverage Matrix unchanged.

## [1.0.116] — 2026-12-21

### Fixed
- **Wrong path to `branch-conventions.md`.** In the v1.0.115 trial the Git agent tried to read `templates/git-integration/branch-conventions.md`, a path that exists only in the kit repo, and got "No such file". `iconix-init` installs it at `docs/iconix/templates/git-integration/branch-conventions.md`. `agents/iconix-git.md` now cites that path; `commands/iconix-pr.md` cited a second wrong one (`docs/iconix/templates/branch-conventions.md`, without `git-integration/`) and now cites it too.

### Changed
- README `## Required tooling`, Code Mode note: agents in Code Mode tend to write compound shell commands (`cd <dir> && grep …`), which match fewer `Bash(...)` allow rules, so a permission-asking session may prompt more often. Seen in the trial: 5 such commands were denied under a narrow allowlist; the agents worked around them.

### Verified
- v1.0.115 intake triage on the trial project (fresh `/iconix-next`, Code Mode on): the Orchestrator routed the unlogged intakes to the PO first; the PO classified three old intakes NEW/Processed and a new one BOTH, stopped for confirmation, then wrote `intake/intake-log.md` and planned `/iconix-impact` for the CHANGE part without editing BS-UC-001.
- Code Mode in sub-agents: PO, Traceability and Git all ran through `REPL`; their Read, Write and Bash calls ran inside the scripts (`ranByToolUseId`), and file writes worked.

### ICONIX audit
- Path fix and docs only. No methodology surface touched; matrix and state machine unchanged.

## [1.0.115] — 2026-12-21

### Added
- **`intake/` folder and intake log.** Both installers create `intake/` and copy the new `templates/intake-log-template.md`; both smoke tests assert them. Intakes are saved as `intake/<YYYY-MM-DD>-<type>-<slug>.md` (a pasted intake is saved there first). `intake/intake-log.md`, owned by the Product Owner, has one row per triaged intake (class, IDs created or changed, status), so an intake with no row is unprocessed.
- **Intake triage** (`<gate id="intake-triage">` in `agents/iconix-product-owner.md`): before the intake checklist the PO classifies each unlogged intake as NEW, CHANGE, BOTH, DUPLICATE or NO-OP and stops for the user's confirmation. NEW parts take the normal flow; CHANGE parts go back to the Orchestrator for `# REQ change flow` (the PO never edits an existing UC straight from a raw intake); DUPLICATE / NO-OP are only logged.

### Changed
- **A Blocked intake no longer holds back the batch.** The PO logs it `Blocked`, skips it and re-triages it once Ready; only a goal it shares with a Ready intake waits.
- **Routing:** the Orchestrator heuristic and `/iconix-next` start with "a file in `intake/` with no row in `intake/intake-log.md` → Product Owner (intake triage)", before picking a UC.
- State machine: Idle → branch on a new file in `intake/`; PO starts with an `IntakeTriage` substate; Requirements → REQ Change on a CHANGE / BOTH intake. README layout, file trees and pipeline sketch updated.

### ICONIX audit
- Ch13 #9 / #10 (link requirements to use cases; traceability tooling, ✅): reinforced; the chain now starts at the intake file (intake → REQ → UC).
- Ch10 #9 (change the design and review the process, ✅): reinforced; an intake that changes existing artifacts must take the impact analysis and scoped re-gating of `# REQ change flow`.
- Ch4 #2 (review with stakeholders, 🚫): unchanged; triage only stops for the user's confirmation.
- No coverage status change; matrix unchanged.

## [1.0.114] — 2026-12-21

### Added
- **CI step "Agents list REPL (Code Mode)"** in `.github/workflows/validate.yml` (`validate-agents` job): fails when an agent's `tools:` does not list `REPL`, so the v1.0.113 rule is enforced instead of relying on CLAUDE.md. Tested locally: passes on all 16 agents; fails on a copy with `REPL` removed from `iconix-git`.

### Verified
- In Code Mode, a sub-agent's REPL script can call the tools its `tools:` list declares, and only those: `iconix-git` read `iconix.config.yaml` with `tools.Read`, ran `echo` through the shell, and `tools.list()` returned `Read, Grep, Glob, Bash`. The per-agent allowlist still holds inside Code Mode.

## [1.0.113] — 2026-12-21

### Added
- **Code Mode for all sub-agents.** All 16 agents in `agents/` now list `REPL` in `tools:`. Claude Code fixes a sub-agent's tools at start, and a sub-agent with a `tools:` list uses Code Mode only when `REPL` is in that list, so the kit's agents always used direct tool calls, even in a Code Mode session. With `REPL` listed, a sub-agent uses Code Mode when the session has `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1` and ordinary tool calls otherwise. No agent body changed; token budgets unchanged.
- Verified with `claude -p` on a scratch install: with Code Mode off, `iconix-git` got `Read, Grep, Glob, Bash` (the `REPL` entry is ignored); with Code Mode on, it got `REPL` and ran a script.
- README `## Required tooling` documents the optional Code Mode setting, including `--settings` for `claude -p` / Agent SDK runs; CLAUDE.md requires `REPL` in every new agent's `tools:`.

### ICONIX audit
- Tooling only (tool lists, docs). No methodology surface touched; matrix and state machine unchanged.

## [1.0.112] — 2026-12-21

### Fixed
- **Allocated IDs left unregistered.** In the fresh-session trial the Analyst ran `ids.py next` for BS-RB-002 but not `ids.py append`; Traceability caught it at the step check and registered the row. The `ids-own` gate in all five producing agents (Product Owner, Analyst, Architect, Developer, Tester) now ends with a handoff check: every allocated ID must have its row in `ids.registry.md`, because `next` only reads the ledger.

### ICONIX audit
- Ch13 #9/#10 (traceability, ✅): reinforced — an ID exists in the ledger from the moment its artifact is written. No coverage status change; matrix and state machine unchanged.

## [1.0.111] — 2026-12-21

### Fixed
- **Traceability now computes the gate-report name.** The v1.0.110 sentence ("ignore a dispatched path that breaks the rule") did not hold in the trial: the dispatch said "Write the result as a new report: `milestone-reports/M1-BS-UC-002-2026-12-21-r2.md`", the previous report already carried that non-conforming name, and Traceability followed both without comment. The sentence is replaced by `<gate id="report-name" mandatory="true">` in `agents/iconix-traceability.md`: the name is always the first free one in `M<N>-<YYYY-MM-DD>.md`, `-r2`, `-r3`, … for that gate and date; a dispatched path is overridden and recorded as `Report path in dispatch ignored: <path>` under `## Milestone`; non-conforming earlier names are never a precedent.
- Note: the trial could not test the v1.0.110 Orchestrator sentence, because a resumed session keeps the Orchestrator instructions it read at its first `/iconix-next`. A fresh `/iconix-next` session is needed for that.

### ICONIX audit
- Milestone 1/2/3 (✅): naming only. No coverage status change; matrix and state machine unchanged.

## [1.0.110] — 2026-12-21

### Fixed
- **The Orchestrator set gate-report paths, bypassing the naming rule.** In the trial the main session (acting as Orchestrator) told Traceability "Write the report to `milestone-reports/M1-BS-UC-002-2026-12-21.md`", so the v1.0.109 name (`M1-2026-12-21.md`) was never used; Traceability complied and only noted the deviation. Ownership is now explicit on both sides:
  - `agents/iconix-traceability.md` (receiving agent, primary rule): Traceability names the gate report; a dispatched path that breaks the naming rule is ignored, the kit name is used and the response says so.
  - `agents/iconix-orchestrator.md`: gate dispatches name the UCs in scope but never the report path.

### ICONIX audit
- Milestone 1/2/3 (✅): naming/ownership only. No coverage status change; matrix and state machine unchanged.

## [1.0.109] — 2026-12-21

### Changed
- **Gate report naming and scope: one report per gate run, not per UC.** The trial produced `M3-2026-12-21-r3.md` (a new date numbered on from the previous day's runs), and the rule "a same-day re-run adds `-rN`" left open what happens when two different UCs reach the same gate on one day. Now, in `agents/iconix-traceability.md` and `templates/milestone-report-template.md`:
  - the Nth run of the same gate on the same date adds `-rN` whatever UCs it covers; a later date starts again without a suffix;
  - `Scope` always lists the UC IDs;
  - a run covering more than one UC fills a new `## Verdict per UC` table, and the Recommendation is the worst verdict in it (so `iconix-metrics`, which reads one Recommendation per file, is unchanged);
  - the "passed M2 but no Implementation PR" check looks for the latest M2 report whose `Scope` lists the UC with a READY verdict for it.

### ICONIX audit
- Milestone 1/2/3 (✅): a gate stays a review of a set of artifacts at one point in time; the per-UC table makes each UC's outcome explicit. No coverage status change; matrix and state machine unchanged.

## [1.0.108] — 2026-12-21

### Fixed
Two installer gaps surfaced when the trial project was put under git before Phase 9.
- **`kit_version` stayed `"0.9.9"`.** `templates/iconix.config.yaml` carries a fixed `kit_version: "0.9.9"`, so every fresh install claimed 0.9.9 and `/iconix-upgrade` would treat a current project as old. Both installers now stamp a freshly created config with the kit's version (top `CHANGELOG.md` entry). An existing config is still never touched (v1.0.104); with `--force` / `-Force` the installer now says to run `/iconix-upgrade`, which adds new config sections and updates `kit_version`. README "Updating the kit" says the same. `/iconix-upgrade` command text: supported range is "v0.9.0 and later" (was "v0.9.x").
- **Helper bytecode got committed.** Running the `.claude/scripts/` helpers writes `.claude/scripts/__pycache__/`, and the kit never ignored it. Both installers now add `.claude/scripts/__pycache__/` to the project's `.gitignore` (created if absent, added once).
- Both smoke tests assert the stamped `kit_version` equals the top CHANGELOG version and that `.gitignore` has the entry.

### ICONIX audit
- Installer and command text only; considered and skipped. No coverage status change.

## [1.0.107] — 2026-12-21

### Changed
- **Class IDs are named, not numbered: `<PREFIX>-CLS-<ClassName>`.** The docs (`CLAUDE.md`, README, `iconix-traceability.md` chain line, traceability-matrix template "CLS names", sequence template `PREFIX-CLS-ControllerName`) already used the class-model name, but `scripts/_common.py` `ID_RE` and `validate-traceability.sh` accepted only `CLS-\d+`, and the Traceability ID pattern line listed CLS among the numbered types. The M3 trial hit this when the user chose `BS-CLS-<Name>`. Now:
  - `_common.py`: `ID_RE` covers the numbered types only; new `NUMBERED_TYPES` and `CLS_RE`.
  - `ids.py next --type CLS` refuses with a clear message (a class is never allocated or registered).
  - `validate-traceability.sh`: matches `<PREFIX>-CLS-<ClassName>` and now checks the class is declared (`class` / `interface` / `enum` / `entity`) in `class-model/*.puml` instead of skipping CLS.
  - `iconix-traceability.md` ID pattern, `iconix-developer.md` SD annotation, README abbreviation table and `CLAUDE.md` ID section state the exception.
  - Two new tests.

### ICONIX audit
- Traceability chain REQ → UC → RB → SD → CLS → TC (✅): unchanged; the CLS link now has a real check in CI. The book identifies classes by their name in the class model and defines no numbering scheme; ID format is a kit convention, so the matrix was enough and the PDF was not opened. No coverage status change.

## [1.0.106] — 2026-12-21

### Fixed
Three smaller defects surfaced by the live M2→M3 trial.
- **CDR report name.** `agents/iconix-developer.md` (5 places) and `agents/iconix-reviewer.md` said `cdr-report.md`, while `templates/cdr-report-template.md` says one file per UC named `cdr-report-<PREFIX>-UC-XXX-<date>.md`. The agents now use the template's name.
- **`ids.py append` wrote below a trailing section.** It appended at end of file, so after Traceability added a `## Notes` section to `ids.registry.md` new rows landed under the notes. It now inserts right after the last row of the ledger table (header `| ID |`), and appends at the end only when no ledger header exists. Two new tests.
- **`feature-template.feature` was never installed.** The Tester and Migration agents use `templates/feature-template.feature` and README's Project layout lists it under `docs/iconix/templates/`, but neither installer copied it. Both installers now copy it; both smoke tests assert it.

### ICONIX audit
- Tooling and naming only; no ICONIX rule, gate or template structure changes. Considered and skipped. No coverage status change.

## [1.0.105] — 2026-12-21

### Fixed
- **Traceability kept one verdict per gate report.** In the M2→M3 trial, after a fix (B-1) and the user's wizard decisions, Traceability appended "Re-check", "Decisions recorded", "Updated verdict: READY" and a second dispositions table to the end of `M2-2026-12-20-r2.md`. The report's own `## Dispositions` table stayed `(none)` and its original "NOT READY" line remained, so `iconix-metrics` (one Recommendation per file) would misread the gate. `agents/iconix-traceability.md`: decisions replace the `(none)` row, one row per blocker/exception ID, editing nothing else; new `<gate id="one-verdict-per-report">` — a re-check after a fix or decisions is the next `-rN` report with its own Recommendation, never an appended verdict or section. Milestone-report template note matches. Follow-up to v1.0.99.

### ICONIX audit
- Milestone 1/2/3 (✅) and Ch11 #5 "Follow up review with action points" (✅): reinforced — each review outcome is one record, decisions are traceable rows. No coverage status change; matrix and state machine unchanged.

## [1.0.104] — 2026-12-21

### Fixed
Three defects surfaced by the live M2→M3 trial run.
- **Sequence diagrams: downstream handoff arrow is `-->>`, not `..>`.** `agents/iconix-developer.md` (Downstream consumers) and `templates/sequence-template.puml` (arrow legend, downstream example) prescribed `..>`, which is a PlantUML syntax error in a sequence diagram. The Developer's own `check_puml.py` self-check (v1.0.102) caught it in the trial SD. CI missed it because the template carries the arrow only in comments.
- **`check_puml.py` hung on Windows** when a diagram had a character outside the console code page (e.g. box-drawing characters in comments): `subprocess.run(text=True)` encoded the `-syntax` stdin as cp1252 and the writer thread failed. Both PlantUML calls now pass `encoding="utf-8", errors="replace"`. New test `test_subprocess_uses_utf8`.
- **`iconix-init --force` / `iconix-init.ps1 -Force` overwrote `iconix.config.yaml`**, contradicting README "Updating the kit" ("Your iconix.config.yaml and generated artifacts are never touched"). In the trial a kit refresh reset the project's containers to the template ones and M2 raised a blocker. An existing config is now always kept; `--force` refreshes agents, commands, scripts and templates only. Both smoke tests re-run the installer with `--force` and assert a marker line in the config survives.

### ICONIX audit
- Sequence-arrow change is PlantUML syntax only; the downstream-consumer rule (consumer lifeline at the right edge, dashed async message, no omission) is unchanged. Considered and skipped: no matrix row covers arrow notation. Installer and script fixes are tooling-only. No coverage status change.

## [1.0.103] — 2026-12-20

### Changed
- **Robustness layout: every loop-back arrow is written reversed.** The v1.0.102 live trial showed the Analyst reversing only arrows back to the actor; arrows looping back to a reused controller (`WriteReviewPage --> CheckLogin`), a redisplay controller (`RejectInput --> DisplayWrite`) or from an invoked UC (`LoginUC --> LoadBook`) stayed forward-written, pushed their targets to the far right and the Graphviz render hit the 4096 px cut-off. The LAYOUT block in `templates/robustness-template.puml` now covers any arrow back to an element met earlier (actor, page, reused controller, invoked UC), with two examples; the Analyst bullet says the same. Reversing those four arrows in the trial diagram brought the render from 4096 px (cut) to 3386 px (whole).

### ICONIX audit
- Ch5 #5 "Don't worry about the direction of the arrows" (✅): unaffected — same pairs, same arrowheads; presentation only. Follows the book's top-left to bottom-right reading convention (Ch6). No coverage status change; matrix and state machine unchanged.

## [1.0.102] — 2026-12-20

**RB arrow labels name UC steps; Analyst and Developer run `check_puml.py` before handoff.**

Follow-ups to v1.0.100 and v1.0.101. Long, sentence-length arrow labels made RBs too wide to read (the M2-trial RB was cropped at 4096 px), and a broken `.puml` was only caught at the M2/M3 gate by Traceability check 19.

- `templates/robustness-template.puml`: new LABELS rules. The arrow that starts a UC step carries the step number plus 2-4 words (`3: click Send`, `A1: not logged in`; a shared controller lists all, `B1/C1: length out of range`); other arrows have no label or at most 3 words; detail goes in a note; no method names. Numbers point back to UC steps, not call order.
- `agents/iconix-analyst.md`: one bullet for the label rule; workflow step 5 now runs `check_puml.py` on the RB and domain model and fixes errors before handoff; new PDR checklist item "PlantUML clean" (~6,327 tokens).
- `agents/iconix-developer.md`: CDR checklist item runs `check_puml.py` on the SD and class model; "not syntax-checked" goes into `cdr-report.md` when no renderer (~5,939 tokens).
- `examples/write-customer-review/06-BS-RB-001-…puml`: labels rewritten with step numbers (1-5, A1-A2, B1/C1, D1, E1); method-style labels `new(book, customer, text, rating)` and `enqueue(review)` replaced. The diagram now renders without the right edge cut off.
- `CLAUDE.md`: token table.

Verified: example renders with Graphviz, actor at the left, full width; `check_puml.py` syntax ok on template and example.

**ICONIX theory audit:** Ch5 #10 "Paste the use case text directly onto the robustness diagram" and Ch5 #1 "RB is an object picture of a UC" (✅): step numbers tie each arrow to the pasted UC text, which makes the book's "highlighter test" (Ch5 Exercise 5-3: diagram must cover every sentence) mechanical. Ch5 #3 "conceptual design, not detailed design" (✅): labels forbid method names, and the example drops two that broke this. Ch5 #2 (controllers become SD messages, ✅): numbers are UC steps, not call order. Ch6 #5 and Milestone 3 (✅): producing agents now self-check syntax before Traceability check 19. No coverage status change; matrix and state machine unchanged.

## [1.0.101] — 2026-12-20

**Robustness diagrams read left to right, top to bottom, starting from the actor.**

Rendered with Graphviz (the engine IDE previews and GitHub use), the example RB and the M2-trial RB both put the Customer actor in the middle or at the right. Cause: return arrows written forward (`ConfPage --> Cust`, `DisplayLengthErr --> WRPage`) form cycles that Graphviz breaks by pulling the actor rightwards.

- `templates/robustness-template.puml`: new LAYOUT block. Primary actor declared first and drawn at the far left; each arrow written with the element met earlier in the UC on the left; return arrows written reversed (`Actor <-- Page`); basic course first, alternate courses below. Template wiring follows it.
- `agents/iconix-analyst.md`: one bullet under the robustness principles pointing to the LAYOUT block (~6,140 tokens).
- `examples/write-customer-review/06-BS-RB-001-…puml`: four return arrows reversed; Customer now renders at the far left.
- `CLAUDE.md`: token table.

Verified: both files render with Graphviz (plantuml/plantuml container) with the actor at the left; `check_puml.py` reports syntax ok.

**ICONIX theory audit:** Ch5 #5 "Don't worry about the direction of the arrows" (✅): arrowheads and connected pairs are unchanged, only how an arrow is written; Analyst still validates the pair, not the arrowhead. The book's finished "Write Customer Review" RB (Ch6): "it's now possible to read the use case on the left of the diagram and walk your way through the diagram at the same time. (A common convention is to start the use case at the top-left of the diagram and finish at the bottom-right, although this is by no means essential.)" The kit now adopts that convention. No coverage status change; matrix and state machine unchanged.

## [1.0.100] — 2026-12-20

**New `check_puml.py` lets Traceability syntax-check a project's PlantUML at M2 / M3 (gap found checking the trial diagrams).**

- In the trial, Analyst and Traceability had no PlantUML renderer and checked `.puml` files by eye; the kit's `validate-plantuml` CI job covers only the kit repo's own diagrams. Rendering the three trial diagrams with `plantuml.jar` confirmed they were valid, but nothing in a project checked them.
- `scripts/check_puml.py` (stdlib, installed to `.claude/scripts/`): runs `-checkonly` per file via `--jar` / `$PLANTUML_JAR` (Java) or `plantuml` on PATH, and applies the CI content rule (at least one declaration or arrow). Default scope: `robustness/`, `sequence/`, `domain-model/`, `class-model/`, `use-case-packages/`. JSON out; exit 0 ok or no renderer, 1 errors, 2 bad path. On a syntax error it adds the failing line from `-syntax`. No renderer → `status: "unavailable"`, content check still runs.
- `scripts/tests/test_check_puml.py`: 8 tests (content rule, no renderer, empty diagram, renderer ok, syntax error, jar lookup, default folders, bad path). Suite: 105 passed locally on Python 3.14.
- `agents/iconix-traceability.md`: new check 19 "PlantUML well-formed" (M2: RB, domain model, packages; M3: SD, class model). Errors are blockers; "unavailable" is a report note "diagrams not syntax-checked".
- `templates/milestone-report-template.md`: M2 and M3 checklist rows for check 19.
- `.github/workflows/validate.yml`: both installer smoke tests assert `.claude/scripts/check_puml.py`.
- `README.md` (layout) and `CLAUDE.md` (deterministic-logic venue, token table) updated.
- Theory audit: matrix rows **Milestone 2 / 3** (✅, Traceability gates) and **Ch6 #5** (PDR: syntax rules for robustness analysis not violated ✅) — a diagram that does not parse cannot be checked against those rules, so this strengthens existing gates. No coverage status change; matrix and `iconix-state-machine.puml` unchanged. PDF not consulted.

## [1.0.99] — 2026-12-20

**Blocker decisions go into the gate report's `## Dispositions` table, not a separate file (gap found in the v1.0.97 trial).**

- In the trial, decisions on the M1 blockers were written to `milestone-reports/M2-entry-dispositions-2026-12-20.md`. That name matches `M2-*.md`, so Traceability's "passed M2 but no Implementation PR" check could read it as an M2 pass written before M2 was ready, and `iconix-metrics` (`M[1-3]-*.md`, Recommendation line) could miscount gate results.
- `templates/milestone-report-template.md`: new `## Dispositions` table (Date, Blocker, Decision, Decided by). Rows are appended after the report is written; the Recommendation line is never edited.
- `agents/iconix-traceability.md`: gate reports are the only files in `milestone-reports/`; a same-day re-run adds `-rN`; decisions on a report's blockers (waiver, deferral, accepted exception, closed) are appended to that report's `## Dispositions`, and the next gate report cites them.
- Theory audit: matrix rows **Milestone 1 / 2 / 3** (✅, Traceability gates) and **Ch11 #5** (follow up a review with action points ✅) — decisions on a gate's findings now stay in that gate's record. No coverage status change; matrix and `iconix-state-machine.puml` unchanged. PDF not consulted. README layout already lists `milestone-reports/` with `M<N>-<date>.md` files, so it is unchanged.

## [1.0.98] — 2026-12-20

**Traceability runs once per routing step between gates, scoped to the changed files (cost found in the v1.0.97 trial).**

- In the M2 trial the main session ran Traceability 14 times in one session, because `/iconix-next` said "After each agent finishes, invoke the iconix-traceability agent". It was the largest cost item.
- `agents/iconix-orchestrator.md`: new `trace-cadence` gate. Between gates, Traceability runs once per routing step, after all of that step's agents finish (parallel agents count as one step), scoped to the files the step changed. A broken link found there is fixed before the next routing step. Gate checks at M1, M2 and M3 are unchanged.
- `commands/iconix-next.md`: same rule in the dispatch text.
- `agents/iconix-traceability.md`: a between-gate run checks only the files named in the dispatch and the IDs they cite or are cited by; the full numbered checks run only at M1, M2 and M3.
- Theory audit: matrix rows **Milestone 1 / 2 / 3** (✅, `iconix-traceability.md` gates) and **Traceability chain REQ → UC → RB → SD → CLS → TC** (✅, validated at every gate) — gate checks are unchanged, so no status shift. The rule "if traceability is broken, freeze downstream work" still holds because the step check runs before the next routing step. Matrix and `iconix-state-machine.puml` unchanged. PDF not consulted.

## [1.0.97] — 2026-12-20

**`/iconix-next`: the main session acts as the Orchestrator instead of starting it as a sub-agent (gap found in the v1.0.96 trial).**

- In the trial the Orchestrator reported "no way to start other agents" and inspected files in Traceability's place. Cause: `/iconix-next` started `iconix-orchestrator` as a sub-agent, its `tools:` has no Agent tool, and a Claude Code sub-agent cannot start other sub-agents. Routing and gates held only because the main session happened to follow the plan.
- `commands/iconix-next.md`: the main session reads `.claude/agents/iconix-orchestrator.md` (or the global copy), follows it as its own instructions and starts each specialist with the Agent tool. It still produces no ICONIX artifact itself.
- `agents/iconix-orchestrator.md`: new `dispatch-venue` gate. Run as a sub-agent, it returns a dispatch plan and stops, and never does a specialist's work in its place.
- `README.md`: Command routing table, `/iconix-next` pipeline, AI agent patterns and Model assignments note the new venue (the main session's model applies under `/iconix-next`).
- `/iconix-migrate` was checked: its router already tells the user which sub-agent to run next, so it is unchanged.
- Theory audit: **Phase order** (Requirements → Analysis/PD → DD → Implementation ✅, Orchestrator phase detection) and **Ch7 mistake #2** (TA before user needs ✅, Orchestrator enforces PO → Analyst → Architect) — enforcement is now direct rather than relying on the main session copying a plan. No coverage status change; matrix unchanged. Pipeline states, transitions and gates are unchanged, so `iconix-state-machine.puml` is unchanged. PDF not consulted.

## [1.0.96] — 2026-12-20

**Orchestrator confirmation wizard accepts batch replies (cost found in the M2 trial).**

- `agents/iconix-orchestrator.md` `# Confirmation protocol`: Stage 1 now lists every item with its proposed value (or `(needs your answer)`). New replies `all yes`, `yes 1-5,8` and `N: <value>` lines settle several items in one turn; the wizard then presents the first open item or goes to Stage 3. A bare `yes` still covers only the current item, a batch reply never counts as `submit`, and nothing executes before `submit`. In the M2 trial the 15-item wizard needed one full Orchestrator turn per item.
- `commands/iconix-next.md`: Confirmation UX rule mentions the batch replies.
- Theory audit considered and skipped: the confirmation wizard is kit UX, not an ICONIX rule; no process-reference matrix row covers it. Pipeline order and gates are unchanged, so `iconix-state-machine.puml` is unchanged.

## [1.0.95] — 2026-12-19

**Analyst links the UC back to its robustness diagram (gap found re-running the trial on v1.0.94).**

- `agents/iconix-analyst.md`: new robustness step 9 sets the UC's `## Traceability` → `- **Robustness diagram:**` line to the RB's current ID and path, replacing the template placeholder, a `*-DRAFT-*` ID or an older RB ID. New PDR checklist item "UC back-link". `Edit` added to `tools:`. In the trial, Analyst created `BS-RB-001` correctly but the UC still pointed at `RB-DRAFT-001`.
- `agents/iconix-traceability.md`: RB path in the robustness-rules check now reads `<PREFIX>-RB-XXX-<slug>.puml`, matching the naming fixed in v1.0.94.
- Theory audit: **Ch13 #9 / #10** (link requirements to use cases; traceability through the model ✅) reinforced — the UC→RB link now points both ways once the RB exists. No coverage status change; matrix and `iconix-state-machine.puml` unchanged. PDF not consulted (matrix sufficient).

## [1.0.94] — 2026-12-19

**Fix gaps found by the live M2 trial run: producing agents now allocate their own IDs via `ids.py`; reserved UCs no longer block package checks; no ad-hoc report folders.**

- **ID allocation (trial finding 1).** Only Traceability was told how to allocate IDs, so in the M2 trial the Analyst and Architect wrote `RB-DRAFT-001` and `ADR-DRAFT-001` (borrowing the migration-only DRAFT convention) and `promote.py` cannot promote ADR drafts. Decision (option a): each producing agent allocates its own IDs through the single allocator.
  - New `<gate id="ids-own">` under `# Artifacts you produce` in `iconix-product-owner` (REQ/UC), `iconix-analyst` (RB), `iconix-architect` (ADR), `iconix-developer` (SD), `iconix-tester` (TC): run `ids.py next` + `ids.py append` before writing the file; never use `*-DRAFT-*` IDs outside migration; manual highest+1 fallback without `python3`.
  - `Bash` added to `tools:` of `iconix-product-owner`, `iconix-analyst`, `iconix-architect` (needed to run `ids.py`).
  - PO rule 12: a cited UC with no ID is now reserved directly with `ids.py` (RESERVED row); the `<PREFIX>-UC-TBD-<slug>` placeholder is only the no-`python3` fallback. Traceability's `# Placeholder UC IDs` gate stays as the safety net.
  - `iconix-traceability.md`: states that producing agents allocate via the script while Traceability owns the rules, the registry and checks 7–8.
  - `CLAUDE.md` ownership table: "ID assignment" → "ID allocation rules, `ids.registry.md`, ID validation, DRAFT promotion (each producing agent allocates its own IDs via `ids.py`)".
  - Artifact file names in these agents now carry the prefix, matching Traceability and `validate-traceability.sh`: `<PREFIX>-REQ-XXX.md`, `<PREFIX>-UC-XXX-<slug>.md`, `<PREFIX>-RB-XXX-<slug>.puml`, `<PREFIX>-SD-XXX-<slug>.puml`, `<PREFIX>-TC-XXX-<slug>.md`.
- **Reserved UCs on package diagrams (trial finding 2).** Traceability checks 11 (ghost UC) and 13 (dangling cross-package link) now share check 14's exception: a UC-ID listed RESERVED in `ids.registry.md` and marked `(downstream — not yet drafted)` is a note, not an M1 blocker. In the trial this was the only remaining M1 blocker (Login, BS-UC-002).
- **Report folders (trial finding 3).** Traceability created an undocumented `traceability-reports/` folder for a between-gate run. It now returns between-gate findings in its response and updates `orphan-report.md`, and creates no other report folder.
- `CLAUDE.md` token table refreshed (traceability ~5,738; largest other agent `iconix-tester` ~6,040).
- Methodology audit: Ch13 #10 (modeling tool with linkage and traceability between REQs and UCs — ✅) and Ch13 #9 (link requirements to use cases — ✅) are reinforced: every artifact now gets a registry ID when it is written, so no DRAFT IDs leak into greenfield gates. Ch3/Ch4 #6 (UC packages with one diagram per package — ✅): checks 11/13 keep their blocker role for real ghost/dangling UCs. Allocation venue (which agent runs `ids.py`) is not a book rule; the matrix resolves the rule question, so the PDF was not consulted. No coverage status shift; `iconix-process-reference.md` and `iconix-state-machine.puml` unchanged.

## [1.0.93] — 2026-12-19

**Follow-ups from the v1.0.92 backfill trial: intake Status scope and stale placeholder wording.**

- `agents/iconix-product-owner.md` intake checklist: the Status-Ready paragraph opened with "Each intake template has a `## Status` block", contradicting its own exemption for BRD and feature-request intakes. In the trial, Traceability flagged `03-feature-request.md` for a missing Status block. The paragraph now says only email and transcript intakes have one, and that a missing Status block on BRD / feature-request intakes is never a gap or blocker.
- `agents/iconix-traceability.md` `# Placeholder UC IDs` step 2: when replacing a placeholder, also drop "ID still to be assigned" wording on the same lines (keeping `(downstream — not yet drafted)`), and write registry notes by UC title, not placeholder. In the trial the IDs were replaced correctly but "UC ID and package to be assigned" and "Cited as BS-UC-TBD" were left behind.
- Methodology audit: same rows as v1.0.92 (Ch13 #9, #10 — ✅, reinforced); the intake Status block is a kit extension. No coverage status shift; `iconix-process-reference.md` and `iconix-state-machine.puml` unchanged.

## [1.0.92] — 2026-12-19

**Fix gaps found by a live M1 trial run on the Write Customer Review example (Claude 5 models): unresolved `<PREFIX>-UC-TBD` placeholders, missing transcript Status block, README file-name patterns, Orchestrator reading empty folders as missing.**

- **UC placeholders (trial blocker B5).** PO rule 12 requires explicit UC-IDs for cross-UC references, but the PO does not allocate IDs, so the trial UC cited `BS-UC-TBD` three times; Traceability then reserved BS-UC-002..004 in `ids.registry.md` and nobody replaced the placeholders.
  - `agents/iconix-product-owner.md` rule 12: a cited UC with no ID is written as `<PREFIX>-UC-TBD-<target-slug>` (one slug per target, never a bare `-UC-TBD`); the PO does not allocate it.
  - `agents/iconix-traceability.md`: new `# Placeholder UC IDs` gate — on every invocation, reserve (or reuse) an ID per placeholder slug via `ids.py`, append the RESERVED registry row and replace every occurrence. New validation check 18 (M1 blocker) for any placeholder left. `Edit` added to `tools:` for the in-place replacement.
- **Transcript Status block (trial blocker B1).** The PO's Status-Ready check covers email and transcript intakes, but `templates/intake-transcript-template.md` had no `## Status` block. Added one (same wording as the email template). `examples/write-customer-review/02-intake-transcript.example.md` gains a ticked `Ready` block and ticks its two already-confirmed gaps.
- **README Project layout:** artifact file names now match the agents and `validate-traceability.sh`: `<PREFIX>-REQ-XXX.md` (no slug), `<PREFIX>-RB-XXX-<slug>.puml`, `<PREFIX>-SD-XXX-<slug>.puml`, `<PREFIX>-TC-XXX-<slug>.md`.
- **Orchestrator:** routing heuristic added — judge phase state by artifact files, not folders (the installer creates every folder empty). The trial Orchestrator reported installed folders as missing.
- `CLAUDE.md` token table: traceability ~5,262 → ~5,496.
- Methodology audit: Ch13 #10 (modeling tool with linkage and traceability between REQs and UCs — ✅ via Traceability + `ids.registry.md`) and Ch13 #9 (link requirements to use cases — ✅) are reinforced: cross-UC references now always resolve to registry IDs before M1. Ch3/Ch4 #6 (UC packages, ✅) unaffected except that package diagrams get real IDs. The intake Status block is a kit extension with no book rule. No coverage status shifted, so `iconix-process-reference.md` is unchanged. `iconix-state-machine.puml` unchanged (no new state, transition or gate).

## [1.0.91] — 2026-12-19

**Move every agent to the Claude 5 generation of its tier: Opus 4.8 → Opus 5.5, Sonnet 4.6 → Sonnet 5.5, Haiku 4.5 → Haiku 5.5.**

- `agents/*.md` frontmatter `model:` (all 16 agents):
  - `claude-opus-4-8` → `claude-opus-5-5` (`iconix-migration-structural`, `iconix-migration-semantic`)
  - `claude-sonnet-4-6` → `claude-sonnet-5-5` (11 agents)
  - `claude-haiku-4-5-20251001` → `claude-haiku-5-5` (`iconix-traceability`, `iconix-git`, `iconix-metrics`)
- Tier assignment unchanged (analyst/architect stay on Sonnet). Per-token list prices drop at every tier: Opus $5/$25 → $4/$20, Sonnet $3/$15 → $2/$10, Haiku $1/$5 → $0.10/$0.50 (input/output per 1M tokens, Anthropic first-party API).
- `README.md` Model assignments table updated; the `README Model assignments sync` CI check passes locally.
- Behaviour note: agent prompts were written against 4.x models. The 5.x models may follow highly prescriptive instructions more literally; watch the first pipeline runs for over-literal output.
- Methodology audit: execution-venue change only (which model runs each agent). No ICONIX process rule, gate, artifact format or phase step modified; `iconix-process-reference.md` and `iconix-state-machine.puml` unchanged.

## [1.0.90] — 2026-12-19

**Raise the Python minimum for `.claude/scripts/` from 3.9 to 3.10; bump GitHub Actions to Node 24 versions. Fixes the `test-scripts (ubuntu-latest)` CI failure.**

- CI failure (run 50474030341): `ubuntu-latest` is now Ubuntu 26.04, and `actions/setup-python` has no Python 3.9 build for it ("The version '3.9' with architecture 'x64' was not found for Ubuntu 26.04"). Python 3.9 is end-of-life; 3.10 is the oldest version still built for 26.04.
- `.github/workflows/validate.yml`: `test-scripts` now pins `python-version: '3.10'`; `actions/checkout@v4` → `@v7` (5 places) and `actions/setup-python@v5` → `@v7`, which removes the Node.js 20 deprecation warnings.
- "Python 3.9+" → "Python 3.10+" in `README.md` (Required tooling), `CLAUDE.md` (Validation & Testing), `iconix-init` and `iconix-init.ps1` (preflight warning text), `scripts/_common.py` (docstring) and `BACKLOG.md` (SDK Hybrid entry). The installers still only check that Python is on PATH and only warn; agents still fall back to in-prompt logic without Python.
- Verified locally: `pytest scripts/tests/` passes on Python 3.14 (97 tests). Python 3.10 itself is exercised by CI only.
- Methodology audit: tooling-only change. No ICONIX process rule, gate or phase step modified.

## [1.0.89] — 2026-12-19

**CLAUDE.md: rewrite the Validation & Testing CI summary to match `validate.yml`.**

- Replaced the stale "The workflow does three things" list with the five real jobs: `validate-agents` (frontmatter lint, uniqueness, token budget, tool consistency, README model sync), `validate-plantuml`, `smoke-test-installer`, `smoke-test-installer-windows` and `test-scripts`.
- Added the reminder that a new installer-copied file needs an assertion in both smoke tests.
- Methodology audit: docs-only change. No ICONIX process rule, gate or phase step modified.

## [1.0.88] — 2026-12-19

**README.md: drop hard-coded agent/command counts from Philosophy.**

- Philosophy: "sixteen agents, fourteen commands, one pipeline" → "one agent per role, one command per action, one pipeline". The counts went stale every time an agent or command was added (they read "ten agents, seven commands" until v1.0.86).
- Methodology audit: docs-only change. No ICONIX process rule, gate or phase step modified.

## [1.0.87] — 2026-12-19

**CI: add `README Model assignments sync` check so the README model table cannot drift from agent frontmatter again.**

- `.github/workflows/validate.yml` (job `validate-agents`): new step parses the `## Model assignments` table in `README.md` and compares it with every `agents/*.md` `model:` field. Fails when an agent has no `model:`, is missing from the table, is listed more than once, sits in a row whose model ID differs from its frontmatter, or when the table names an agent file that does not exist. Prints a per-agent table like the token-budget step.
- Motivation: the table was stale from v1.0.82 to v1.0.86 (analyst/architect had moved to Sonnet, Opus had moved to `claude-opus-4-8`) and no check caught it.
- `CLAUDE.md` (Validation & Testing) and `README.md` (Model assignments) now mention the check.
- Verified locally with Git Bash: passes on the current tree; fails as expected on a copy with a changed `model:`, an agent removed from the table and a non-existent agent added.
- Methodology audit: tooling-only change (CI). No ICONIX process rule, gate or phase step modified; `iconix-process-reference.md` and `iconix-state-machine.puml` unchanged.

## [1.0.86] — 2026-12-19

**README.md: fix stale agent/command counts and Model assignments table (docs-only).**

- Project layout: `commands/` count corrected from 13 to 14 (the tree already listed 14 files, including `iconix-promote.md`).
- `What's inside` tree: added the missing `commands/iconix-promote.md` entry.
- Philosophy: "ten agents, seven commands" corrected to "sixteen agents, fourteen commands".
- Model assignments: table now matches the `model:` frontmatter of all 16 agents. `iconix-analyst` and `iconix-architect` moved from Opus to Sonnet (their frontmatter has been `claude-sonnet-4-6` since v1.0.82). The Opus row now shows `claude-opus-4-8` instead of `claude-opus-4-7`, and the previously unlisted `iconix-docs` and `iconix-upgrade` were added to the Sonnet row. The closing note now says "two Opus agents" instead of four.
- Methodology audit: docs-only change. No ICONIX process rule, gate or phase step was modified; `iconix-process-reference.md` and `iconix-state-machine.puml` are unchanged.

## [1.0.85] — 2026-06-01

**Trim `iconix-migration-semantic.md` from ~11,355 to ~9,717 tokens — extract Phase 5d/6 lookup tables + [VERIFY] tier tables to on-demand reference files.**

- Created `docs/iconix/templates/migration-verify-tiers-reference.md`: [VERIFY] HIGH/MEDIUM/LOW severity tier tables (previously inline in semantic agent, read before any Phase 5–7 `[VERIFY]` marker).
- Created `docs/iconix/templates/migration-phase5d-reference.md`: Track V validator table, Track D guard-clause table + spec/calc grep patterns, Phase 5d Step 2 classification table + heuristics, Step 4 UC annotation match table, Phase 6 Step 1 test node patterns.
- `agents/iconix-migration-semantic.md`: replaced extracted blocks with `Read <file>` instructions at Phase 5d entry (both graph-assisted and code-walking modes) and at the [VERIFY] section. Saves ~6,548 chars / ~1,637 tokens; file now 38,869 chars ≈ 9,717 tokens (green, under 10K soft limit).
- `iconix-init.ps1` + `iconix-init`: added explicit `Copy-Item` / `cp` for both new reference files so they land in `docs/iconix/templates/` after install.
- `README.md`: added both reference files to the project layout tree (lines 94-95 and lines 251-254 sections).
- `CLAUDE.md`: updated agent token budget table (⚠️ → ✅), reference file list (+2 entries), and "next extract target" note.
- Methodology audit: tooling-only change — no ICONIX process rule, gate, or phase step modified; `iconix-process-reference.md` unchanged.

## [1.0.84] — 2026-06-01

**BACKLOG.md: mark SDK Hybrid Option B migration slice as Partially Done.**

- Updated "SDK Hybrid" entry status from *Proposed* to *Partially Done (v1.0.82/v1.0.83)*.
- Added "Delivered" section listing all 8 shipped scripts with status.
- Moved remaining roadmap (orchestrator router, validate.py) to "Deferred" section with honest rationale.
- Resolved open questions (installer, Python 3.9+ prereq).

## [1.0.83] — 2026-06-01

**CI bug fixes: Windows cross-drive path + PowerShell 5.1 installer regression (caught by PR #1 CI).**

- `scripts/migration_promoted.py`: `os.path.relpath(rb)` raises `ValueError` on Windows when
  pytest `tmp_path` is on `C:` but CWD is on `D:`. Fixed with `try/except ValueError` fallback
  to the raw path. 8 `test_migration_promoted` cases now pass on `windows-latest`.
- `iconix-init.ps1`: on Windows Server 2025, the project-scope seeding block was silently
  skipped when the scripts copy ForEach-Object pipeline ran before it — `iconix.config.yaml`
  and project folders were never created. The cross-drive ForEach-Object (source C:, dest D:)
  alters PS 5.1 provider state in a way that causes `if (-not \$Global)` to evaluate as
  false. Fixed by moving the scripts copy and python PATH check AFTER the seeding block, so
  `Get-Location` and `\$Global` are evaluated in clean PS provider state.

No methodology or agent changes. No token-budget impact.

## [1.0.82] — 2026-05-31

**SDK Hybrid (Option B) — migration-first slice: move deterministic migration logic into
`.claude/scripts/` Python helpers, invoked via the Bash tool with a trust-gate + fallback.**

Eight stdlib-only Python scripts (no `pip`, no PyYAML — config parsed with regex like the
installers) now own the mechanical, non-LLM parts of the migration pipeline. Agents call
them via the Bash tool, **trust the returned JSON**, and fall back to in-prompt logic /
an on-demand reference file only when `python3` is absent. Content generation (UC drafting,
RB synthesis, ADRs) stays entirely in the agents.

Scripts (`scripts/` in the kit → installed to `.claude/scripts/`):
- `_common.py` — shared config/prefix resolver (honors `ICONIX_CONFIG_PATH`), ID regex,
  checkpoint selector, JSON I/O, exit-code convention
- `checkpoint.py` — migration checkpoint read/write/update/validate. **Fixes the `max_uc`
  typing bug** (the Step 5 template wrote `"<N or null>"` as a quoted string; downstream
  `>= max_uc` compared against a string) and makes Case-E corruption deterministic
- `ids.py` — ID allocation (highest + 1 per type, never reuse; reads/writes
  `ids.registry.md`)
- `migration_params.py` — normalize `--scope/--max-uc/--entry-point` (NL detection stays
  in the prompt; only normalize + validate moves to Python)
- `router.py` — migration routing (checkpoint Cases A–E)
- `migration_preflight.py` — pre-flight idempotency detection (infra Steps 0–4); human
  decisions (greenfield STOP, DB continue/cancel) stay in the prompt
- `migration_promoted.py` — already-promoted entry-point scan (permanent RB boundary names)
- `promote.py` — DRAFT promotion: `[VERIFY]` gate (regex `\[VERIFY`, so `[VERIFY:HIGH]` /
  `[VERIFY — …]` are caught), ID assignment, rename, ID/cross-reference rewrite
  (full-token boundary so `UC-DRAFT-1` never corrupts `UC-DRAFT-10`), `Source-container:`
  preserved verbatim, registry append

**Honest token framing:** the confirmed steady-state saving is migration-side
(router ~1,150 + preflight ~990 + params ~150 ≈ **~2,290 tokens/run**) plus
~1,400/`/iconix-promote`. The backlog's larger headline figures (orchestrator router
~4,861, validate ~9,000) were optimistic and are **not** part of this slice — those scripts
(orchestrator routing, `validate.py` gates) are deferred. The primary win here is
**determinism + correctness**, not dramatic token relief.

**Fallback without bloat:** the verbose extracted logic moved to on-demand reference files
(`migration-preflight-fallback-reference.md`, `promote-fallback-reference.md`) rather than
being deleted or left inline, preserving both the static budget and a Windows safety net.
`iconix-migration-infra.md` drops ~8,992 → ~8,522 tokens (the human-decision bullets stay
inline by design); `iconix-migration-semantic.md` grows to ~11,355 (script-call block,
net of the removed scan prose) — a CI WARN under the 12K hard ceiling; Phase 5b UC-packaging
tables remain the documented next extract target.

Adversarial pre-commit review (multi-agent) surfaced and fixed 12 confirmed defects before
landing: greenfield detection no longer flags the migration's own promoted outputs on
incremental runs (HIGH); `checkpoint`/`router` classify non-object JSON, invalid UTF-8, and
BOM-prefixed files as corrupt/valid instead of crashing (BOM matters on Windows
PowerShell); `ids` scans the ID column consistently with `read_rows`; unknown `--field`
keys are rejected; `promote` keeps a `Source-container:` line even when the container name
contains "DRAFT"; `migration_promoted` ignores reused-page `<<from UC-XXX>>` stereotypes.
The same-day human-edit detection limitation is documented (the checkpoint records the run
*start*, so a full-timestamp compare would false-flag freshly generated drafts).

**Methodology audit considered and consciously skipped:** this is a tooling/execution-venue
change only — the ID format, `[VERIFY]` gate semantics, the 17 traceability checks, and the
REQ→UC→RB→SD→CLS→TC chain are preserved exactly (the scripts compute the same pass/fail the
prompts described), so no `docs/iconix/iconix-process-reference.md` row changes status and
`iconix-state-machine.puml` is unaffected (no new state/gate/transition). README, CLAUDE.md
token-budget table, and Project-layout were synced (the required surface sync).

Tests: `scripts/tests/` — 97 pytest cases, run on Linux + Windows in CI (pinned to Python
3.9, the documented minimum). `validate.py`-style gate enforcement is intentionally NOT
wired into CI for this slice.

- new: `scripts/{_common,checkpoint,ids,migration_params,router,migration_preflight,migration_promoted,promote}.py` + `scripts/tests/`
- new: `docs/iconix/templates/{migration-preflight-fallback,promote-fallback}-reference.md`, `templates/ids-registry-template.md`
- `agents/iconix-migration-infra.md` — Steps 0–4 + params + checkpoint call scripts; gates trust output
- `agents/iconix-migration.md` — routing calls `router.py` (Bash added to tools)
- `agents/iconix-migration-semantic.md` — Phase 5 already-promoted check calls `migration_promoted.py`; Phase 5d path typo fixed (`docs/use-cases/` → `use-cases/`)
- `agents/iconix-traceability.md` — ID allocation + promotion call `ids.py` / `promote.py` (Bash added to tools)
- `commands/iconix-promote.md` — body delegates to `promote.py`
- `iconix-init`, `iconix-init.ps1` — copy `.claude/scripts/` at all scopes + python preflight WARN
- `.github/workflows/validate.yml` — `test-scripts` pytest job (Linux + Windows) + installer smoke asserts
- `README.md`, `CLAUDE.md` — Project-layout, Python prerequisite, token-budget table + execution-venue note

## [1.0.81] — 2026-05-30

**migration: add Phase 0b — cross-container graph pre-scan for multi-repo + graph-assisted mode.**

Before Phase 1 code survey, structural agent now scans `graphify-out/graph.json` across all
containers with `path:` defined. Produces `migration/cross-container-semantic-map-<date>.md`
containing shared entities, integration points, and shared actors with EXTRACTED/INFERRED/AMBIGUOUS
confidence labels. Phase 1b reads the map to pre-confirm cross-container pairs instead of
deriving them from URL patterns. Semantic Phase 5 UC grouping prefers EXTRACTED integration
points from the map over URL-prefix heuristics.

Skipped automatically when: mode is code-walking, fewer than 2 containers have `path:`, or
fewer than 2 containers have `graphify-out/graph.json`. No new config keys required.

- `agents/iconix-migration-structural.md` — add Phase 0b; Phase 1b reads semantic map
- `agents/iconix-migration-semantic.md` — Phase 5 UC grouping reads semantic map when present

## [1.0.80] — 2026-05-30

**agents: update LLM model assignments — analyst/architect downgrade to Sonnet, migration structural/semantic upgrade to Opus 4.8.**

Reviewed all agents using Opus 4.7 against actual task complexity:
- `iconix-analyst` and `iconix-architect` downgraded to `claude-sonnet-4-6` — both rely
  on explicit classification tables and rule frameworks; Sonnet is sufficient.
- `iconix-migration-structural` and `iconix-migration-semantic` upgraded from
  `claude-opus-4-7` to `claude-opus-4-8` — structural requires genuine code-graph
  traversal and cross-container correlation; semantic produces UC narratives and
  multi-track business rule extraction where quality matters most.
- `iconix-reviewer` confirmed to remain on `claude-sonnet-4-6` — systematic checks
  do not benefit from Opus reasoning.

Net result: 2 fewer Opus calls per pipeline run, 2 agents on newest Opus.

- `agents/iconix-analyst.md` — `claude-opus-4-7` → `claude-sonnet-4-6`
- `agents/iconix-architect.md` — `claude-opus-4-7` → `claude-sonnet-4-6`
- `agents/iconix-migration-structural.md` — `claude-opus-4-7` → `claude-opus-4-8`
- `agents/iconix-migration-semantic.md` — `claude-opus-4-7` → `claude-opus-4-8`

## [1.0.79] — 2026-05-29

**BACKLOG.md: add SDK Hybrid Option B entry (Claude Code-compatible); fix 4 gaps.**

New backlog entry for Python-scripts approach keeping full Claude Code UX while
moving deterministic work to `.claude/scripts/`. Eight-commit roadmap: general
pipeline (router, validate, ids, checkpoint, promote) + migration-specific
(preflight, promoted-check, params normalizer).

Entry revised to fix 4 gaps: (1) validate.py savings corrected to ~9,000 tokens
per full pipeline run (3 gates × ~3,000), not per gate call; (2) token savings
split into greenfield (40–50%) vs migration (higher, ~2,290 additional per run);
(3) infra.md budget relief quantified (~1,140 tokens removed, ~8,992 → ~7,852);
(4) migration_params.py scope clarified — NL detection stays in prompt, Python
handles normalize + checkpoint write only. migration_promoted.py noted as shared
utility with promote.py.

- `BACKLOG.md` — new "SDK Hybrid — Python scripts for deterministic parts" entry

## [1.0.78] — 2026-05-29

**migration: add `--entry-point` parameter to target a specific entry point by name.**

Teams doing selective migration had no way to specify which UC to draft — `--max-uc 1`
always picked by confidence order (EXTRACTED first), not by user intent. The new
`--entry-point <name>` filter lets you name an exact entry point from
`survey-phase1-<date>.md` and draft only that UC, regardless of its confidence tier.

Two name formats accepted (case-insensitive): `<class.method>` (e.g.,
`OrderController.PlaceOrder`) and `<HTTP-method /path>` (e.g., `POST /orders`).
Multiple targets via comma-separation. Takes precedence over `--max-uc`. Hard STOP
with valid-names list if the name is not found in the survey; silent skip if already
promoted.

Implemented as a semantic-only filter — structural still surveys all entry points in
scope; only Phase 5 drafting is filtered. Consistent with how `--max-uc` works.

- `agents/iconix-migration-infra.md` — parameter table, acknowledgement block, behavior description, checkpoint field `entry_point_filter`
- `agents/iconix-migration-semantic.md` — entry-point filter block in Phase 5 (graph-assisted + code-walking)
- `BACKLOG.md` — entry marked Done (v1.0.78)

## [1.0.77] — 2026-05-17

**BACKLOG.md: add SDK-based architecture entry.**

New backlog entry documenting the case for rewriting iconix-kit on the Anthropic
Python SDK. Covers token savings (60–70% at scale from routing elimination, fresh
context per call, selective prompt loading, and prompt caching), hard enforcement
gains (programmatic gates vs. advisory prompts), and a lower-risk hybrid alternative
(Python for orchestration/validation, agents for content generation). Includes
trade-off analysis, 6-step hybrid roadmap, and rejected alternatives.

- `BACKLOG.md` — new "SDK-based architecture" entry

## [1.0.76] — 2026-05-16

**README: fix incorrect paths for migration reference files in project layout.**

`migration-schema-detection-reference.md` and `migration-stack-patterns-reference.md`
were listed under `templates/` in the source kit layout section, but they actually
live under `docs/iconix/templates/`. Removed the two entries from `templates/` and
added a `docs/iconix/templates/` section with the correct paths and descriptions.
The installed-files layout section was already correct — no change needed there.

- `README.md` — source kit layout section fixed

## [1.0.75] — 2026-05-16

**Orchestrator Case A: offer choice instead of hard-stop when migration DRAFTs are pending.**

Previously, if a user ran `/iconix-next` with unpromoted migration DRAFTs present
(Case A: migration complete, DRAFTs awaiting promotion), the orchestrator hard-stopped
with no way to proceed except promoting first. This blocked users who wanted to start
a new unrelated feature while leaving DRAFTs for later review.

Case A now prints two options and waits for user reply:
- **Option 1** (recommended): promote DRAFTs first via `/iconix-promote`, then re-run.
- **Option 2**: reply `"new feature"` to skip the check and route to the normal ICONIX
  pipeline immediately. Includes a warning that permanent IDs assigned to the new
  feature will be numbered before the promoted DRAFTs (non-sequential, but no data
  loss — `/iconix-promote` always uses `highest existing ID + 1`).

- `agents/iconix-orchestrator.md` — Case A block replaced

## [1.0.74] — 2026-05-16

**Migration semantic: fix batch-2 re-draft bug when using `--max-uc` batching.**

When a user ran migration with `--max-uc 10` for batch 1, promoted the DRAFTs, then
ran migration again for batch 2 (same scope), the semantic agent had no mechanism to
skip already-promoted entry points. Since `--max-uc` orders by confidence and takes
the top N, batch 2 would select the same top-10 entry points as batch 1 and re-draft
them — the user never advanced to entry points 11–20.

Root cause: Phase 5 max-uc cap logic had no "skip already-promoted" step. The
idempotency check in infra marks promoted artifacts but does not pass that information
to semantic.

Fix: added a "remove already-promoted entry points" step as the first bullet in the
max-uc cap block. Before ordering by confidence, semantic now reads
`robustness/<PREFIX>-RB-*.puml` (permanent files — no `DRAFT` in filename), extracts
the inbound boundary node name from each (the entry point covered by that promoted UC),
and removes matching entry points from the candidate list. Applies to both graph-assisted
and code-walking modes (code-walking Phase 5 references "same max-uc cap logic").

- `agents/iconix-migration-semantic.md` — Phase 5 max-uc cap: new first bullet

## [1.0.73] — 2026-05-16

**Controller-to-container classification heuristic added to Architect agent.**

Closes the gap in Decision rule 2 ("Controllers should map to services/components
already in the architecture") which stated the outcome but not the method. Changes:

- `agents/iconix-architect.md` — new `# Controller-to-container classification`
  section (inserted before `# ADR format`) with a four-row classification table
  keyed on what each RB Controller connects to (Inbound Boundary / Entity /
  Outbound Boundary combinations → Application Service / Domain / Web/API), direct
  mappings for Boundary and Entity stereotypes, four edge-case rules, and a
  step-by-step procedure for producing container-mapping rows from an RB.
- `templates/container-mapping-template.md` — new "Source RB nodes" column in the
  "Containers traversed" table; updated header note to reference the classification
  heuristic; updated example rows with realistic RB node names.
- `agents/iconix-analyst.md` — `Store` and `Provider` added to Outbound Boundary
  valid suffix list.
- `agents/iconix-architect.md` — same two suffixes added to the classification
  table's Outbound Boundary example list.
- `docs/iconix/templates/migration-stack-patterns-reference.md` — `*Store` added
  to the adapter-pattern suffix list (`*Provider` was already present there).

Token budget: `iconix-architect.md` ~5,686 tokens (under 10,000 soft ceiling).
Methodology audit: no ICONIX rule overridden — heuristic is additive guidance not
present in Rosenberg & Stephens; no process reference matrix update required.

## [1.0.72] — 2026-05-16

**DDD Strategic Design guidance added to Architect agent and package-map template.**

Implements the revised DDD backlog proposal (v1.0.71): no new agents, no new folders,
no config flag. Changes are confined to three files:

- `agents/iconix-architect.md` — new `# Bounded Context reasoning` section (three
  questions: linguistic test, autonomy test, invariant ownership test) inserted before
  `# Decision rules`; new PDR readiness checklist item requiring non-empty "Bounded
  Context reasoning" column in every internal package row.
- `templates/architecture-package-map-template.md` — new "Bounded Context reasoning"
  column added to the Package list table with example answers; new Quality check item.
- `docs/iconix/iconix-process-reference.md` — new "DDD Strategic Design guidance"
  section (additive, citing Evans 2003 not Rosenberg & Stephens) with ⚠️ coverage for
  linguistic/autonomy/invariant-ownership signals and 🚫 for DDD tactical patterns.

Token budget: `iconix-architect.md` ~4,938 tokens (well under 10,000 soft ceiling).

## [1.0.71] — 2026-05-16

**Backlog: DDD entry revised — narrow scope, reject full automation.**

Revised the DDD support backlog entry (added in v1.0.70) after assessing the practical
limits of full ICONIX+DDD integration. The original 8-commit plan (two new agents,
three modified agents, extended traceability chain) is moved to "Rejected alternatives"
with three documented reasons: DDD value lives in conversations not artifacts; pipeline
gates conflict with DDD's iterative discovery; complexity-to-audience mismatch. The
revised proposed solution is a focused 2-commit change: a Bounded Context reasoning
checklist added to `iconix-architect.md` and a new column in the package-map template.
No agent or code files changed.

## [1.0.70] — 2026-05-16

**Backlog: DDD (Domain-Driven Design) support entry added.**

Added a detailed backlog entry for DDD hybrid mode to `BACKLOG.md`. The entry
documents the three structural incompatibilities between ICONIX and DDD (domain model
role, absence of Bounded Context / Strategic Design, no DDD tactical patterns in the
traceability chain), proposes a four-layer solution (config flag, two new agents, three
modified agents), and lays out an 8-commit implementation roadmap with explicit gate
conditions, artifact templates, and process reference matrix impact. No code or agent
files changed.

## [1.0.69] — 2026-05-16

**Fix: CI step `Agent tool consistency check` aborting under `set -e`.**

The v1.0.68 implementation passed local testing but failed on the first CI run
([run 25959417113](https://github.com/nqthuan82/iconix-claude-kit/actions/runs/25959417113)).
Root cause: `grep -c` returns **exit code 1** when the match count is zero. Under
`set -e`, the very first agent with zero matches (alphabetically: `iconix-git.md`,
which legitimately has zero file-write signals) aborts the loop before any check
can run.

Local Git Bash testing during development used the loop *without* `set -e`, so
the divergence wasn't visible until the workflow ran on Ubuntu CI.

**Fix:** append `|| true` to every `grep -c` and `grep -oE | head -1` invocation
in the new step. `grep -c` still prints "0" to stdout when there are zero matches,
so the captured variable is correct; only the non-zero exit code is swallowed.

Re-tested locally with `set -e` enabled — all 16 agents pass with the same signal
counts as before. No semantic change; pure CI compatibility fix.

## [1.0.68] — 2026-05-16

**CI: per-agent dry-run consistency check (Tier 1, static analysis).**

Tier 1 of the "per-agent dry-run tests" idea floated during the design discussion
that produced BACKLOG.md (v1.0.67). Static-analysis tier — no LLM invocation, no
API cost, runs in ~1 second alongside the existing frontmatter / token-budget /
uniqueness checks.

**Bug class targeted:** tool-list vs body inconsistency. Two real bugs from
earlier this session both fell in this class:
- v1.0.58 — `iconix-reviewer` body said "Produce `reviews/REVIEW-*.md`" but
  the `tools:` field declared only `Read, Grep, Glob, Bash`. Every invocation
  would have failed at the first Write attempt. Caught by audit, not CI.
- v1.0.62 — same pattern in `iconix-metrics`: body wrote
  `metrics/snapshot-<today>.md` but `tools:` omitted `Write`. Also caught by
  audit, not CI.

This step would have failed both PRs at CI time before they merged.

**New step `Agent tool consistency check`** in
`.github/workflows/validate.yml` `validate-agents` job. For each `agents/*.md`:

1. Count file-writing action verbs paired with backticked paths ending in
   `.md` / `.puml` / `.json` / `.yaml` / `.sh`. Verbs covered: `Produce`,
   `Save`, `Create`, `Write`, `Refine`, `Append`, `Update`, `Aggregate`, `Emit`.
   Allows leading bullet markers (`-`, `*`) and bold (`**Create ...**`) for
   the orchestrator's phase9-cycle write pattern.

2. Detect the `# Artifacts you produce` / `# What you produce` / `# What you write`
   / `# Artifacts produced` section header.

3. Sum the two signals. If signal > 0 AND `tools:` field lacks BOTH `Write`
   AND `Edit`, the build fails with a pointer to past examples in CHANGELOG.

Tested locally against all 16 agents in current main: 0 failures. If either
v1.0.58 or v1.0.62 were reverted, the check would fire (Reviewer signal=3,
Metrics signal=2 — both well above the 0 threshold).

**Advisory check (warn, no fail):** descriptions containing version tags like
`v0.9.7+`. Frontmatter `description:` is a routing signal; version-tagged
descriptions age badly. None of the 16 agents currently has this issue
(cleaned in v1.0.61), so this is forward-only protection.

**CLAUDE.md updated:** new "Tool-list discipline" paragraph in the
`## Adding or Modifying Agents/Commands` section explains the gate, its
heuristic, and the two past bugs it would have caught. Future maintainers
adding or modifying agents will see the discipline requirement next to the
frontmatter rules.

**Token / cost impact:** zero — no LLM calls, no extra dependencies. The
check runs grep + shell arithmetic, completes in well under a second.

**Tier 2 (LLM stub invocation) remains in BACKLOG.md** territory — deferred
unless Tier 1 proves insufficient. Tier 1 closes the specific bug class that
has actually occurred twice.

## [1.0.67] — 2026-05-16

**Add `BACKLOG.md` — living doc for proposed enhancements; first entry: Lightweight mode.**

New top-level file `BACKLOG.md` captures enhancement proposals that have a design
sketch but aren't scheduled for implementation. Each entry carries enough context
(problem statement, design, trade-offs, mitigation, roadmap, open questions, rejected
alternatives) that a future session can pick it up without re-deriving the problem.

Status legend: Proposed / In design / In progress / Done / Rejected. Entries that
ship migrate from the backlog into a versioned CHANGELOG entry; rejected proposals
stay in BACKLOG.md with the rationale so they aren't re-proposed.

**First entry — Lightweight mode** (Proposed):
A parallel pipeline path for sub-day features (filter additions, copy changes, single
endpoints) where the full PO → Analyst → Architect → Developer → Tester chain has a
6:1 overhead ratio. Lightweight UCs skip diagram production but preserve traceability
data inline (`Class-touch:`, `NFRs:`, `Containers:`, `TCs:`) so impact/risk analysis
still works. Two CI sanity checks (Traceability validates declared class names exist;
Reviewer compares declared vs actually-modified classes at Phase 9.2) mitigate the
class-touch honesty risk that comes from declaring data rather than deriving it from
RB diagrams.

`README.md` Project layout updated to list BACKLOG.md at the top level.

No agent / template / methodology / CI changes — this commit only adds documentation.

## [1.0.66] — 2026-05-16

**Orchestrator: pre-flight check for unpromoted migration DRAFTs.**

Closes D4 from the cross-agent logic audit. After `iconix-migration-semantic`
finishes, users had to remember to run `/iconix-promote` before invoking
`/iconix-next` to convert DRAFT slugs (e.g., `UC-DRAFT-001`) into permanent
ICONIX IDs (e.g., `UC-017`). If they forgot and ran `/iconix-next` directly,
the orchestrator would route work as if DRAFTs were first-class artifacts —
but the Traceability chain expects permanent IDs and DRAFTs cannot pass
M1/M2/M3 gates properly. Result: silent confusion and gate-failure spam.

The previous nudge was a single text line in the `iconix-migration` router's
Case D output ("When DRAFTs are ready: run /iconix-promote"). Easy to miss.

**New: Orchestrator `# Pre-flight checks` section (before `# Phase order`)**

Runs before any routing decision. The first check (`Check 1 — Unpromoted
migration DRAFTs`) greps for DRAFT artifacts across all migration output
paths:
- `use-cases/UC-DRAFT-*.md`
- `robustness/RB-DRAFT-*.puml`
- `sequence/SD-DRAFT-*.puml`
- `domain-model/domain-model-DRAFT.puml`
- `class-model/class-model-DRAFT.puml` (greenfield-coexistence mode from v1.0.64)
  OR `class-model/class-model.puml` with a DRAFT stamp in its header (standard mode)
- `use-case-packages/*-DRAFT.puml`

If any are found, the orchestrator reads `migration/checkpoint-*.json` to
classify the situation:

- **Case A — migration complete, DRAFTs awaiting promotion**
  (`phases_completed` includes `"semantic"`): stop and tell the user to
  run `/iconix-promote all` or `/iconix-promote UC-DRAFT-<slug>`, then
  re-run `/iconix-next`.
- **Case B — migration mid-pipeline** (checkpoint missing or
  `phases_completed` does not include `"semantic"`): stop and tell the
  user to continue migration first via `iconix-migration` router.
- **Case C — no DRAFTs found**: proceed to normal Phase-order routing.

**No methodology surface changes.** ICONIX phase order, gate criteria,
and traceability chain unchanged. The fix is a guard on the orchestrator's
entry point — it can't route through invalid state, and the user gets a
specific command to run instead of a vague gate failure later.

**No changes to `iconix-migration` router or `iconix-promote` command** —
the Case D message in the router and the promotion command itself are
correct as-is. The orchestrator is the new safety net on the receiving
end of `/iconix-next`.

**Token impact:** orchestrator ~4,333 → ~4,860 tokens (still 51% under
the 10K soft ceiling). No other agent touched.

## [1.0.65] — 2026-05-16

**Orchestrator: docs-sync nudges in Phase 9.4 exit and REQ change flow.**

Closes D3 risk from the cross-agent logic audit. `iconix-docs` is the only
artifact-writing agent that the Orchestrator does not route to — public
docs (`docs/user-guide/`, `docs/dev-guide/`, `docs/api/`, `docs/ops/`) are
generated only when the user explicitly invokes `/iconix-docs`. The audit
flagged that nothing in the pipeline reminds the user to refresh these
docs after a UC text or design change, so they silently go stale.

**New: Phase 9.4 Step 6 — Docs sync check (non-blocking)**
Runs after Phase 9 Exit bookkeeping (Step 5), before the UC moves to
"Done". The Orchestrator greps `docs/user-guide/`, `docs/dev-guide/`,
`docs/api/`, and `docs/ops/` for the traceability footer pattern
`Generated from UC-XXX` (the footer `iconix-docs` writes per its
`# Rules` section). For each match, prints a non-blocking suggestion
naming the exact `/iconix-docs <type> UC-XXX` command to refresh. If
no pages reference the UC, the check is silent. Cannot block Phase 9 exit
— this is a follow-up the user decides.

**New: REQ change flow Step 9 — Docs sync check (non-blocking)**
Same check after the scoped M3 gate re-run completes, applied to every
UC in the change-impact (CI) report's blast radius. A REQ change typically
shifts UC text and post-conditions, so any existing user-facing page for
those UCs is likely stale. Same silent-skip semantics for UCs without
public docs.

**No `iconix-docs` agent changes** — the agent already accepts a UC-ID
scope (`/iconix-docs user UC-017`), and its `# Rules` already emit the
`Generated from UC-XXX` footer. The fix is purely Orchestrator-side: it
now points users at the existing capability at the right moment.

**No methodology surface changes.** Phase 9 sub-state semantics, REQ
change flow phase order, gate criteria, and the traceability chain are
all unchanged. ICONIX reference matrix (`docs/iconix/iconix-process-reference.md`)
doesn't need an update.

**Token impact:** orchestrator ~3,831 → ~4,333 tokens (still 60% under
the 10K soft ceiling). No other agent touched.

## [1.0.64] — 2026-05-16

**Migration: greenfield artifact collision guard (`--allow-greenfield` flag).**

Closes the D2 risk surfaced by the cross-agent logic audit. Migration is for
retrofitting ICONIX onto code with NO existing artifacts; without a guard, a
user who accidentally runs `/iconix-migrate` on a project that already has
greenfield UCs / RBs / SDs / class model would:

1. **Silently overwrite `class-model/class-model.puml`** — the only true
   filename collision between greenfield Developer output and migration
   structural output. Both write to the same canonical path.
2. **Pollute target folders** with a confusing mix of greenfield `UC-*.md`
   and migration `UC-DRAFT-*.md` (different filename patterns but
   coexistence in `use-cases/` confuses Analyst and Tester downstream).

**New: `iconix-migration-infra` Step 0 — Greenfield artifact collision check**
Runs before the existing idempotency check (Step 1). Detects any non-DRAFT
artifact in `use-cases/`, `robustness/`, `sequence/`, `use-case-packages/`,
plus the canonical `class-model/class-model.puml`. If found AND
`--allow-greenfield` not in `$ARGUMENTS`, prints the detected file list
and aborts with options for the user. Default behavior is safe-by-refuse.

**New: `--allow-greenfield` flag** (declared in `iconix-migration-infra`
and surfaced in the `iconix-migration` router's Case A guidance). When
passed:
- Migration proceeds despite greenfield detection.
- Checkpoint records `greenfield_coexistence: true` and the
  `greenfield_files` list.
- `iconix-migration-structural` Phase 2 (both graph-assisted and
  code-walking variants) reads the flag and writes to
  `class-model/class-model-DRAFT.puml` instead of overwriting the
  greenfield `class-model.puml`. The greenfield file becomes a read-only
  input.
- `domain-model`, `UC`, `RB`, `SD`, `use-case-packages` already use
  `-DRAFT` filename suffixes, so no further filename routing needed —
  they coexist with greenfield names cleanly under the flag.

**Files touched:**
- `agents/iconix-migration-infra.md` — new Step 0 section (~40 lines),
  `--allow-greenfield` row in the scope/run-parameters table, checkpoint
  schema gains `greenfield_coexistence` and `greenfield_files` fields.
- `agents/iconix-migration-structural.md` — Phase 2 (graph-assisted +
  code-walking) reads `greenfield_coexistence` and resolves the output
  filename; final output-structure block and structural-complete gate
  reflect both possible filenames.
- `agents/iconix-migration.md` — router Case A surfaces the new flag
  in the parameter list with a one-line description.

**No methodology surface changes** — this is a tooling guard. ICONIX
phase order, gate criteria, stereotype rules, and traceability chain are
all unchanged. Reference matrix (`docs/iconix/iconix-process-reference.md`)
doesn't need an update.

**Token impact:** migration-infra ~7.9K → ~8.7K, migration-structural
~8.0K → ~8.2K, router ~1.2K → ~1.2K. All under the 10K soft ceiling;
semantic remains the only WARN-tier agent at 10.65K.

## [1.0.63] — 2026-05-16

**Consistency: Plan mode block for 6 artifact-writing agents + orchestrator role wording.**

Follow-up to v1.0.62. The re-audit flagged that 6 agents have `Write` in their
tools list and write files in their body, but lack the `# Plan mode` section
that 8 other artifact-writing agents already have (analyst, architect, developer,
docs, migration-semantic, migration-structural, product-owner, tester).

Without the block, these agents would error out in plan mode (Write blocked by
harness) instead of emitting their content inline as a fenced code block — the
canonical fallback that v1.0.50 established as kit-wide convention.

**Agents that gained `# Plan mode`:**
- `iconix-reviewer` — writes `reviews/REVIEW-*.md` (had no plan-mode fallback since Write was added in v1.0.58)
- `iconix-metrics` — writes `metrics/snapshot-*.{md,json}` and `metrics/trend-*.md` (Write was added in v1.0.62; this completes the gap)
- `iconix-migration-infra` — writes `migration/checkpoint-*.json` and `migration/dependency-registry-*.md`
- `iconix-traceability` — writes orphan reports, traceability matrices, milestone-gate reports, change-impact reports, ID registry
- `iconix-upgrade` — writes `upgrades/upgrade-<from>-to-<to>-*.md`, modified `iconix.config.yaml`
- `iconix-orchestrator` — writes `phase9-cycles/UC-XXX-cycle.md`

The block is the canonical 8-line version copied verbatim from the kit's other
artifact-writing agents (no per-agent customization needed — the wording works
generically for any "the artifact you would have written").

**Orchestrator role wording fix:**
Line 9 said "You do not produce artifacts yourself — you dispatch." This was
accurate when written but became overstated when Phase 9 added the cycle log
(`phase9-cycles/UC-XXX-cycle.md`), which the orchestrator does create and
append to during Phase 9.1/9.2/9.4. Reworded to: "You do not produce ICONIX
artifacts (UCs, RBs, SDs, code, tests, ADRs) yourself — you dispatch. The only
file you write directly is `phase9-cycles/UC-XXX-cycle.md`, which is an
iteration journal, not a methodology artifact." This matches the existing
`# What you never do` list, which already correctly excludes the cycle log.

No methodology surface changes — Plan mode is a harness-fallback convention,
not an ICONIX rule. No pipeline / gate / agent label changes; state machine
unchanged.

## [1.0.62] — 2026-05-16

**Fix: `iconix-metrics` missing `Write` tool (runtime bug).**

Same class of bug as the `iconix-reviewer` Write tool gap fixed in v1.0.58.

`agents/iconix-metrics.md` line 5 declared `tools: Read, Grep, Glob, Bash` —
no `Write`. But the body requires the agent to produce three files on every
invocation:

- line 22: `metrics/snapshot-<YYYY-MM-DD>.md` (markdown snapshot)
- line 23: `metrics/snapshot-<YYYY-MM-DD>.json` (machine-readable snapshot)
- line 24: `metrics/trend-<YYYY-MM-DD>.md` (trend mode only)

And line 120 says explicitly: "Write the markdown to `metrics/snapshot-<today>.md`...
and the JSON to `metrics/snapshot-<today>.json`."

Without `Write` in the tools list, every `/iconix-metrics` invocation would
fail the first time the agent tried to produce a snapshot file. Fix: add
`Write` to the tools declaration. One-line change.

This is an isolated bug-fix commit (no other agent / config / methodology
changes) so it can be reverted cleanly if anything downstream depends on
the old declaration. The Plan-mode and orchestrator-wording consistency
items surfaced in the same re-audit will ship in a separate commit.

## [1.0.61] — 2026-05-15

**Frontmatter polish + iconix-docs structure normalization.**

Closes the remaining "quality" items from the v1.0.58 audit. No methodology or
behavior changes — purely frontmatter trimming and section-header consistency.

**Description rewrites** (frontmatter `description:` is a routing signal; shorter +
evergreen helps Claude pick the right agent faster):
- `iconix-migration`: 700 → 336 chars. Was 5 sentences mixing role, capabilities,
  Graphify caveat, and implementation detail. Now 3 short sentences focused on
  routing identity + dispatch targets.
- `iconix-upgrade`: 340 → 291 chars. Folded the read-only artifact list into a
  parenthetical inside the detect-and-report sentence; dropped the redundant
  "Use to" opener.
- `iconix-metrics`: dropped the trailing `v0.9.7+.` version tag. Frontmatter
  descriptions should be evergreen — agent versioning lives in CHANGELOG, not in
  the routing description that Claude reads on every dispatch.

**`iconix-docs.md` section normalization:**
- Renamed `# Translation rules` → `# Rules` to match the standard header used by
  6 other agents (git, metrics, migration-{infra,semantic,structural}, upgrade).
  Content unchanged — translation IS this agent's rule set, so the original name
  was just a less-discoverable synonym.
- Added `# Plan mode` block (8 lines, copy of the standard incantation used by
  analyst, architect, developer, tester, product-owner, and the migration
  sub-agents). The docs agent writes to `docs/user-guide/`, `docs/dev-guide/`,
  etc. — it needed the standard plan-mode fallback so a blocked Write surfaces
  inline content instead of an error.

Section order for `iconix-docs.md` is now: Role → Inputs → Documentation types →
Rules → Workflow → Plan mode → What you never do → Quality checks — matches the
canonical pattern across the kit.

## [1.0.60] — 2026-05-15

**Guardrails: CI token-budget check + in-session sync-reminder hook.**

Two complementary guardrails that close gaps surfaced by the v1.0.58 audit. Both are
self-policing — neither requires a maintainer to remember a rule.

**CI — Agent token budget step (`.github/workflows/validate.yml`):**
- Loops every `agents/*.md`, measures chars/4 as a portable token estimate.
- **Soft warn:** > 10,000 tokens — prints `WARN` next to the row but does not fail the
  build. Matches the CLAUDE.md soft ceiling.
- **Hard fail:** > 12,000 tokens — fails the job with a pointer to CLAUDE.md
  `## Agent token budget` for the extraction technique.
- Prints a full size table on every PR so reviewers see at a glance which agents are
  approaching the budget. Drift past the soft ceiling used to be invisible
  (`migration-structural` silently grew from 7.1K to 9.75K between v1.0.40 and v1.0.58);
  now any PR that bumps an agent past 10K shows the WARN inline.

**In-session — PostToolUse sync reminder (`.claude/settings.json` + `.claude/hooks/check-iconix-surface.sh`):**
- Project-scoped Claude Code hook (checked in; team-wide). Fires after every Write/Edit.
- Inspects `tool_input.file_path`; if the path touches the kit's user-facing surface
  (`agents/*.md`, `commands/*.md`, `templates/`, `iconix-init`, `iconix-init.ps1`,
  `iconix-state-machine.puml`), prints a stderr reminder pointing at the CLAUDE.md
  "Keeping README and state machine in sync" checklist.
- Handles both POSIX and Windows-backslash paths (normalises `\` → `/` before pattern
  matching).
- Always exits 0 — non-blocking. CI is the gate; the hook is a per-edit reminder.
- Uses bash (`shell: bash` in settings.json). On Windows the hook needs Git Bash on
  PATH; without it the hook silently no-ops, which is fine for a reminder.

**CLAUDE.md updated:**
- `## Agent token budget` section adds a note about the new CI enforcement.
- `## Keeping README and state machine in sync` section removes the "would be needed"
  language about a hook — the hook now exists and is described alongside the
  in-prompt rule.

## [1.0.59] — 2026-05-15

**Token budget: extract cross-stack patterns out of `iconix-migration-structural` (~1.7K tokens saved).**

Background: the audit in v1.0.58 surfaced that `iconix-migration-structural.md` had
grown from ~7,100 tokens (registered in CLAUDE.md) to ~9,750 tokens (37% drift),
approaching the 10K soft ceiling. This release applies the same extraction technique
v1.0.52 used on the semantic agent.

**New reference file `docs/iconix/templates/migration-stack-patterns-reference.md`:**
- **Block A** — Entry-point taxonomy (Phase 1, both modes): cross-stack pattern matrix
  for inbound HTTP / async / CLI across C# / Java / Python / Node.js / Go / Ruby; graph
  node-type strings; actor identification rules.
- **Block B** — Cross-container boundary correlation (Phase 1b): inbound boundary table
  per protocol (B.1), outbound call collection (B.2), match conditions and confidence
  tiers (B.3).
- **Block C** — Source-construct → PlantUML mapping (Phase 3 Step 3): the if/else,
  try/catch, loops, `Task.WhenAll`, fire-and-forget, polymorphic-dispatch mapping rows.
- **Block D** — Outbound boundary cross-stack patterns (Phase 4): universal signals,
  cross-stack illustration (Outbound HTTP / DB / message publisher / vendor SDK / file-blob
  across 6 stacks), Entity/Controller companion classifications, disambiguation rule
  (trust imports over class names).

**Changes to `iconix-migration-structural.md`:**
- Phase 1 (graph-assisted): inline cross-stack table → `Read Block A` pointer.
- Phase 1 (code-walking): inline framework-marker bullet list → `Read Block A` pointer
  (eliminates the duplicate-vs-graph-assisted maintenance burden).
- Phase 1b Steps 1–3: three inline tables → `Read Block B` pointer (Step 4 onward unchanged).
- Phase 3 Step 3: inline PlantUML mapping table → `Read Block C` pointer.
- Phase 4 Step 1: inline cross-stack illustration + Entity/Controller stack examples +
  disambiguation rule → `Read Block D` pointer. Three classification signals
  (inbound dispatch / outbound infra imports / pure data) and the [VERIFY] discipline
  remain inline — these are ICONIX methodology, not stack-specific detection.

**Methodology surface unchanged.** The extraction is pure relocation of stack-specific
detection aids. ICONIX rules (boundary/entity/controller stereotypes, noun-verb-noun,
mixed-responsibility check, alternate course discipline, traceability) all remain in
the agent body. Per CLAUDE.md `## Methodology-in-Config Split`: stack-specific patterns
were never supposed to live in the agent prompt anyway.

**File size:** `iconix-migration-structural.md` 39,048 → 32,107 chars (~9,750 → ~8,030 tokens).
Back under the 10K soft ceiling and below the v1.0.58 highest-risk flag.

**Installer + CI:**
- `iconix-init` and `iconix-init.ps1` now copy the new reference file to the project's
  `docs/iconix/templates/` (same pattern as the v1.0.47 schema-detection reference).
- `.github/workflows/validate.yml` Linux + Windows smoke tests now assert the new
  reference file is present after install.

**README + CLAUDE.md updates:**
- `README.md` `## Project layout` section adds the new reference file in both the
  installed-layout and templates-tree blocks.
- `CLAUDE.md` `## Agent token budget` table reflects new sizes; "Reference files
  extracted" section now lists both reference files and their consumers; the
  highest-risk flag drops away (no agent currently above 10K).

## [1.0.58] — 2026-05-15

**Agent prompt audit fixes — runtime bug, frontmatter completeness, dedupe, doc drift.**

Four targeted fixes surfaced by an audit of all 16 agent prompts:

1. **`iconix-reviewer` — added `Write` to tools (runtime bug).** The agent body
   instructs it to produce `reviews/REVIEW-<date>-<scope>.md` at four places
   (lines 75, 141, 161, 234), but the tools list omitted `Write`. Any review
   invocation would have failed at the first write attempt. `Write` now added.

2. **`iconix-docs` and `iconix-upgrade` — added `model:` field.** v1.0.53
   established 3-tier model assignment across all agent frontmatter; these two
   were missed. Both assigned to `claude-sonnet-4-6` (balanced tier: docs does
   prose transformation, upgrade does detection + diff computation — neither
   needs Opus reasoning, neither is purely mechanical).

3. **Deduped `# Honest limitations` section.** The block existed in both
   `iconix-migration.md` (router) and `iconix-migration-infra.md` (Phase 0
   sub-agent), violating the "Grep before writing" rule in CLAUDE.md
   `## Agent prompt discipline`. Router is the user's first contact with the
   migration pipeline, so the canonical copy stays there; infra now carries a
   single-line pointer back to the router. The router-side copy also picked up
   the bullet about traceability recovery that previously only lived in infra,
   so no information is lost.

4. **CLAUDE.md doc drift — counts and token budget table refreshed.**
   - `## What This Repo Is`: agent count 10 → 16, command count 7 → 14
     (actual counts from `agents/*.md` and `commands/*.md`).
   - `## Agent token budget`: numbers re-measured (chars/4). Highest-risk flag
     moved from `migration-semantic` (now ~10,650 tokens after v1.0.52's BDD
     table extract) to `migration-structural` (now ~9,750 tokens, grown 37%
     from its registered ~7,100 baseline and approaching the 10K soft ceiling).

No methodology surface changes; no template, command, or pipeline-order changes.
README.md agent/command counts were already correct (line 165 says "16 agent
definitions") — only CLAUDE.md was stale.

## [1.0.57] — 2026-05-15

**CI: Windows smoke test for PowerShell installer (`iconix-init.ps1`).**

Added `smoke-test-installer-windows` job to `.github/workflows/validate.yml` running on
`windows-latest` with `shell: powershell` (Windows PowerShell 5.1 — the shell Windows
users actually run, not PowerShell Core 7).

The job mirrors every check in the existing Linux `smoke-test-installer` job:
agent count (≥10), config patching (prefix + language), knowledge_graph defaults,
graphify integration, intake templates, migration sub-agents (v1.0.47+), schema detection
reference file, git integration files, concurrent_check/metrics/phase9/kit_version config
sections, all architect/developer/tester templates, use-case-packages folder.

Previously, a regression in `iconix-init.ps1` (e.g. missing a new agent in the copy list)
would pass CI silently and only surface when a Windows user reported the issue.

## [1.0.56] — 2026-05-15

**Feature: `[VERIFY]` severity tiers (HIGH / MEDIUM / LOW) in migration artifacts and handoff report.**

On large systems (15–20 containers), handoff reports can contain 200–400 `[VERIFY]` markers
all appearing at equal weight. Reviewers cannot identify what to resolve first.

**Semantic agent — `# [VERIFY] severity classification` section (new):**
Every `[VERIFY]` marker now carries a tier suffix: `[VERIFY:HIGH]`, `[VERIFY:MEDIUM]`, or `[VERIFY:LOW]`.
Classification rules applied throughout all phases:

- **HIGH** — blocks promotion; resolve before `/iconix-promote`: cross-container UC grouping (MEDIUM confidence), AMBIGUOUS graph edges, SQL-only state machine sequences, INFERRED Invariant/Transition-guard business rules, unknown actor identity, unclear try/catch alternate courses.
- **MEDIUM** — resolve before M1/M2 gate: specific-but-unconfirmed actor role names, try/catch alternate courses with plausible intent, INFERRED Precondition/Authorization/Workflow rules, ORM enum state machine sequences (order reliable, meaning needs PO sign-off).
- **LOW** — cosmetic; review last: FK-derived preconditions, stored procedure verb mappings, EXTRACTED attribute names, Track V validator rules, UC package cluster groupings.

**Semantic agent — Phase 7 instruction updated:**
Populate both `### [VERIFY] priority summary` and `### [VERIFY] breakdown by artifact group` tables with HIGH/MEDIUM/LOW counts per artifact group.

**`templates/handoff-report-template.md` updated:**
Replaced the single-count `### [VERIFY] item breakdown` table with:
- `### [VERIFY] priority summary` — cross-tab (tier × artifact group) showing total per tier at a glance
- `### [VERIFY] breakdown by artifact group` — per-artifact-group HIGH/MEDIUM/LOW columns

## [1.0.55] — 2026-05-15

**Fix: BDD generation in reverse-order workflow (application scope before DB scope).**

When a user runs `--scope ServiceA` first (producing UC-DRAFTs) and then runs `--scope DatabaseContainer` (producing domain-glossary.md), the semantic agent now correctly generates BDD for ServiceA's UC-DRAFTs during the DB container run — without requiring a third run.

Two targeted fixes in `iconix-migration-semantic.md`:

**1. Phase 5c Gate (Steps 4–6) — project-wide UC-DRAFT scan:**
Clarified that the gate scans ALL `use-cases/UC-DRAFT-*.md` project-wide (including those from previous scope runs), not just UC-DRAFTs produced in the current run. Added explicit database-container note: when schema sources exist but zero entry points are found in scope, the project-wide scan is the primary mechanism for finding UC-DRAFTs to generate BDD for. Added duplicate guard: skip UC-DRAFTs that already have a corresponding `BDD-DRAFT-*.feature` file.

**2. Phase 5c Step 4 — explicit scope:**
Added leading instruction: process ALL UC-DRAFTs that passed the gate (current run + previous runs); skip those already having BDD-DRAFT files.

**3. `semantic-complete` gate — condition 2 loosened:**
Zero UC-DRAFTs is now acceptable when the current scope is a database container (schema found, zero entry points). Previously this would fail the completion check even though it's expected behavior for a DB-scoped run.

Correct incremental workflows now supported in both orders:
```
Order 1 (recommended): --scope DB → glossary  →  --scope App → BDD via Case B
Order 2 (also works):  --scope App → UC-DRAFTs  →  --scope DB → glossary + BDD for App's UCs
```

## [1.0.54] — 2026-05-15

**Fix: Database container readiness warning for scoped runs.**

When running `--scope <AppContainer>` and database-like containers exist but no `domain-glossary.md` has been built yet, the migration infra agent now stops and warns the user before proceeding:

- Detects containers with SQL schema files and zero application entry points
- Warns that Phase 5c BDD generation will be silently skipped without a glossary
- Presents two options: cancel (run DB container first) or continue (get UC-DRAFTs now, BDD later)
- Waits for user reply before writing the checkpoint
- Skip condition: if `domain-glossary.md` already exists (DB run already done), warning is suppressed — Phase 5c Case B will fire and BDD will be generated normally

This prevents the "why didn't I get BDD?" confusion that occurs when a user runs an application container before the database container in a `.sqlproj` / SqlClient architecture.

## [1.0.53] — 2026-05-15

**Feature: `model:` field in all agent frontmatter — 3-tier model assignment.**

Pins each agent to the optimal Claude model so kit quality and cost are consistent regardless of the user's session model. Three tiers:

- **Opus (`claude-opus-4-7`)** — heavy reasoning / artifact generation from code: `iconix-analyst`, `iconix-architect`, `iconix-migration-structural`, `iconix-migration-semantic`
- **Sonnet (`claude-sonnet-4-6`)** — structured rules + good judgment: `iconix-orchestrator`, `iconix-developer`, `iconix-tester`, `iconix-product-owner`, `iconix-reviewer`, `iconix-migration`, `iconix-migration-infra`
- **Haiku (`claude-haiku-4-5-20251001`)** — pattern matching / counting / validation: `iconix-traceability`, `iconix-git`, `iconix-metrics`

Before this change, all agents ran on the user's session model — a user on a Haiku session for cost reasons would unknowingly run Analyst and Architect on Haiku, producing lower-quality design artifacts. Now the kit "just works" regardless of session model.

## [1.0.52] — 2026-05-15

**Fix: Phase 5c BDD generation with dedicated database containers and incremental scoped runs.**

Three targeted fixes for the case where SQL schema lives in a dedicated container (e.g. `Migrations`, `Database`) separate from application containers:

**1. Two-tier skip condition (semantic agent Phase 5c):**
The original single skip condition bypassed both Steps 1–3 (schema detection) AND Steps 4–6 (BDD generation) whenever the current scope had no schema sources — even when `domain-glossary.md` already existed from a previous run. Split into two independent tiers:
- Case A (no schema AND no existing glossary): skip Steps 1–3 and Steps 4–6; move to Phase 6.
- Case B (no schema BUT existing glossary): skip Steps 1–3 only; proceed to Step 4 gate so BDD-DRAFTs are generated from existing glossary + current run's UC-DRAFTs.

**2. domain-glossary.md append/merge mode (semantic agent Phase 5c Step 3):**
When `migration/domain-glossary.md` already exists (from a previous `--scope` run), merge new entities rather than overwrite. Existing entity content is preserved; new entities are appended; new attributes on existing entities are annotated `[VERIFY — updated by run <date>]`.

**3. Database container workflow guidance (infra agent `# Scope and run parameters`):**
Added explicit note: if SQL schema lives in a dedicated container, include it in an early `--scope` run to build the glossary first. Clarifies that the container name is irrelevant — detection is functional (schema files present, zero entry points).

This enables the correct incremental workflow:
```
Run 1: --scope Migrations   → domain-glossary.md produced; no UC-DRAFTs
Run 2: --scope OrderService → UC-DRAFTs produced; Phase 5c Case B fires;
                              BDD-DRAFTs generated from existing glossary
```

## [1.0.51] — 2026-05-15

**Feature: Migration scoped execution — `--scope` and `--max-uc` parameters.**

Large systems (500+ entry points) previously required a full single-run migration. Added two optional parameters for incremental, prioritized migration:

- **`--scope <ContainerName>`** — survey only entry points from the named container in Phase 1. Other containers are skipped this run. Combine with subsequent runs (`--scope PaymentService`, `--scope UserService`) to process containers incrementally.
- **`--max-uc N`** — cap UC-DRAFT production at N in Phase 5 (semantic), ordered by confidence (EXTRACTED first). Remaining entry points are listed at the end with a re-run suggestion.

**Cross-container UC handling:** `--scope` does not filter Phase 1b cross-container correlation. Phase 1b always loads all `migration/survey-phase1-*.md` files from previous runs to detect UCs spanning multiple containers. A UC-DRAFT created for OrderService in Run 1 will be proposed as an amendment (not duplicated) when PaymentService is scoped in Run 2 and the pairing is detected.

Files changed:
- `agents/iconix-migration-infra.md` — `# Scope and run parameters` section added; checkpoint template gains `max_uc` field; `scope` and `max_uc` populated from user message.
- `agents/iconix-migration-structural.md` — scope filter gate added after entry gate; Phase 1b Step 0 (both modes) gains explicit note: load all surveys regardless of scope.
- `agents/iconix-migration-semantic.md` — Phase 5 (both modes) gains max-uc cap logic with remaining-entry-points log.
- `agents/iconix-migration.md` (thin router) — Case A shows optional parameters and example.

## [1.0.50] — 2026-05-15

**Fix: Plan mode support for all artifact-writing agents.**

When Claude Code runs in plan mode, the Write tool is blocked pending user approval. Previously, all artifact-writing agents would stall silently at the first blocked Write call — producing no useful output. Added a `# Plan mode` section to 7 agents:

- `iconix-product-owner.md`
- `iconix-analyst.md`
- `iconix-architect.md`
- `iconix-developer.md`
- `iconix-tester.md`
- `iconix-migration-structural.md`
- `iconix-migration-semantic.md`

Each agent now: (1) detects a blocked Write as plan mode, (2) emits all artifact content inline as labeled fenced code blocks, (3) continues through all remaining artifacts without stopping, (4) tells the user to approve Write calls or exit plan mode to write to disk.

## [1.0.49] — 2026-05-15

**Fix: Migration survey file self-choking — `survey-phase3-<date>.md` compact hand-off.**

`migration/survey-phase1-<date>.md` accumulates the full Phase 1 output (raw entry-point inventory, graph stats, per-container stack override YAML, cross-container correlation). On large systems (20 containers × 50 entry points) this file can reach 50,000+ words. `iconix-migration-semantic` was reading the full file at Phase 5 (cross-container correlation) and Phase 6 Step 0 (amendment proposals) — each read consuming unnecessary context budget.

Fix: structural agent now produces a second, compact file **`migration/survey-phase3-<date>.md`** (new Phase 4c step) containing only what semantic needs:
- **Run metadata** — mode, container count, entry point total, SD/RB-DRAFT counts
- **`## Cross-container boundary correlation`** — copied from `survey-phase1`; semantic reads this at Phase 5 to group multi-container entry points into single UC-DRAFTs
- **`## Amendment proposals (incremental run)`** — copied from `survey-phase1`; semantic reads this at Phase 6 Step 0 to sync amended UC-DRAFTs
- **Sequence diagram index** — one row per SD-DRAFT (filename, entry point, type)

Raw entry-point inventory, graph stats, and per-container YAML remain in `survey-phase1-<date>.md` only.

Files changed:
- `agents/iconix-migration-structural.md` — Phase 4c section added; completion gate adds verification item 3 (`survey-phase3` exists); output structure updated.
- `agents/iconix-migration-semantic.md` — entry gate reads `survey-phase3` after checkpoint; Phase 5 (both modes) and Phase 6 Step 0 (both modes) reference `survey-phase3` instead of `survey-phase1`.
- `agents/iconix-migration.md` (thin router) — Case B "Writes" and Case C "Reads" updated.

## [1.0.48] — 2026-05-15

**Fix: State machine — migration flow added as retrofit entry point.**

`iconix-state-machine.puml` updated to show migration as a first-class entry path alongside the greenfield flow, bug flow, and REQ change flow:

- New `<<migration>>` stereotype (lavender `#D7BDE2`) distinguishes migration from agent (blue), gate (yellow), bug (red), and change (green) states.
- `Idle → MigrationFlow` transition: "existing codebase (retrofit migration)".
- `MigrationFlow` state shows the 3-sub-agent sequence (`infra → structural → semantic`) and lists produced artifacts (UC-DRAFTs, class model, RB-DRAFTs, sequence diagrams, domain model, business-rules.md, handoff report).
- `MigrationFlow → M1Gate` transition: "DRAFTs promoted — handoff reviewed; REQs seeded (re-enters pipeline at M1)".
- Note block documents both entry commands (`/iconix-migration` thin router and individual sub-agents).

Migration was absent from the diagram despite being added in v1.0.0. The split in v1.0.47 (3 sub-agents) made this gap visible: the diagram had Bug flow and REQ Change flow as retrofit entry points but no equivalent for the migration path.

## [1.0.47] — 2026-05-15

**Feature: Migration agent split into 3 phase-based sub-agents with checkpoint protocol and prompt optimization.**

The monolithic `iconix-migration.md` (32,515 tokens) has been split into three phase-based sub-agents to solve context window exhaustion on large systems (50+ entry points, 20+ containers):

- **`agents/iconix-migration-infra.md`** (~10K tokens) — pre-flight checks: mode detection, per-container graph resolution, multi-repo source resolution, pre-run idempotency check, dependency source reconnaissance (Step 0b), cross-container boundary correlation (Phase 1b). Writes `migration/checkpoint-<date>.json` and `migration/dependency-registry-<date>.md`.
- **`agents/iconix-migration-structural.md`** (~7K tokens) — structural phases: code survey (Phase 0/1), class model (Phase 2), sequence diagrams (Phase 3), robustness diagrams (Phase 4), domain model (Phase 4b). Both graph-assisted and code-walking modes. Writes `migration/survey-phase1-<date>.md`.
- **`agents/iconix-migration-semantic.md`** (~8K tokens) — semantic phases: use case drafts (Phase 5), UC packages (Phase 5b), BDD scenarios (Phase 5c), business rules (Phase 5d), test coverage map (Phase 6), handoff report (Phase 7). Both modes.
- **`agents/iconix-migration.md`** — reduced to a thin router (~300 tokens): reads checkpoint and tells the user which sub-agent to invoke next.
- **`docs/iconix/templates/migration-schema-detection-reference.md`** — Phase 5c B1–B5 language-detection tables and Track C signals extracted from the semantic agent to an on-demand reference file. Reduces semantic agent token cost by ~6K tokens; loaded by semantic agent at Phase 5c Step 1 only.

Prompt optimizations implemented simultaneously:
- **Technique 1** (reference file): Phase 5c lookup tables → `migration-schema-detection-reference.md`
- **Technique 2** (XML gates): all pre-phase and completion gates wrapped in `<gate id="..." mandatory="true">` blocks for reliable instruction following across long contexts
- **Techniques 3+4** (prompt caching + extended thinking): documented as `# Future optimization` notes in each sub-agent's frontmatter — implement when Claude Code exposes `cache_control` and `thinking:` frontmatter

Checkpoint protocol: `migration/checkpoint-<date>.json` tracks `phases_completed` with 3-case fallback (valid → proceed, missing → re-run infra, corrupt → report path). Sub-agents verify the checkpoint before doing any work.

**Scalability gate** added to structural Phase 3: caps paths per entry point at 20 when `entry_point_count > 50` to prevent `all_simple_paths` timeout on large systems.

Installer (`iconix-init`, `iconix-init.ps1`) updated to copy the reference file. CI smoke test updated to assert all 4 new/changed files exist. README updated: agent count 13→16.

## [1.0.46] — 2026-05-14

**Feature: CI validator — BR-NNN citation integrity (Traceability check #17).**

`templates/git-integration/generic/validate-traceability.sh` extended with a new check:

- **Check 5 (header) / Check 5 (code):** when `docs/business-rules.md` exists, scan every
  changed ADR file (`adrs/*.md`) for `BR-NNN` patterns and verify each cited ID appears as
  an entry in `docs/business-rules.md`. Emits `BROKEN_BR_CITE: <adr-file> cites <BR-NNN>
  but no matching entry found` to stderr; increments the violation counter (M2 blocker).
  Skipped silently when `docs/business-rules.md` is absent (non-migration projects or
  projects that haven't authored business rules yet).
- In `--full-scan` mode: scans all tracked `adrs/*.md` (not just PR-changed files).
- Also fixes internal numbering mismatch: container-mapping check comment label was
  "Check 3" in the code body but "Check 4" in the header — corrected to "Check 4" throughout.

`agents/iconix-traceability.md` CI counterpart note updated: removed the now-stale
"does not validate BR-NNN citations" caveat; replaced with accurate description of Check 5.

## [1.0.45] — 2026-05-14

**Feature: `iconix-upgrade` — migration awareness for `migration/business-rules.md` → `docs/business-rules.md`.**

Projects that ran the migration agent before v1.0.44 will have `business-rules.md` at the old
`migration/` path; all agents now look for it at `docs/business-rules.md`. The upgrade agent
handles the transition automatically:

- **Step 1b heuristic table**: new row — `docs/business-rules.md` at canonical path → ≥ v1.0.44.
  Absence of the canonical file while `migration/business-rules.md` exists → predates v1.0.44.
- **Layer C auto-copy**: when target ≥ 1.0.44 AND `migration/business-rules.md` exists AND
  `docs/business-rules.md` does not yet exist → copy to canonical path (additive, idempotent;
  original left intact). Logged in the upgrade report.
- **Layer D check #9**: detects stale-path state and flags severity:
  - MEDIUM — old path only (auto-copied by Layer C; verify + delete `migration/` copy).
  - LOW — both paths exist (old is stale; delete `migration/business-rules.md`).
  - Both cases scan `adrs/*.md` for literal `migration/business-rules.md` path citations and
    flag any found as stale citations needing manual update.

## [1.0.44] — 2026-05-14

**Refactor: `docs/business-rules.md` canonical path + greenfield PO authoring + new template.**

Unifies the business rules file location (`docs/business-rules.md`) across all agents and templates,
matching the pattern of `docs/architecture/system-architecture.md` and `docs/nfr-catalog.md`.
Adds PO-authored business rules for greenfield projects and a new scaffold template.

Changes across 11 files:

1. **`templates/business-rules-template.md`** — NEW. Scaffold for both modes:
   - Greenfield (PO-authored): all 7 categories with DEFINED provenance, usage guidance.
   - Migration (Phase 5d extracted): EXTRACTED / INFERRED [VERIFY] provenance reminder.
   - Save path: `docs/business-rules.md`.

2. **`agents/iconix-product-owner.md`** — new `# Business rules authoring` section:
   when to produce `docs/business-rules.md` (greenfield), DEFINED provenance, format
   conventions, incremental update guidance. M1 checklist: `docs/business-rules.md` exists.

3. **Path refactor — `migration/business-rules.md` → `docs/business-rules.md`** in:
   - `agents/iconix-architect.md` — inputs + section title ("migration mode only" removed)
   - `agents/iconix-tester.md` — inputs + section title updated
   - `agents/iconix-traceability.md` — chain diagram, check #17, matrix population guide
   - `agents/iconix-migration.md` — Phase 5d output path
   - `commands/iconix-status.md` — section 2b title and path
   - `templates/handoff-report-template.md` — artifact inventory row
   - `templates/traceability-matrix-template.md` — business rules coverage section
   - `templates/milestone-report-template.md` — ADR health line
   - `templates/iconix.config.yaml` — `business_rules:` comment

4. **Installers** — `iconix-init` (bash) and `iconix-init.ps1` (PowerShell): copy
   `business-rules-template.md` to `docs/iconix/templates/`.

5. **`README.md`** — template listings + project layout updated.

## [1.0.43] — 2026-05-14

**Feature: `/iconix-status` — `[VERIFY]` total row in artifact inventory.**

`commands/iconix-status.md`: new `[VERIFY]` row added to the artifact inventory table,
directly after the BR row. Shows total `[VERIFY]` marker count across all DRAFT files
(UC-DRAFTs, RB-DRAFTs, domain-glossary.md, BDD-DRAFTs, business-rules.md) with the
highest-count file called out in the Orphans/gaps column. Row omitted when no DRAFT files
exist. Read-only — no files written.

## [1.0.42] — 2026-05-14

**Feature: Migration handoff report — auto-count `[VERIFY]` items per artifact group.**

The Confidence summary section of the handoff report now includes a `### [VERIFY] item breakdown`
table showing how many `[VERIFY]` markers exist in each artifact group. Two changes:

1. **`templates/handoff-report-template.md`** — new `### [VERIFY] item breakdown` sub-section
   added inside `## Confidence summary`:
   - Table rows: UC-DRAFTs, RB-DRAFTs, domain glossary, BDD-DRAFTs (omitted when not
     generated), business rules (omitted when Phase 5d skipped), Total.
   - Note: zero `[VERIFY]` on a DRAFT means high agent confidence, not correctness —
     human review still required.
2. **`agents/iconix-migration.md` Phase 7 (graph-assisted)** — Confidence summary bullet
   extended: count literal `[VERIFY]` occurrences across the matching file globs for each
   artifact group; omit rows for skipped groups; sum to Total.

Manual Phase 7 inherits automatically via "Same template and sections as graph-assisted Phase 7."

## [1.0.41] — 2026-05-14

**Feature: `/iconix-status` — BR-NNN stats (migration mode, read-only).**

`commands/iconix-status.md` extended with three additions. No files are written — status
remains a read-only conversation report.

1. **Section 1 — Artifact inventory**: new `BR` row showing EXTRACTED/INFERRED counts and
   broken ADR citation count. Row is omitted when `migration/business-rules.md` is absent.
2. **New section 2b — Business rules coverage** (between NFR coverage and test coverage):
   - Total rules with EXTRACTED / INFERRED / AMBIGUOUS split.
   - ⚠ Investigate categories (Invariant / Authorization / Transition guard / Workflow /
     Calculation) with no covering ADR — lists BR-IDs as ADR candidates for Architect.
   - Broken ADR citations (Traceability check #17): scans `adrs/*.md` Context sections for
     `BR-\d+` patterns and verifies each against `business-rules.md` — lists broken pairs.
   - Unlinked rules: BR-IDs that no UC file references in `## Business rules cross-reference`.
   - Section skipped entirely when `migration/business-rules.md` is absent.
3. **Section 5 — Milestone readiness**: BR-NNN check #17 added to M2 blocker list with
   per-broken-citation detail.

## [1.0.40] — 2026-05-14

**Feature: Traceability matrix — BR-NNN column + Phase 5d rule IDs.**

Closes the gap that BR-NNN IDs were referenced in check #17, trigger scan, and ADR Context
but never actually assigned during Phase 5d extraction. Seven changes across six files:

1. **`agents/iconix-migration.md` Phase 5d Step 3** — rules now carry sequential `BR-NNN`
   IDs (BR-001, BR-002 …) assigned as they are written. ID counter is sequential across all
   categories; IDs are stable across incremental runs. Format change:
   `- <description>` → `- **BR-NNN** | <description>`.
2. **`agents/iconix-migration.md` Phase 5d Step 4** — UC annotation updated:
   - Preconditions use `[BR-NNN]` (exact ID) instead of generic `[BR]`.
   - `## Business rules cross-reference` table gains a `BR-ID` column so Traceability can
     scan UC files and collect which BR-IDs are linked to each UC.
3. **`templates/traceability-matrix-template.md`** — new template. UC-centric table with
   columns: UC-ID, Title, REQ-IDs, RB-ID, SD-IDs, CLS names, TC-IDs, ADR-IDs, NFR-IDs,
   BR-NNN (migration mode only — omit when no business rules). Includes:
   - Population guide (how to derive each column from artifact files)
   - Chain integrity summary table
   - `## Business rules coverage` section: BR-ID → Linked UCs + Linked ADRs; flags unlinked
     rules and uncovered ⚠ Investigate category rules (no ADR).
4. **`agents/iconix-traceability.md`** — two additions:
   - Artifacts section: reference `templates/traceability-matrix-template.md`.
   - New `# Traceability matrix population` section: per-column derivation guide including
     BR-NNN column; business rules coverage population steps (unlinked + uncovered flag).
5. **`templates/milestone-report-template.md`** — two additions:
   - ADR health line: `with no upstream REQ/NFR/UC/BR ref` + `broken BR-NNN citations: <n>`.
   - M2-only check: BR-NNN citation integrity (Traceability check #17) as M2 blocker.
6. **`README.md`** — `traceability-matrix-template.md` added to both template listings.
7. **`iconix-init.ps1` + `iconix-init`** — installer copies new template to
   `docs/iconix/templates/`.

## [1.0.39] — 2026-05-14

**Feature: Traceability agent — BR-NNN citation validation (migration mode).**

The Traceability agent now validates that business rule IDs cited in ADR Context sections
resolve to actual entries in `migration/business-rules.md`. Three additions to
`agents/iconix-traceability.md`:

1. **Traceability chain diagram** — `BR-NNN` added as a second upstream source into
   `ADR-XXX / container-mapping`, alongside `NFR-XXX`:
   ```
   ADR-XXX / container-mapping
       ↑         ↑
    NFR-XXX    BR-NNN  (from migration/business-rules.md — migration mode only)
   ```
2. **Validation check #17 — BR-NNN citation integrity** (M2 check, migration mode only):
   - Scans every `adrs/<PREFIX>-ADR-XXX-*.md` for `BR-\d+` patterns in `## Context`.
   - **Broken citation:** BR-NNN cited but not found in `business-rules.md` →
     **ADR citation drift** (M2 blocker).
   - **Missing source:** BR-NNN cited but `business-rules.md` absent →
     **missing business rules source** (M2 blocker — run Migration Phase 5d first).
   - When `business-rules.md` absent and no ADR cites BR-NNN: skip silently.
3. **CI counterpart note** — clarified that the shell script does NOT validate BR-NNN
   citations (business rule IDs are markdown entries, not standalone artifact files);
   check #17 is the Traceability agent's exclusive responsibility.

## [1.0.38] — 2026-05-14

**Feature: Migration handoff report — Phase 5d business rules trigger scan section.**

The Migration agent's handoff report now includes a pre-computed business rules trigger scan
so the human reviewer can anticipate which rules are likely to require Architect ADRs before
handing off to M2. Three changes:

1. **`templates/handoff-report-template.md`** — new `## Phase 5d — Business rules trigger scan`
   section (inserted between Phase 5c and "Requires human input"):
   - One row per rule: Rule ID, Category, one-line summary, Provenance, ADR signal
     (⚠ Investigate = Invariant/Authorization/Transition guard/Workflow/Calculation;
     ✓ No ADR likely = Precondition/Postcondition).
   - Summary block: total rule count, EXTRACTED vs INFERRED split, ⚠/✓ counts.
   - Omitted when `business_rules.enabled: false` or no rules extracted.
2. **`agents/iconix-migration.md` Phase 5d step e)** — extended handoff report entry:
   after logging UC annotation counts, also populate the trigger scan section using the
   same category classification as the Architect's trigger table. Explicitly does NOT
   perform cross-container analysis — flags that as Architect's job at M2.
3. **`agents/iconix-migration.md` Phase 7 (graph-assisted)** — added `Phase 5d trigger scan`
   bullet to the fill-in list, with the same skip condition.

The manual Phase 7 (code-walking) inherits automatically via "Same template and sections as
graph-assisted Phase 7."

## [1.0.37] — 2026-05-14

**Feature: Architect agent — business rules feed into ADRs (migration mode).**

When `migration/business-rules.md` exists (produced by Migration Phase 5d), the Architect agent
now reads it before drafting ADRs and uses extracted business rules to drive architectural
decisions. Four additions to `agents/iconix-architect.md`:

1. **`# Inputs`** — `migration/business-rules.md` listed as optional input with a one-line
   summary of its purpose.
2. **Decision rule 6** — extended to allow `BR-NNN` citations (business rule IDs from
   `migration/business-rules.md`) in ADR Context sections when no formal REQ-ID exists yet
   in migration mode.
3. **`# Business rules integration (migration mode)`** — new section with three steps:
   - **Step 1 — Trigger scan:** read `business-rules.md` once before any ADR work; evaluate
     each rule against a trigger table (Invariant, Authorization, Transition guard, Workflow,
     Calculation → ADR when cross-container; Precondition/Postcondition → no ADR unless at
     infrastructure layer). Produce a markdown trigger scan table.
   - **Step 2 — Populate ADR Context:** cite BR-NNN, category, provenance (EXTRACTED → no
     [VERIFY]; INFERRED → [VERIFY — confirm enforcement point]). Merge related rules into one
     ADR when they concern the same decision.
   - **Step 3 — Close audit trail:** for non-trigger rules, add a one-line "no ADR — single-
     container enforcement" note in the relevant `container-mapping/*.md` file. Every rule in
     `business-rules.md` must be either ADR-covered or explicitly acknowledged.
4. **PDR readiness check** — new item: when `migration/business-rules.md` exists, every
   cross-container Invariant/Authorization/Transition guard/Workflow/Calculation rule either
   has a covering ADR or an explicit single-container acknowledgment. Unacknowledged rules
   are M2 PDR blockers.

## [1.0.36] — 2026-05-14

**Feature: Analyst agent — domain glossary integration (migration mode).**

When `migration/domain-glossary.md` exists (produced by Migration Phase 5c), the Analyst agent
now reads it before extracting nouns and uses glossary canonical names throughout all M2 work.
Four additions to `agents/iconix-analyst.md`:

1. **Workflow step 2** — pointer: read `migration/domain-glossary.md` first and resolve each
   noun candidate against glossary canonical names before proceeding.
2. **Domain model rule 3** — extended: when `migration/domain-glossary.md` exists, the glossary
   is the authoritative source of canonical entity names; name drift between UC text, domain model,
   and glossary is resolved using the glossary — not by choosing arbitrarily between UC and model.
3. **`# Domain glossary integration (migration mode)`** — new section specifying:
   - Step 0: build a lookup map (canonical name, plural, snake_case table name, aliases).
   - Noun resolution: exact/synonym match → use glossary name; partial match → use glossary name
     + `[VERIFY]` in analysis notes; no match → use noun as-is + `[VERIFY — not in domain glossary]`.
   - Domain model refinement: class names match glossary; `States:` and `Invariants:` copied
     verbatim; renaming a glossary entity requires `[VERIFY]` justification.
   - Drift detection: every discrepancy recorded in `analysis-notes/UC-XXX-notes.md` under
     `## Glossary drift` heading — human reviewer must confirm which side is authoritative.
4. **PDR readiness check** — new item: when `migration/domain-glossary.md` exists, every RB entity
   node and every domain model class either matches a glossary canonical name or is flagged
   `[VERIFY — not in domain glossary]`. Silent deviations are M2 PDR blockers.

Theory audit: Ch2 #4 (domain model as project glossary) already ✅ — change strengthens
existing enforcement without shifting coverage status. Matrix unchanged.

## [1.0.35] — 2026-05-14

**Feature: Tester agent — business rules enrichment from `migration/business-rules.md`.**

When `migration/business-rules.md` exists (produced by Migration Phase 5d), the Tester agent
now uses it to generate more concrete, less generic test cases. Three additions to
`agents/iconix-tester.md`:

1. **`# Inputs` section** — `migration/business-rules.md` listed as optional input with a
   one-line summary of its purpose.
2. **`# Edge case generation rules`** — pointer added: when the file exists, use it to supply
   concrete values for edge-case families 1 (Boundary values ← Invariants), 3 (Authorization
   ← Authorization rules), and 6 (State violations ← Transition guards).
3. **`# Business rules enrichment (migration mode)`** — new section specifying exactly how each
   rule category maps to TC families:
   - **Invariants → boundary/negative TCs:** numeric constraint gives -1/-0.01; required field
     gives absent-field test; format constraint gives invalid-format test; uniqueness gives
     duplicate-submission test.
   - **Transition guards → state violation TCs:** wrong starting state is set up in TC
     Preconditions; operation called; response asserted as rejection.
   - **Calculations → value verification TCs:** assert computed value equals formula for
     known inputs.
   - **Authorization → unauthorized-access TCs:** EXTRACTED rules generate tests without
     [VERIFY]; INFERRED rules add [VERIFY — confirm enforcement point].
   - Provenance labeling in `## Implementation note`: EXTRACTED = confirmed, INFERRED = [VERIFY].
   - Fallback when file absent: generate generic placeholder test data as before.

## [1.0.34] — 2026-05-14

**Docs: process reference matrix — update Last reviewed to v1.0.33 for Phase 5c/5d.**

Prepended new "Last reviewed: v1.0.33" entry to the Summary Coverage Matrix in
`docs/iconix/iconix-process-reference.md`. Covers methodology audit for:

- **Phase 5c extensions (v1.0.24–v1.0.29):** cross-stack detection (7 language families),
  Track C (SoT files + migration DSL), Track B5 (integer status columns), skip logic
  decoupled from `stack.bdd`, config naming fix.
- **Phase 5d (v1.0.32–v1.0.33):** business rule extraction (4 tracks, 7 categories),
  Step 4 UC-DRAFT precondition annotation.

Theory audit results (no status shifts):
- Ch2 #4 (domain model as glossary ✅) — `domain-glossary.md` + `business-rules.md`
  together serve as reverse-engineered domain vocabulary.
- Ch12 #4 (scenario-level acceptance ✅) — Phase 5c/5d feed into Tester's UC coverage.
- Ch13 #9 (link requirements to UCs ✅) — Phase 5d Step 4 strengthens REQ→UC chain.

Coverage table unchanged — all changes are Migration agent kit extensions reinforcing
existing ✅ rows, not closing ❌ gaps in ICONIX book rules.

## [1.0.33] — 2026-05-14

**Feature: Migration Phase 5d Step 4 — auto-annotate UC-DRAFT preconditions from business rules.**

Phase 5d now has a Step 4 that runs after producing `migration/business-rules.md`. For each
`UC-DRAFT-*.md` found, it:

1. Builds an entity + operation set from the UC's actor, main course, alt courses, and the
   associated `RB-DRAFT-XXX.puml` entity nodes. Resolves canonical names via domain glossary.
2. Matches rules from `business-rules.md` by entity name, action verb, and actor/role:
   - **Precondition / Transition guard / Authorization / Workflow** → appended to the UC's
     `## Preconditions` section as `[BR] <description> [VERIFY — Phase 5d]`.
   - **Invariant / Calculation** → cross-reference table only (not Preconditions).
   - **AMBIGUOUS** rules → cross-reference table only with `[VERIFY — multiple candidates]`.
3. Adds `## Business rules cross-reference (Phase 5d)` section at bottom of each UC-DRAFT
   (table of all matched rules by category; removed by reviewer after promotion).
4. Never overwrites or reorders existing UC-DRAFT content; skips duplicate preconditions.
5. Appends annotation summary to handoff report (N UC-DRAFTs annotated, N rules linked,
   UC-DRAFTs with no match listed for investigation).

Manual mode note updated: Step 4 uses class-model.puml and RB-DRAFT entity nodes instead
of graph node IDs for entity matching.

No theory audit required — capability extension within the Migration agent role.

## [1.0.32] — 2026-05-14

**Feature: Migration Phase 5d — business rule extraction.**

New phase added to `agents/iconix-migration.md` (both graph-assisted and manual modes).
Produces `migration/business-rules.md` from four detection tracks:

- **Track S (Schema):** pulls invariants, transition guards, and operation preconditions
  directly from `migration/domain-glossary.md` (Phase 5c output) — no extra scanning.
- **Track V (Validators):** language-aware grep for validator classes and annotations across
  7 stacks (FluentValidation, Bean Validation, Django clean(), Laravel rules(), Rails validates,
  class-validator, go-playground/validator). Labels: `EXTRACTED`.
- **Track D (Domain logic):** guard clauses and throw/raise patterns in domain/service layer
  paths; specification/policy classes (`ISpecification<T>`, `is_satisfied_by`); `Calculate*`
  / `Compute*` methods. Labels: `INFERRED [VERIFY]`.
- **Track T (SQL Triggers):** `RAISERROR`/`THROW` → Invariant/Precondition; `SET` formulas
  → Calculation; audit inserts skipped. Labels: `INFERRED [VERIFY]`.

Seven rule categories: Invariant, Precondition, Postcondition, Transition guard,
Calculation, Authorization, Workflow. Classification heuristics with priority order
(Transition guard > Precondition > Invariant) prevent double-counting.

Manual mode note: Track D uses directory-convention layer detection instead of graph
classification; all Track D/T results are `INFERRED`; adds confidence caveat to file header.

Controlled by new `business_rules.enabled` key in `iconix.config.yaml` (default `true`).
Templates updated: `iconix.config.yaml` (new section), `handoff-report-template.md`
(new artifact row), `README.md` (project layout + flow diagram).

No theory audit required — capability extension within the Migration agent role.

## [1.0.31] — 2026-05-14

**Docs: README — update `features/` directory entry and migration flow diagram for Phase 5c.**

Three changes to `README.md`:

1. **`## Project layout` — Phase 3 `features/` entry:** added note that Migration Phase 5c
   also writes `BDD-DRAFT-*.feature` here (when `stack.bdd: true`); these are promoted to
   TC-XXX by the Tester at M3.

2. **`## Project layout` — Migration section:** updated `domain-glossary.md` description
   to "Phase 5c Steps 1–3 — always generated when any schema source detected, regardless
   of `stack.bdd`"; updated `features/` line to "Phase 5c Steps 4–6 — written when
   `stack.bdd: true` and UC-DRAFTs exist". Removed outdated "when SQL schema found" wording.

3. **Migration flow diagram:** added two new output lines inside the `}` DRAFT block:
   `migration/domain-glossary.md` (Phase 5c Steps 1–3) and `features/BDD-DRAFT-*.feature`
   (Phase 5c Steps 4–6).

No theory audit required — documentation sync.

## [1.0.30] — 2026-05-14

**Feature: Handoff report template — add Phase 5c section and artifact inventory rows.**

`templates/handoff-report-template.md` updated in two places:

1. **Artifact inventory table** — two new rows for Phase 5c outputs:
   - `migration/domain-glossary.md` (Steps 1–3) — shows Generated or Skipped (no schema source).
   - `features/BDD-DRAFT-*.feature` (Steps 4–6) — shows N generated, or which skip reason
     applied (`stack.bdd: false` vs no UC-DRAFTs found).

2. **New `## Phase 5c — BDD scenario synthesis` section** (after "Successfully reverse-engineered"):
   - Summary table: schema source, active tracks, entity count, integer status resolution
     breakdown (High/Medium/Ambiguous/not found), glossary status, BDD-DRAFT status.
   - Two contextual notes: one for when BDD-DRAFTs were generated (review guidance),
     one for when Steps 4–6 were skipped (explains glossary is still usable; how to enable).

No theory audit required — template documentation update.

## [1.0.29] — 2026-05-14

**Fix: Phase 5c — add `stack.bdd` comment to config template; fix `bdd.enabled` naming mismatch.**

Two changes bundled:

1. **`templates/iconix.config.yaml`** — expanded `stack.bdd` with a multi-line comment
   explaining the two-part behaviour: `false` skips only BDD-DRAFT file generation
   (Steps 4–6); schema analysis and domain glossary (Steps 1–3) still run. Also added
   `jasmine` to `bdd_framework` comment.

2. **`agents/iconix-migration.md`** — corrected all four references from `bdd.enabled`
   to `stack.bdd` to match the actual key name in `iconix.config.yaml`. The agent was
   using a non-existent top-level key; the template has always used `stack.bdd`.

No theory audit required — config documentation and naming consistency fix.

## [1.0.28] — 2026-05-14

**Fix: Migration Phase 5c (manual mode) — propagate two-part skip logic and Step 4 gate.**

The manual Phase 5c section previously said "All other rules apply unchanged" without
explicitly calling out the gate added in v1.0.27. Added an explicit bullet to make it
unambiguous that the same two-part logic applies in code-walking mode:
- Steps 1–3 (domain glossary) always run when schema sources are found.
- The Step 4 gate checks `bdd.enabled` and UC-DRAFT existence before generating
  BDD-DRAFT files; log messages and handoff report entries are identical to graph-assisted.

No theory audit required — parity fix between the two execution modes.

## [1.0.27] — 2026-05-14

**Fix: Migration Phase 5c — decouple domain glossary generation from `bdd.enabled` flag.**

Previously, setting `bdd.enabled: false` skipped the entire Phase 5c including the domain
glossary (`migration/domain-glossary.md`). The glossary is independently valuable — Analyst,
Architect, and Tester all use it regardless of BDD output — so skipping it under `bdd.enabled:
false` was incorrect.

Phase 5c now has two independent parts with separate skip conditions:

- **Steps 1–3 (schema analysis → domain glossary):** always run when any SQL, ORM, or
  migration DSL source is detected. Skip only when Tracks A, B, and C all yield zero
  entity definitions.
- **Steps 4–6 (glossary → BDD-DRAFT feature files):** controlled by a new gate inserted
  before Step 4. The gate stops here (logs to handoff report, moves to Phase 6) when:
  - `bdd.enabled: false` or absent in `iconix.config.yaml`, OR
  - No `docs/use-cases/UC-DRAFT-*.md` files found.

The Phase 5c header updated to describe both parts and their independent skip conditions.
The single skip condition at the end of Step 1 updated to scope it to Steps 1–3 only.

No theory audit required — this is a skip-logic correction within the Migration agent.

## [1.0.26] — 2026-05-14

**Feature: Migration Phase 5c — Track B5 (application-layer enum lookup for integer status columns).**

Addresses the gap where SQL `CHECK (col IN (1,2,3,...))` columns carry integer values with
no semantic names. Track B5 searches the full application codebase (outside ORM entity classes)
to find an enum or constant declaration that maps those integers to domain names.

Track B5 runs only when Track A finds an integer CHECK constraint **and** Track B4 finds no
ORM enum type for the same column. Per-language search patterns:
- **C# / .NET** — `enum *<ColName>*` with `= N` members; `const int` blocks inside classes
  named after the column.
- **Java** — standalone `enum *<ColName>*` with constructor values or ordinal order;
  excludes classes already covered by `@Enumerated` in B4.
- **Python** — `IntEnum` / `int`-base subclasses; integer-keyed dict literals; `CHOICES` tuples.
- **PHP** — constants classes (`const PENDING = 1`) named after the column.
- **Ruby** — hash constants (`STATUSES = { pending: 1, ... }`) outside a model's `enum` call.
- **TypeScript / JS** — `enum` with `= N` members; `as const` objects with integer values.
- **Go** — typed int with `const` block using `= N` or `iota`.

Column-to-enum matching uses a three-tier heuristic (exact → suffix → substring) with
corresponding confidence tiers:
- **High (exact match + full coverage)** → `EXTRACTED (B5-enum)`; no `[VERIFY]` on sequence.
- **Medium (fuzzy match or partial coverage)** → `INFERRED (B5-enum)`; `[VERIFY]` on match.
- **Ambiguous (multiple candidates)** → `AMBIGUOUS (B5-enum)`; list all, do not auto-select.
- **Not found** → fall back to view/SP-name SQL heuristic or `State_N` placeholders with
  `[VERIFY — integer status, semantic names unknown]`.

Step 2A-c updated to route integer CHECK constraints through B5 before SQL secondary signals.
Step 2B-g added to apply the B5 result during entity glossary construction.
Four new rows added to the 2C merge table covering all B5 confidence tiers.
Report block updated: `Track B5 (app enum)` line added.
`Source` field in glossary extended with `B5-enum (<file>)` value.

No theory audit required — capability extension within the Migration agent; no ICONIX
methodology surface affected.

## [1.0.25] — 2026-05-14

**Feature: Migration Phase 5c — full cross-stack schema detection (7 language families, Track C).**

Phase 5c Step 1 extended from C# Entity Framework only to all major ORM stacks and adds
Track C (schema/migration DSL files). Detection now covers three tracks:

- **Track A (SQL):** unchanged — `.sqlproj` and `**/*.sql` glob.
- **Track B (ORM model classes):** language-aware detection across 7 families:
  - **C# EF Core** — DbContext/DbSet<T>, entity annotations, IEntityTypeConfiguration<T>
  - **Java JPA/Hibernate** — `@Entity`, `@Table`, `@Enumerated`, `@Embedded`, `@ManyToOne`/`@OneToMany`
  - **Python Django/SQLAlchemy** — `models.py` subclasses, `Column()`, `relationship()`, `__tablename__`
  - **PHP Doctrine/Eloquent** — `@ORM\Entity`, `#[ORM\Entity]`, `$fillable`/`$table`, `belongsTo()`
  - **Ruby ActiveRecord** — `ApplicationRecord` subclasses, `belongs_to`, `has_many`, `enum` declarations
  - **TypeScript TypeORM/Prisma** — `@Entity()`, `@Column()`, `@ManyToOne()`
  - **Go GORM/Ent** — `gorm.Model` embeds, `ent/schema/*.go` struct definitions
  - Four cross-stack signal tables (B1 entity registry, B2 field signals, B3 relationship signals,
    B4 enum/status signals) cover all stacks in a uniform structure.
- **Track C:**
  - **C1 (single source of truth):** `schema.prisma`, `db/schema.rb`, `ent/schema/*.go` — when
    present, supersede Tracks A and B entirely.
  - **C2 (migration DSL fallback):** Alembic `.py`, Liquibase XML/YAML, Laravel `.php`,
    Rails migrations `.rb`, Flyway `.sql`.
  - Priority: `C1 > B > C2 > A`.

Step 2B generalized from EF-specific to cross-stack ORM analysis with language-aware rules for:
entity name normalization, required attribute detection, relationships → Given preconditions,
enum state machines (all ORM stacks: declaration order authoritative — no `[VERIFY]` on
sequence), value objects / embedded types, and skip markers.

Step 2C merge table updated from EF-centric to ORM-centric; C1 conflict rule added (C1 wins
over Track B when both are present).

Three remaining wording fixes:
- Step 2A-c `[VERIFY]` drop condition: "EF enum in Track B" → "ORM enum in Track B or C"
- Phase 5c header: "SQL schema analysis" → "schema analysis (SQL, ORM, or migration DSL)"
- Code-walking manual Phase 5c note: expanded to mention all three tracks (A, B, C).

No theory audit required — capability extension within the Migration agent; no ICONIX
methodology surface affected.

## [1.0.24] — 2026-05-14

**Feature: Migration Phase 5c — extend schema detection to Entity Framework (DbContext, annotations, enums).**

Phase 5c Step 1 now runs two detection tracks in parallel instead of SQL-only:

- **Track A (SQL):** unchanged — `.sqlproj` and `**/*.sql` glob.
- **Track B (EF):** grep for `DbContext` subclasses → read `DbSet<T>` entity list →
  read entity class annotations (`[Required]`, `[ForeignKey]`, `[Owned]`, `[Range]`,
  `[NotMapped]`) and navigation properties → discover `IEntityTypeConfiguration<T>`
  for fluent rules → read enum declarations for status properties → migration fallback
  when no DbContext is found but `Migrations/` folder exists.

Step 2 restructured into three subsections: **2A (SQL analysis)**, **2B (EF analysis)**,
and **2C (merge rules)**. Key improvements from EF:
- Entity class names are already PascalCase singular — no normalization needed.
- Enum-typed status properties give state sequences in declaration order (authoritative
  — no `[VERIFY]` on sequence, only on individual UC transitions).
- `[Owned]` / `.OwnsOne` / `.OwnsMany` → value objects nested under owning entity,
  not listed as standalone domain entities.
- When both tracks present: EF enum wins over SQL `CHECK IN` for state ordering; EF
  property name wins over SQL column name for domain vocabulary.

Skip condition updated: "no SQL or EF schema source detected" (was SQL-only).
Phase 5c report block added at detection start.
Code-walking manual Phase 5c note updated — both tracks are schema-driven in both modes.

No theory audit required — this is a schema-parsing capability extension within the
Migration agent; no ICONIX rules or methodology surface affected.

## [1.0.23] — 2026-05-14

**Feature: Migration agent Phase 5c — BDD Gherkin scenario synthesis from SQL schema.**

Migration agent now parses Microsoft SQL Server Database Project (`.sqlproj`) and
plain `.sql` files to build a domain vocabulary glossary, then uses it alongside
UC-DRAFTs to produce `BDD-DRAFT-XXX-<slug>.feature` files — one per UC-DRAFT.

What Phase 5c does:
- **SQL schema parsing:** reads `CREATE TABLE` statements to extract entity names,
  attributes, FK relationships, `CHECK IN` status enums (state machines), and
  stored procedure verbs from `sp_<Verb><Entity>` naming.
- **Domain glossary:** produces `migration/domain-glossary.md` with normalized entity
  names, states, invariants, and relationships derived from the schema.
- **BDD-DRAFTs:** produces `features/BDD-DRAFT-XXX-<slug>.feature` using the existing
  `feature-template.feature`. Each file has a happy-path Scenario from the UC main
  course, one Scenario per alternate course, and a Scenario Outline for entity state
  transitions when a status column with `CHECK IN` is found.
- Both graph-assisted and code-walking modes support Phase 5c (SQL parsing is
  schema-driven in both modes; only entity-to-UC cross-reference differs).
- Phase is skipped gracefully when no SQL schema source is found; logged in survey
  and handoff report.

Entities not matched in any UC-DRAFT are surfaced as "possible missing use cases"
for PO review — the unmatched-entity signal is a practical byproduct of schema coverage.

Theory audit: Ch12 #4 (scenario-level acceptance testing ✅) — BDD-DRAFTs are
reverse-engineered drafts that feed the Tester's formal TC-XXX generation at M3;
Ch2 #4 (domain model as project glossary ✅) — `migration/domain-glossary.md` is
the reverse-engineered equivalent, built from SQL table definitions rather than PO
modeling. No rule status shifts. Summary Coverage Matrix unchanged.

## [1.0.22] — 2026-05-14

**Fix: PO agent rule 9 — remove duplicated domain model heuristics and VERIFY convention.**

PO rule 9 had a "Critical heuristics (inline so you don't have to bounce to the Analyst
file)" block with 6 entity/attribute rules, followed by a pointer to `iconix-analyst.md
# Domain model rules`. This was deliberate duplication — but it means two agents maintain
overlapping domain model guidance that can drift independently. The `' VERIFY:` annotation
convention was also defined in PO, while the Analyst owns the `' VERIFY:` lifecycle
(resolution at M2, PDR blocker if unresolved).

Both removed. Rule 9 now reads: "Apply the entity/attribute rules in
`iconix-analyst.md # Domain model rules` when classifying nouns. Flag uncertain entities
with `' VERIFY:` for the Analyst to resolve at M2 — do not silently choose when a noun's
classification is ambiguous."

## [1.0.21] — 2026-05-14

**Fix: Traceability agent concurrent-touch Step 6 — remove duplicated Architect resolution options.**

Step 6 "Recommend resolutions" encoded concrete architectural options (service extraction,
class splitting, migration coordination, ADR guidance) that are duplicated from
`iconix-architect.md # Resolving concurrent touches`. Two agents maintaining the same
resolution list is a drift risk. The Traceability agent is an auditor; its job ends at
detection and classification. Resolution belongs to the Architect.

Step 6 replaced with "Escalate active HIGH conflicts to Architect" — flags conflicts for
Architect resolution and defers all options to `iconix-architect.md`.

## [1.0.20] — 2026-05-14

**Fix: remove stale `# Drift detection` section from Developer agent.**

The Developer agent had a `# Drift detection (when re-invoked on existing code)` section
that instructed it to parse source, diff against class-model.puml, and produce
`drift-report.md`. This is the Reviewer's job (Phase 9.2, checks #1–#2). The section was
a pre-v0.9.8 artifact predating the full Phase 9 loop with a dedicated Reviewer mode.
Having both agents run drift detection created two competing sources of truth. Removed.
Developer reads drift findings from `reviews/REVIEW-*.md` as already documented in 9.3.

## [1.0.19] — 2026-05-14

**Tooling: CLAUDE.md — agent prompt discipline rule.**

Added `## Agent prompt discipline` section to `CLAUDE.md` to prevent instructions
meant for one agent from being written into another agent's prompt across sessions.

Three rules:
1. State ownership explicitly before writing — ownership table maps each responsibility
   (drift detection, ID assignment, routing, code generation, test plan, etc.) to its
   owning agent.
2. Grep before writing — check other agent files for the same concept to avoid
   duplication.
3. Cross-agent instructions go in the receiving agent — Agent A may reference that
   Agent B handles X, but must not encode B's logic.

Motivated by a session error where drift-check logic was written into the Developer
agent (Phase 9.1 migration mode) before the user correctly identified it as the
Reviewer's responsibility.

## [1.0.18] — 2026-05-14

**Fix: Developer agent Phase 9.1 — migration-originated UCs must not be re-implemented from scratch.**

When Phase 9 starts on a UC that was reverse-engineered by the migration agent, the code
already exists. The SD was derived FROM that code. Running Phase 9.1 in greenfield mode
would overwrite working code with skeleton implementations.

New mode-detection step in Phase 9.1: check whether the UC is migration-originated
(has a `Source-container:` annotation **or** its ID appears in `migration/survey-*.md`).

Two explicit sub-modes now documented under Phase 9.1:

**Greenfield implement mode** (unchanged behavior):
Write code from SD. Implement all SD messages, alternate courses, unit test bodies.
Commit format: `[UC-XXX] Impl: <summary>`.

**Migration annotate + gap-fill mode** (new):
Code already exists — do NOT rewrite or drift-check it (drift is the Reviewer's job
at 9.2). Instead:
1. Add `Traceability:` comments to existing source and test files.
2. Unit test gap-fill — fill stub bodies where missing; skip files that already have bodies.
3. Do not touch business logic — record anything suspicious in the commit message for
   the Reviewer; do not silently fix it.
Commit format: `[UC-XXX] Migrate: <summary>` (distinguishable in git log from Impl: commits).

## [1.0.17] — 2026-05-14

**Feature: Source-container routing for multi-container UCs through promotion and Phase 9.**

When a UC-DRAFT spans multiple containers (produced by Phase 1b cross-container
correlation), neither the Traceability agent nor the Developer agent had instructions
for handling the multi-value `Source-container:` annotation after promotion.

Two gaps closed:

**Traceability agent (`agents/iconix-traceability.md`):**
- DRAFT promotion Step 4: explicit instruction to preserve `Source-container:` annotation
  as-is during ID replacement — it is the Developer's routing signal for multi-repo
  code placement and must not be removed or modified.
- DRAFT promotion Step 5: after the main summary, check each promoted UC for a
  multi-value `Source-container:` annotation (contains `,`). If any exist, append a
  "Multi-container UCs promoted" section listing the repos and instructing the Developer
  to create feature branches in each before coding.

**Developer agent (`agents/iconix-developer.md`):**
- Phase 9.1 gains a **Pre-step — Multi-repo branch setup**: read `Source-container:` from
  the UC file; if one container or no annotation → standard flow; if multiple containers →
  create `feature/UC-XXX-<slug>` in each container repo before coding, write code under
  each container's resolved source root, commit with the same `[UC-XXX] Impl:` format
  in each repo.

## [1.0.16] — 2026-05-14

**Fix: Phase 6 coverage-gaps.md stale after Phase 1b Case 2 amendment (incremental run).**

When a UC-DRAFT is amended in Phase 1b Case 2 (new container added to an existing DRAFT),
Phase 6 would still evaluate coverage against the old single-container entry point only.
A test covering Frontend → Backend was downgraded to Partial because the Frontend entry
point was not in the original coverage-gaps.md row — leading to false coverage gaps.

New `### Step 0 — Sync amended UC-DRAFTs from Phase 1b` added to both Phase 6 modes
(graph-assisted and code-walking):
- Reads `### Amendment proposals (incremental run)` from the survey
- Builds the full entry-point set for each amended UC-DRAFT (old + new containers)
- Carries this full set into Steps 2–3 so coverage is evaluated across all containers
- If coverage-gaps.md already exists and was not human-edited: updates only the amended
  rows in-place. If it was human-edited: flags MANUAL MERGE REQUIRED in handoff report.

Step 3 updated in both modes: UC-DRAFTs with amendments are evaluated against the full
entry-point set — a test covering only the old container's entry point downgrades to
Partial until the new container's entry point is also covered.

## [1.0.15] — 2026-05-14

**Fix: Phase 1b Case 2 — clarify amendment proposals are human-applied, not auto-written.**

The term "auto-apply" in Phase 1b Step 4 and the survey template implied the migration
agent would directly edit existing DRAFT files. The agent's role is to propose — humans
apply changes by hand (consistent with migration being a read/propose workflow, not a
write-to-existing-artifacts workflow).

Changes in `agents/iconix-migration.md`:
- Step 4 Case 2: replaced "flag it as MANUAL MERGE REQUIRED instead of auto-applying"
  with explicit wording that the agent *proposes* changes and a human applies them; the
  MANUAL MERGE REQUIRED flag now explains it means conflicts may exist with human edits.
- Step 5 survey template: replaced `Status: READY — auto-apply` with
  `Status: READY — apply changes above by hand (DRAFT unmodified; no conflicts expected)`;
  the MANUAL MERGE REQUIRED variant updated to say "reconcile conflicts before applying".

## [1.0.14] — 2026-05-14

**Feature: Incremental migration — Phase 1b handles containers added across separate runs.**

When a project migrates Container 1 in one run and adds Container 2 in a later run,
Phase 1b previously had no mechanism to correlate the new container's boundaries against
the old one's existing UC-DRAFTs or promoted IDs. A cross-container match would either
silently create a duplicate UC-DRAFT or be missed entirely.

Three new cases in Phase 1b cover all incremental scenarios:

- **Case 1 (all current-run):** both containers are in the current run → standard unified
  UC-DRAFT, same as before.
- **Case 2 (mix of current-run + previous-run with existing DRAFT):** propose an
  **amendment** to the existing UC-DRAFT — append the new container's entry point to
  `Source-container:`, extend the RB-DRAFT and SD-DRAFT. If the DRAFT was human-edited
  since the last run, flag as MANUAL MERGE REQUIRED instead of auto-applying.
- **Case 3 (previous-run UC already promoted to permanent ID):** do NOT modify the
  promoted UC directly — flag as a **change flow candidate** and recommend
  `/iconix-impact <UC-ID>` to trigger a REQ change flow for the extended scope.

Concrete changes in `agents/iconix-migration.md`:
- **Phase 1b Step 0** (new): detect incremental run, load previous surveys, identify
  previous-run containers with their boundary data, existing DRAFTs, and promoted IDs.
  Build two sets: current-run containers and previous-run containers.
- **Phase 1b Step 1**: updated header — collects from both current-run (Phase 1 survey)
  and previous-run (Step 0 loaded data) containers.
- **Phase 1b Step 3**: updated — for each matched pair, record which run each container
  belongs to (current-run / previous-run); this classification feeds Step 4.
- **Phase 1b Step 4**: replaced single-case logic with explicit three-case dispatch
  (Case 1 / Case 2 / Case 3) as described above.
- **Phase 1b Step 5**: survey template updated — Mode line shows current-run vs
  previous-run count; Matched pairs table gains a "Run" column; Proposed UC groupings
  labelled with their Case number; two new conditional sections added:
  `### Amendment proposals (incremental run)` and `### Change flow candidates (promoted UCs)`.

## [1.0.13] — 2026-05-14

**Feature: Phase 1b — cross-container boundary correlation in migration agent.**

In multi-repo mode the migration agent surveyed each container independently and produced
separate UC-DRAFTs per entry point. A user action that flows Frontend → Backend API →
Database would become three separate drafts instead of one unified UC — a significant gap
for multi-container architectures.

New `# Phase 1b — Cross-container boundary correlation` section (runs in both modes,
skipped in single-repo). After Phase 1 completes for all containers, Phase 1b:

1. Collects inbound boundaries per container (HTTP routes, gRPC methods, message topics)
2. Collects outbound cross-container calls per container (HTTP client calls, gRPC stubs,
   message publishes) — graph-assisted uses graph outbound nodes; code-walking greps for
   HTTP client patterns
3. Matches inbound ↔ outbound pairs with confidence levels (HIGH = exact URL+method/topic,
   MEDIUM = pattern/prefix match); records unmatched boundaries (external actors/services)
4. Proposes UC groupings: HIGH-confidence → recommend merge to one UC-DRAFT; MEDIUM →
   flag `[VERIFY]` for human review
5. Appends `## Cross-container boundary correlation` section to `migration/survey-<date>.md`
   with matched pairs table, unmatched lists, and proposed grouping narrative

Phase 5 (both modes) updated: check Phase 1b results before drafting — entry points in
the same group produce one UC-DRAFT covering the full multi-container flow with
`Source-container:` annotation listing all containers.

Phase 7 handoff report updated: new "Cross-container UC groupings" section listing all
proposed groups; human must confirm before `/iconix-promote`.

## [1.0.12] — 2026-05-13

**Feature: Tester and Reviewer dependency_sources awareness.**

Completes the `dependency_sources` propagation across the full agent pipeline. Two
remaining agents had gaps:

- **Tester** had no way to determine isolation strategy for plugin/contract dependencies
  when writing integration tests and test plans — the test plan would be silent on whether
  to load the real plugin or use a test double.
- **Reviewer** would produce false-positive `[TRACEABILITY]` findings when code extended
  or implemented a type from `dependency_sources` (a legitimate external type not in the
  container's own source root), because check #2 had no external-type lookup step.

Changes:
- **`agents/iconix-tester.md`**: New `# Dependency isolation strategy` section — before
  writing the test plan, read `dependency_sources:` (with `containers:` scope filter);
  `role: contracts` → mock in unit tests, decide real vs. test double in integration;
  `role: plugin` → mock contract in unit tests, document real-vs-stub decision in test
  plan. Pre-CDR test plan gains point 6: dependency isolation strategy (required when
  any `contracts`/`plugin` entries are in scope).
- **`agents/iconix-reviewer.md`**: Check #2 (Code ↔ Class Model) gains an external type
  lookup step — when a class inherits from a type not in the source root or class model,
  look it up in `dependency_sources:` before flagging. Found → `[INFO]` advisory (not
  blocking); not found → `[TRACEABILITY]` as before.

## [1.0.11] — 2026-05-13

**Fix: clarify unit test ownership — Developer writes unit tests, not Tester.**

The kit had an internal inconsistency: the process reference matrix (Ch10 #3) stated
"Developer is expected to write unit tests," but the Tester agent's Phase 9.1 translated
ALL TC types (including unit) into runnable test code. The Developer agent only emitted
empty stubs. This contradicted ICONIX Ch10 #3: "Focus on unit testing *while* implementing
code" — an activity that belongs to the Developer.

- **`agents/iconix-developer.md`**: Phase 9.1 now includes an explicit step to implement
  unit test bodies from unit-level TC specifications (`## Type: unit`) alongside the
  corresponding production method (arrange/act/assert from TC Steps/Expected results).
  Traceability comment added to unit test files. Signal-ready condition updated to require
  unit test bodies complete.
- **`agents/iconix-tester.md`**: Phase 9.1 scoped to integration, system, and acceptance
  TCs only. Unit TCs are Developer's responsibility. Tester verifies unit test coverage
  by checking `test-matrix.md` for test file paths before signaling ready.
- **`docs/iconix/iconix-process-reference.md`**: Ch10 #3 row updated to accurately
  describe the split: Developer writes unit test bodies at Phase 9.1; Tester writes
  integration/system/acceptance code in parallel.

## [1.0.10] — 2026-05-13

**Feature: Architect agent dependency source awareness.**

The Architect produces `package-map.md` and container-mapping files that define
architectural boundaries. Without knowledge of `dependency_sources:`, the "Allowed
dependencies" column in the package map would silently omit in-house packages and plugin
contracts — making the map incomplete and causing false drift findings downstream.

- **`agents/iconix-architect.md`**: New `# Dependency source awareness` section. Before
  producing `package-map.md` and container-mapping files, the Architect reads
  `dependency_sources:` from `iconix.config.yaml` (applying the same `containers:` scope
  filter as Migration and Developer agents) and takes role-specific actions: `domain /
  infrastructure / utility` entries are added to "Allowed dependencies"; `contracts /
  plugin` entries additionally trigger an ADR for the plugin loading strategy and require
  the plugin's outbound boundaries in `integration-surface.md`. New PDR readiness
  checklist item enforces this.

## [1.0.9] — 2026-05-13

**Feature: Developer agent dependency source lookup.**

The Developer agent implements code based on sequence diagrams and class models. When a
class extends or implements a type from an in-house package or plugin contract, the agent
had no way to locate the type's source — leading to invented APIs or `[VERIFY]` gaps in
generated code.

- **`agents/iconix-developer.md`**: New `# Dependency source lookup` section. When a type
  is not found in the container's own source root, the Developer now looks it up in
  `dependency_sources:` from `iconix.config.yaml`, applying the same `containers:` scope
  filter as the Migration agent. `role: contracts` entries guide plugin implementation;
  `role: domain/infrastructure/utility` entries expose base class APIs. Types still not
  found are annotated `// [VERIFY — type source unknown]` rather than silently invented.

## [1.0.8] — 2026-05-13

**Feature: per-container scoping for `dependency_sources`.**

`dependency_sources` entries are defined at the project level but some sources — plugins
especially — are only loaded by one specific container. Without scoping, the migration
agent would include every plugin in every container's known-types registry, polluting
registries with types that can never appear in that container's code.

New optional `containers:` list field on each `dependency_sources` entry. If present,
the entry is only included in the known-types registry when the migration agent is
processing a container whose name is in the list. If absent, the entry applies to all
containers (existing behaviour unchanged).

- **`agents/iconix-migration.md`**: Sub-step B now starts by determining the current
  container name (multi-repo: the container being processed; single-repo: first
  container in config). Each `dependency_sources` entry is checked for `containers:`
  before loading — entries not in scope are skipped and shown in the Sub-step C registry
  report as `skipped (containers: [...] — current: <name>)`.
- **`templates/iconix.config.yaml`**: Added `containers:` field documentation to the
  `dependency_sources` section with examples and the "omit = all containers" rule.

## [1.0.7] — 2026-05-13

**Feature: dependency source reconnaissance for the migration agent.**

When the migration agent walks a container's code it encounters types defined in
dependencies — not in the container's own source root. Without access to those type
definitions the agent falls back to name-based heuristics and emits `[VERIFY]` on
every unrecognised base class or interface. Two categories of dependency were unhandled:

1. **In-house packages** (NuGet, npm, pip, Maven, etc.) whose source is cloned on the
   same machine but whose manifest entry is a package name + version — not a resolvable
   path the agent can follow automatically.
2. **Plugins** loaded at runtime via reflection / MEF / plugin-framework — the main
   container has no compile-time reference to the plugin implementation at all.

- **`agents/iconix-migration.md`**: New `# Step 0b — Dependency source reconnaissance`
  section, running in both graph-assisted and code-walking modes before Phase 0/1.
  Three sub-steps: (A) auto-detect project references from manifest (`<ProjectReference>`,
  `workspaces`, `go.work`, etc.) and classify their public types; (B) read explicit
  `dependency_sources:` entries from config for packages and plugins the manifest cannot
  describe; (C) report the known-types registry before proceeding. Types not in the
  registry fall back to name-based heuristics + `[VERIFY]`, unchanged from before.
- **`templates/iconix.config.yaml`**: New `dependency_sources:` section (commented out,
  with `role:` enum documented: `domain | infrastructure | utility | contracts | plugin`).
  Distinction between project-reference (auto-detected, no entry needed) and
  package/plugin (must be declared) is explained in the comment block.
- **`agents/iconix-upgrade.md`**: Layer D check #8 — verifies each `dependency_sources`
  `path:` exists on disk; flags missing role as informational.

CLAUDE.md audit: tooling-only (migration agent reconnaissance step + config extension);
no ICONIX methodology rules changed; theory audit not required; state machine unchanged;
README and project layout unchanged.

## [1.0.6] — 2026-05-13

**Gap fix: Phase 9 loop metrics — phase9-cycles/ was not read by the metrics agent.**

`phase9-cycles/` existed since v0.9.8 and the orchestrator writes `UC-XXX-cycle.md` files
there, but the metrics agent, JSON schema, glossary, and snapshot template had zero phase9
content. Per-iteration statistics (`iterations_per_uc`, `cap_hit_pct`,
`first_pass_approve_pct`) could never be computed.

- **`agents/iconix-metrics.md`**: Added `phase9-cycles/` to Inputs list. Added new
  `## Step 3b — Phase 9 loop health` computation step with rules for `uc_total`,
  `uc_active`, `uc_done`, `iterations_per_uc` (from `Iterations used: N` in Exit section),
  `cap_hit_count`, `cap_hit_pct`, `first_pass_approve_pct`. Active UCs in loop > 21 days
  emit as `stale_branch` blockers.
- **`templates/metrics-schema.json`**: Added optional top-level `phase9` object with 7
  fields matching the new step. `null` when `phase9.enabled: false`.
- **`docs/iconix/metrics-glossary.md`**: Added new section 3.5 defining all 7 phase9
  fields with healthy ranges (median ≤ 2 iterations; cap hit < 10%;
  first-pass approve > 70%).
- **`templates/metrics-snapshot-template.md`**: Added `## 3.5. Phase 9 loop health`
  section with interpretation guidance; added `phase9-cycles/` to the Traceability
  source-artifacts list.

CLAUDE.md audit: tooling-only (metrics extension — no ICONIX methodology rules changed);
theory audit not required; state machine unchanged; README and project layout unchanged
(phase9-cycles/ folder already listed, introduced in v0.9.8).

## [1.0.5] — 2026-05-13

**Gap fix: validate-traceability.sh --full-scan mode for metrics snapshots.**

`trace_comment_coverage_pct` in the metrics agent called `validate-traceability.sh main HEAD~0`
intending a full scan, but the script only operates on `git diff` output. When `HEAD~0 == main`
the diff is empty and the script exits with "skipping" — producing no parseable output. The
`trace_comment_coverage_pct` field could never be computed.

- **`templates/git-integration/generic/validate-traceability.sh`**: Added `--full-scan` flag.
  When set, uses `git ls-files -- 'src/**' 'tests/**'` instead of `git diff` to enumerate files.
  Check 3 (container-mapping Effective stack) is skipped in full-scan mode — it is PR-specific.
  Output format (`"OK (N files checked)"` / `"MISSING_TRACE: ..."`) is unchanged so the metrics
  agent can parse it without modification. Updated header comment to document the flag.
- **`agents/iconix-metrics.md`**: `trace_comment_coverage_pct` updated to call
  `validate-traceability.sh --full-scan` instead of `main HEAD~0`. Note clarified: the script
  validates source-file → artifact ID links (not REQ → UC → RB artifact chains, which is the
  orphan report's job).

CLAUDE.md audit: tooling-only (CI script + metrics agent invocation); no ICONIX methodology
rules changed; theory audit not required; state machine unchanged; README and project layout
unchanged.

## [1.0.4] — 2026-05-12

**Gap fix: upgrade agent heuristic detection gap for v1.0.1 and v1.0.2.**

The version-detection heuristic table in `iconix-upgrade.md` jumped from v1.0.0 directly to
v1.0.3 with no entries for v1.0.1 or v1.0.2. A project at v1.0.1 would be mis-detected as
v1.0.0, producing an inaccurate "upgrading from v1.0.0" report and potentially missing
version-specific Layer D checks.

- **`agents/iconix-upgrade.md`** Step 1b — Pass 1 heuristic table: added v1.0.1 detection
  signal (`graph_path:` field present on any container in `iconix.config.yaml`).
- **`agents/iconix-upgrade.md`** Step 1b — added v1.0.2 note after the Pass 1 table: v1.0.2
  is pure agent-prompt fixes with no structural signals; cannot be auto-detected; users on
  v1.0.2 should use `--from 1.0.2` to override.
- **`agents/iconix-upgrade.md`** Layer D step 6: added `graph_path:` broken-path check —
  if a container defines `graph_path:` but the file doesn't exist locally, flag it; the
  Migration agent will silently fall back to code-walking without this check.

CLAUDE.md audit: tooling-only (upgrade agent heuristic and detection check); no ICONIX
methodology rules changed; theory audit not required; state machine unchanged; README
and project layout unchanged.

## [1.0.3] — 2026-05-12

**Backlog #1 — Branch protection config generation: enforce ICONIX CI gates on merge.**

Prior to this version, the ICONIX CI gate (`iconix-validate.yml` / `azure-pipelines-iconix-validate.yml`)
was advisory — it ran on every PR but nothing prevented a user from merging a failing PR. This
change closes that gap by shipping one-time branch protection setup scripts that make the CI
check required.

- **`templates/git-integration/github/scripts/setup-branch-protection.sh`** (new): uses
  `gh api` to enable GitHub branch protection on `main` (and `develop` for gitflow). Sets
  "Traceability gate" as a required status check; requires ≥1 PR review; blocks force pushes
  and direct pushes. Auto-detects gitflow from `iconix.config.yaml`. Supports `--dry-run`,
  `--min-reviewers`, `--enforce-admins`, `--also-branch`, `--check-name` flags. Idempotent.
- **`templates/git-integration/azure-devops/scripts/setup-branch-policies.sh`** (new): uses
  `az repos policy` to create a build validation policy (ICONIX pipeline required) and an
  approver-count policy on `main`. Auto-discovers pipeline ID by name. Supports `--dry-run`,
  `--min-reviewers`, `--branch`, `--pipeline-name` flags.
- **`agents/iconix-git.md`**: New `## 7. Branch protection setup` section — pre-flight check
  to detect if protection is already configured; step-by-step run instructions for both
  providers; post-setup verification pointers.
- **`iconix-init`** (bash) + **`iconix-init.ps1`** (PowerShell): both installers now copy the
  matching setup script to `.ci/scripts/` when `git.provider` is `github` or `azure-devops`;
  print a reminder to run it once to activate enforcement.
- **`agents/iconix-upgrade.md`**: Layer A gains `.ci/scripts/` folder (v1.0.3+, provider-
  conditional); Layer E gains setup-script copy for both providers; version-detection heuristic
  table gains v1.0.3 entry.
- **`templates/git-integration/README.md`**: Layout diagram updated with `scripts/` subtrees;
  new `## Enforcing CI gates` section with quickstart commands.
- **`README.md`**: Project layout updated (`.ci/scripts/` with both script names); provider
  table updated; new "Enforcing the gate" block in the git integration section.

CLAUDE.md audit: tooling-only (new shell scripts + installer copy logic); no ICONIX methodology
rules changed; theory audit not required; state machine unchanged; README and project layout
updated in this same change.

## [1.0.2] — 2026-05-12

**Gap fix: remaining multi-repo gaps in reviewer, metrics, trace-check, and upgrade agents.**

Comprehensive scan of all agents and commands for backlog item #8 residual gaps. Five gaps
found and fixed; four agents (Architect, Docs, Analyst, PO) confirmed clean.

- **`agents/iconix-reviewer.md`**: Check #4 updated — "source files under `src/`" replaced with
  "resolved source root" covering both single-repo (`src/<container-name>/`) and multi-repo
  (`<path>/<src_dir>/` per container with `path:`). Check #7 restructured into single-repo mode
  (first-path-segment-after-`src/` logic) and multi-repo mode (identify container by matching
  resolved source/test root prefix). Stack-alignment checks consolidated as a shared section
  applying to both modes.
- **`commands/iconix-trace-check.md`**: Step 4 now detects execution context before running the
  shell script: meta-project context (has `iconix.config.yaml` → no env var needed); service-repo
  context (no `iconix.config.yaml` → reads `ICONIX_CONFIG_PATH` from environment, prompts if
  unset). Mirrors the `ARTIFACT_ROOT` logic implemented in Phase D.
- **`agents/iconix-metrics.md`**: Multi-repo awareness added in three places: (1) `bugs.*` branch
  count now unions `git -C <path> branch -r` results from all external repos; (2) `trace_comment_coverage_pct`
  clarified — script covers meta-project artifact links only, not service-repo source-file
  `Traceability:` comments (those checked in each service repo's own CI); (3) Step 6 stale-branch
  detection now checks `feature/UC-*` across all external repos with `git -C <path> branch -r`.
- **`agents/iconix-upgrade.md`**: Layer D step 3 (source-file spot-check) now includes
  multi-repo containers: scans `<path>/<src_dir>/` when `path:` is defined, verifying the path
  exists locally before reading; skips with broken-path finding if unavailable.

CLAUDE.md audit: tooling-only (path resolution and context detection); no ICONIX methodology
rules changed; theory audit not required; README agent count, command list, and project layout
unchanged; state machine unchanged.

## [1.0.1] — 2026-05-12

**Gap fix: multi-repo + graph-assisted mode — per-container Graphify graph support.**

Discovered during post-v1.0.0 review of backlog item #8. The migration agent previously
assumed a single unified Graphify graph for all containers (global `knowledge_graph.graph_path`).
In practice, each container repo may have its own graph. Three scenarios now handled:

- Container has `graph_path:` → uses its own graph (Phase 0 checks it independently)
- Container has no `graph_path:`, global graph is set → uses global graph, queries scoped to that container's source root (existing behaviour, now explicit)
- Container has no graph at all → falls back to code-walking for that container only (new)

Mixed-mode (some containers graph-assisted, others code-walking) is supported within a single
migration run; results are merged into one unified survey.

- **`templates/iconix.config.yaml`**: Added optional `graph_path:` per container (commented out) with explanation of the three-way fallback.
- **`agents/iconix-migration.md`**: New `# Per-container graph resolution` section (4 steps: detect, report, Phase 0 per-container check, mixed-mode execution); Phase 0 updated to delegate multi-repo resolution to the new section; Phase 1 multi-repo pre-step updated to reference per-container graph resolution and merge mixed-mode results.

CLAUDE.md audit: tooling-only (graph detection infrastructure); no ICONIX rules changed; theory audit not required; state machine and README project layout unaffected.

## [1.0.0] — 2026-05-12

**Multi-repo / microservices support — final release.**

Completes the four-phase arc started in alpha.1. One iconix meta-project can now orchestrate
multiple microservice repos cloned locally: config, migration, git sync, PRs, code generation,
testing, and CI traceability all understand the multi-repo topology.

### Phase D — Developer/Tester write to the correct repo; cross-repo CI

- **`agents/iconix-developer.md`**: New `# Container path resolution` section defines the
  source/test root lookup table per container (has `path:` + `src_dir:` → `<path>/<src_dir>/`;
  single-repo fallback → `./src/<container-name>/`). `# Stack resolution` step 3 updated.
  `# Artifacts you produce` now references resolved paths instead of `src/<lang>/`.
  `# Code skeleton paths` section updated: "resolved source root" instead of `src/`; examples
  labelled "single-repo layout"; tests rule updated to `<resolved-test-root>/<package>.Tests/`.
- **`agents/iconix-tester.md`**: New `# Container path resolution` section adds a two-level
  distribution table — unit/integration tests go to `<path>/<test_dir>/` in the container repo;
  system tests go to `meta.system_tests_dir`; acceptance BDD step definitions go to
  `meta.acceptance_tests_dir`; `.feature` files always stay in the meta-project.
  `# Stack resolution` step 4 updated. Phase 9 test implementation step 1 updated to use
  resolved test root and note system/acceptance test destinations.
- **`templates/git-integration/generic/validate-traceability.sh`**: New `ARTIFACT_ROOT`
  variable from `ICONIX_CONFIG_PATH` env var (default `.`). Config reading and artifact folder
  lookups (`use-cases/`, `robustness/`, `sequence/`, etc.) now use `${ARTIFACT_ROOT}/...`.
  Usage comment updated with service-repo CI example.
- **`agents/iconix-traceability.md`**: `# CI counterpart` section updated with multi-repo CI
  guidance — `ICONIX_CONFIG_PATH` usage, worked GitHub Actions example, and clarification
  that the source diff is still computed in the service repo's git history.

### Summary — all four phases

| Phase | Ships | What it adds |
|---|---|---|
| A | alpha.1 | Per-container `path:` / `src_dir:` / `test_dir:` / `git_url:` / `reviewers:` in config; `meta:` system/acceptance test dirs; upgrade detection |
| B | alpha.1 | Migration agent walks each container's source root independently; `Source-container:` annotation on DRAFTs |
| C | alpha.3 | Git agent multi-repo sync (plan → confirm → branch all repos); multi-repo Implementation PRs; Orchestrator Phase entry routing |
| D | 1.0.0 | Developer/Tester resolve `<path>/<src_dir|test_dir>/` per container; test distribution (unit → container repo, system/acceptance → meta-project); `ICONIX_CONFIG_PATH` for service-repo CI |

## [1.0.0-alpha.3] — 2026-05-12

**Multi-repo support — Phase C: git sync, multi-repo PRs, Orchestrator branch protocol.**

Completes the git-surface side of multi-repo support. Agents now create feature branches
across all repos simultaneously, open one PR per external repo at Implementation phase,
and detect in-flight UCs from external repo branches as well as the meta-project.

### Phase C — Git multi-repo sync + PR support

- **`agents/iconix-git.md`**:
  - `# Before you do anything` now also reads `architecture.containers` to detect multi-repo mode.
  - New `# Multi-repo sync` section: deduplicates containers by unique `path:` value, resolves
    `base_branch:` per repo (container override > global `git.default_branch`), shows a
    per-repo sync plan and **waits for user confirmation** before touching any repo,
    then runs `fetch → checkout base → pull → checkout -b` (or `checkout` for existing
    branches) in each repo. Halts the entire sync if any repo is dirty or fails.
    Single-repo fallback applies when no container has `path:` defined.
  - `## 3. Pull request opening` — new `### Multi-repo Implementation PRs` sub-section:
    for Implementation-phase diffs in multi-repo mode, opens one PR per unique `path:`
    (for containers touched by the UC) plus one meta-project PR; PR body lists all
    containers at that path; reviewers are the union of all container `reviewers:` lists.
    M1/M2/M3 phases always use the single meta-project PR path.
  - `## 6. In-flight UC detection` — new step 1b: in multi-repo mode, also checks
    `git -C <path> branch -r --list 'origin/feature/UC-*'` for each external repo;
    deduplicates by UC-ID before returning the list to Traceability.
- **`commands/iconix-pr.md`**: Step 4 updated — when phase is Implementation and any
  container has `path:`, delegates to the Git agent's multi-repo PR algorithm.
  M1/M2/M3 are unchanged (single meta-project PR).
- **`agents/iconix-orchestrator.md`**: `# Phase entry — branch creation protocol` step 3
  updated — single-repo mode uses `git checkout -b` as before; multi-repo mode calls
  the Git agent's `# Multi-repo sync` algorithm (shows plan, waits for confirmation,
  syncs all repos atomically).
- **`templates/git-integration/branch-conventions.md`**: New `## Multi-repo mode` section
  documents that the same branch name is created in all repos simultaneously, that
  containers sharing a `path:` are one git repo, and that `base_branch:` can differ
  per repo.

## [1.0.0-alpha.2] — 2026-05-12

**Mixed-topology clarification: multiple containers sharing one git repo.**

Discovered via design Q&A: when multiple containers live in the same git repo
(e.g., Backend + WebAPI both in `../shared-platform/`), the Phase A config and
Phase B migration agent needed explicit support for nested `src_dir:` paths and
a "deduplicate by `path:`" rule for Phase C git operations.

- **`templates/iconix.config.yaml`**: Expanded multi-repo comment block — `src_dir:`
  now documented as accepting nested paths (e.g., `"src/Backend"`). Added inline
  mixed-topology example showing two containers sharing the same `path:` with
  different `src_dir:` subdirectories. Added note that same `path:` = same git repo.
- **`agents/iconix-migration.md`**: Updated container source root resolution table to
  document nested `src_dir:` support with a concrete example. Disk-existence check
  now deduplicates by unique `path:` value before verifying.
- **Memory (backlog #8)**: Phase A updated with mixed-topology rule. Phase C updated
  with "deduplicate by `path:`" rule — one branch and one PR per unique `path:` value,
  not per container.

## [1.0.0-alpha.1] — 2026-05-12

**Multi-repo / microservices support — Phase A (config) + Phase B (migration).**

Enables one iconix meta-project to orchestrate multiple microservice repos cloned
locally. Phases C (git multi-repo sync + Phase 9 write-to-correct-repo) and D
(traceability cross-repo CI) are deferred to v1.0.0 final.

### Phase A — Config foundation

- **`templates/iconix.config.yaml`**: Added optional multi-repo fields per container:
  `path:` (local clone path), `git_url:` (for PR creation), `src_dir:` (default `"src"`),
  `test_dir:` (default `"tests"`), `reviewers:`. All fields are commented-out by default —
  single-repo projects are unaffected. Added commented-out `meta:` section for
  `system_tests_dir` / `acceptance_tests_dir` (cross-container tests in the meta-project).
- **`agents/iconix-upgrade.md`**: v1.0.0 heuristic detection (presence of `meta:` section
  or any container `path:` field). Layer B auto-adds commented-out `meta:` section.
  Layer D detects containers with `path:` but no `git_url:` (oversight that breaks
  `/iconix-pr`), missing/broken local path, and absent `src_dir:` for non-standard layouts.

### Phase B — Migration agent multi-repo

- **`agents/iconix-migration.md`**: New `# Multi-repo source resolution` section defines:
  container source root resolution table (`path:` + `src_dir:` → resolved path, with
  single-repo fallback), multi-repo detection and announcement format, disk-existence
  check per container path, unified survey **Containers surveyed** table, and
  `Source-container:` annotation required on every DRAFT artifact in multi-repo mode
  (enables Phase C to write code back to the correct repo).
  Phase 1 (both graph-assisted and code-walking) modified with a **Multi-repo pre-step**
  that scopes the walk to each container's resolved source root.
  Phase 6 (test coverage) modified to search each container's resolved test root.

### What's NOT in this alpha (deferred to v1.0.0 final)

- Phase C: `iconix-git` multi-repo branch sync; Developer/Tester writing to `<path>/src/`
- Phase D: `ICONIX_CONFIG_PATH` env var for service-repo CI; `traceability.mode: cross-repo`

**Versioning note:** v1.0.0 marks the first breaking change to `iconix.config.yaml` schema
(new container fields + `meta:` section). Single-repo projects are fully backward compatible —
no config changes required.

## [0.9.48] — 2026-05-12

**Add `feature-template.feature` — Gherkin BDD feature file scaffold.**

The Tester agent already produced `features/UC-XXX.feature` files for acceptance-bdd TCs,
but there was no template to scaffold from. This adds it.

- **`templates/feature-template.feature`**: Gherkin scaffold covering the mandatory header
  comment block (Traceability, Generated-by, TCs covered), Feature user-story block, optional
  Background, one Scenario per UC course with TC-ID comment, and a commented-out Scenario
  Outline pattern for data-driven alternates.
- **`agents/iconix-tester.md`**: updated artifact line and added `# Feature file template`
  section with authoring rules (one file per UC, filename convention, TC-ID comments,
  Background usage, Scenario Outline guidance, step definition location, grep-able
  Traceability header).
- **`README.md`**: `feature-template.feature` added to both the `## What's inside` and
  `## Project layout` template lists.

ICONIX theory: kit extension. The canonical text does not cover BDD/Gherkin; this scaffolds
the existing acceptance-testing obligation (Ch12 #4, already ✅). No matrix update required.

## [0.9.47] — 2026-05-12

**Kit extension: legacy-code integration guidance in greenfield agents.**

Discovered via Q&A: when a new feature uses existing legacy code that violates ICONIX
rules, the three greenfield agents (Analyst, Architect, Developer) had no guidance on
how to handle it. The "Outbound Boundary as Adapter" pattern existed only in
`iconix-migration.md`; the greenfield pipeline was silent.

Three targeted additions:

- **`agents/iconix-analyst.md`**: Boundary stereotype split into Inbound / Outbound
  sub-categories. New `# Outbound Boundary — legacy code and external systems` section:
  draw an Outbound Boundary node for the adapter wrapping the legacy class; name after
  responsibility (not the legacy class); mark `[LEGACY]` in a PlantUML note; let the
  Architect raise the ADR. Connection rules unchanged — Outbound Boundary still connects
  only via Controller. PDR checklist updated to distinguish inbound from outbound.

- **`agents/iconix-architect.md`**: Decision rule 7 added — when a new UC touches a
  legacy class that violates ICONIX rules, treat it as an external dependency; raise an
  ADR citing the UC-ID, the violation, and the technical debt; map the adapter to the
  Infrastructure container. Legacy class does not appear in container-mapping.

- **`agents/iconix-developer.md`**: Rule 9 added — when an RB Outbound Boundary wraps
  a legacy class, the SD lifeline is the Adapter interface (e.g. `IOrderReadRepository`),
  not the legacy class; the legacy class appears only in a `note over` block.

- **`docs/iconix/iconix-process-reference.md`**: Last-reviewed line bumped to v0.9.24.
  No matrix status shifts — these are clarifications/extensions within existing ✅
  coverage (Ch5 #7, Ch7 #5, Ch8 Four Essential Steps #2).

The terminology (Inbound / Outbound Boundary) now matches `iconix-migration.md`'s Phase 4
classification, making the kit internally consistent across migration and greenfield flows.

Changes:
- **`agents/iconix-analyst.md`**: Boundary stereotype, new Outbound Boundary section, PDR checklist
- **`agents/iconix-architect.md`**: Decision rule 7
- **`agents/iconix-developer.md`**: Rule 9
- **`docs/iconix/iconix-process-reference.md`**: Last-reviewed version bumped

## [0.9.46] — 2026-05-12

**Fix: document and implement DRAFT promotion process for iconix-migration.**

After `iconix-migration` runs, the path from DRAFT artifacts to permanent ICONIX IDs
was undocumented. The migration agent said "the traceability agent re-allocates
permanent IDs" with no further guidance. Users had no command to trigger this, no
algorithm to follow, and no explanation of what to do between migration output and the
normal M1/M2/M3 pipeline.

Three additions close this gap:

- **New command `/iconix-promote`** — triggers DRAFT promotion via the Traceability
  agent. Accepts an optional slug or `all`. Handles safety checks, ID assignment,
  file rename, cross-reference updates, and `ids.registry.md` registration.

- **New `# DRAFT promotion` section in `agents/iconix-traceability.md`** — 5-step
  algorithm: identify candidates, safety checks (unresolved `[VERIFY]` → skip),
  assign permanent IDs (highest existing + 1 per type), rename/update/register,
  print summary.

- **Expanded `# Naming conventions for drafts` in `agents/iconix-migration.md`** —
  replaces the vague one-liner with a full 3-step lifecycle (human review → promote
  → continue pipeline) including a diagram showing DRAFT filenames → permanent IDs.

Changes:
- **`commands/iconix-promote.md`**: new command
- **`agents/iconix-traceability.md`**: `# DRAFT promotion` section added before CI counterpart section
- **`agents/iconix-migration.md`**: naming conventions section expanded with DRAFT lifecycle
- **`iconix-init`** + **`iconix-init.ps1`**: `/iconix-promote` added to printed command list
- **`README.md`**: `/iconix-promote` added to command table and Project layout commands tree

## [0.9.45] — 2026-05-12

**Fix: flesh out Phase 6 (test coverage mapping) in iconix-migration.**

Phase 6 in both modes was a stub with no actionable logic. Graph-assisted had
4 vague bullet points; code-walking had a single sentence.

Both modes now have concrete 4-step workflows:

**Graph-assisted:** (1) locate test nodes via language-specific file patterns and
class/function signals (table covering C#, Java, Python, TypeScript/JS, Go, Ruby);
(2) trace graph `calls` edges to build a test→production map, classifying tests as
integration (calls entry-point boundary) vs unit (calls controller/entity only);
(3) map tests to UC-DRAFTs by cross-referencing RB-DRAFT class lists — Full / Partial
/ No coverage; (4) produce `migration/coverage-gaps.md` with a defined format
(summary counts + per-UC table + recommended M3 actions).

**Code-walking:** same 4-step structure; replaces graph queries with Glob + import-
statement reading; conservative coverage classification (unknown → Partial with
`[VERIFY]`); coverage-gaps.md notes code-walking mode in header.

Changes:
- **`agents/iconix-migration.md`**: Phase 6 graph-assisted expanded to 4 concrete steps; Phase 6 code-walking expanded from one sentence to 4 concrete steps

## [0.9.44] — 2026-05-12

**Fix: add missing handoff-report-template.md for iconix-migration Phase 7.**

The migration agent's Phase 7 (Handoff report) instructed the agent to produce
`migration/handoff-<date>.md` but provided no template — unlike every other agent
in the kit which references a specific template file. This meant the agent had to
improvise the structure each run, producing inconsistent handoff reports.

New `templates/handoff-report-template.md` covers: migration run metadata, artifact
inventory with skip reasons, confidence summary (EXTRACTED/INFERRED/AMBIGUOUS per
artifact type), successfully reverse-engineered summary, four human-input gap
categories (business intent, NFRs, alternate courses, architecture decisions),
AMBIGUOUS findings table (graph-assisted only), test coverage gaps, and recommended
next steps ordered by risk. Phase 7 in both workflows (graph-assisted and
code-walking) now reference the template with per-section filling instructions.

Changes:
- **`templates/handoff-report-template.md`**: new template
- **`agents/iconix-migration.md`**: Phase 7 (graph-assisted + code-walking) reference template and list required sections
- **`iconix-init`**: copy handoff-report-template.md to `docs/iconix/templates/`
- **`iconix-init.ps1`**: same
- **`README.md`**: handoff-report-template.md added to Project layout (both kit machinery and artifact directories sections)

## [0.9.43] — 2026-05-11

**Enhancement: hot-spot ranking in concurrent-touch detection.**

After building the per-UC class-touch map, a new Step 3 aggregates across all in-flight UCs to identify architectural hot spots — classes touched by ≥3 UCs simultaneously. Results are ranked by write count and classified HIGH (≥3 writers), MEDIUM (≥1 writer, ≥3 touchers), or LOW (all readers). The hot-class table appears in the CT report before the pair-based conflict list, giving the Architect an immediate view of structural bottlenecks rather than having to infer them from individual conflict pairs.

Hot spots are advisory: they do not block M2 on their own, but HIGH hot spots trigger a recommendation to review extraction or decomposition before Implementation. The M2 gate report now includes hot-spot counts alongside the conflict summary. Hot-spot ranking is always global (not filtered by `$ARGUMENTS` UC-ID focus).

Changes:
- **`agents/iconix-traceability.md`**: new Step 3 (hot-spot ranking); existing Steps 3–7 renumbered to 4–8; Step 7 note about global hot-spot scope; M2 gate section includes hot-spot counts and Architect advisory
- **`commands/iconix-concurrent.md`**: Step 3 references hot-spot aggregation; Step 8 summary includes hot-spot counts
- **`templates/concurrent-touch-template.md`**: new "Hot classes" section with ranked table, risk legend, and Architect recommendation; Summary section includes hot-spot HIGH/MEDIUM counts

## [0.9.42] — 2026-05-11

**Enhancement: operation-name collision detection and CT-ACCEPT suppression in concurrent-touch check.**

Two improvements to the `/iconix-concurrent` detection logic:

**Operation-name collision detection.** The previous W/W rule classified any two UCs both writing to the same class as HIGH. This was too coarse: UC-A adding `save()` and UC-B adding `delete()` to the same class is a coordination concern (MEDIUM), not a true collision. The new rule resolves to operation/attribute names: if the same name is being added by both UCs, it escalates to HIGH (operation-name collision); if the names are distinct, it stays MEDIUM (parallel writes, coupling risk). The class-touch map now records specific operation/attribute names per UC, and the conflict classification uses them.

**CT-ACCEPT suppression.** When a HIGH conflict was previously reviewed and deliberately accepted (documented as `[CT-ACCEPT-XXX]` in a prior CT report or merged PR commit message), subsequent `/iconix-concurrent` runs re-flagged it as active HIGH — noise for the team. A new Step 3 now loads the accepted set from `change-impact/CT-*.md` files (last 90 days) and `git log --grep="CT-ACCEPT"`. Accepted conflicts appear in the report tagged `[ACCEPTED — CT-<date>]` for transparency but are excluded from the active HIGH count, `block_on_high_conflict` exit semantics, and M2 gate readiness.

Changes:
- **`agents/iconix-traceability.md`**: Step 2 records operation/attribute names; new Step 3 loads accepted conflicts; Step 4 uses operation-name collision rules and accepted-set check; Step 5 adds operation-name resolution options; Step 7 exit semantics exclude accepted; M2 gate section updated
- **`commands/iconix-concurrent.md`**: steps updated to reflect new classification and accepted-set logic
- **`templates/concurrent-touch-template.md`**: class-touch map shows named operations; detection scope documents collision and ACCEPTED rules; ACCEPTED conflict example added; Summary section with active/accepted counts added; Recommendations updated with CT-ACCEPT instructions; Configuration note on `block_on_high_conflict` scope

## [0.9.41] — 2026-05-11

**Fix: sync Azure DevOps PR templates to parity with GitHub templates.**

ADO templates had the same sections and checklist structure as their GitHub counterparts
but were missing parenthetical explanations, examples, and minor wording improvements
that make the templates self-contained for new team members:

- `default.md`: phase checkboxes now include artifact descriptions (REQs/UCs/glossary for M1, etc.); reviewer checklist items include examples; work item field updated to reference `iconix.config.yaml`; CI reference changed from "build" to "CI"
- `m1.md`: REQ rule now includes "those belong in ADRs"; removed "in Claude Code" from `/iconix-status` call; work item field updated
- `m2.md`: robustness rules checklist item now lists all four constraints explicitly; container-mapping path added; traceability example added; work item field updated
- `m3.md`: class model item clarified "not domain-model-only"; TC path added to test case item; typed attribute note expanded; "fix before merging" added; traceability example added; work item field updated
- `implementation.md`: affected UCs note added; "Reviewer will verify" added to SD call-order item; reviewer notes expanded; traceability note clarified; work item field updated

Changes:
- **`templates/git-integration/azure-devops/pull_request_templates/default.md`**
- **`templates/git-integration/azure-devops/pull_request_templates/m1.md`**
- **`templates/git-integration/azure-devops/pull_request_templates/m2.md`**
- **`templates/git-integration/azure-devops/pull_request_templates/m3.md`**
- **`templates/git-integration/azure-devops/pull_request_templates/implementation.md`**

## [0.9.40] — 2026-05-11

**Fix: four mismatches between README Project layout and actual kit.**

Audit of README.md against the actual kit revealed four discrepancies introduced when the
Project layout section was added in v0.9.39:

1. **`test-matrices/` removed** — the installer created this folder, the upgrade agent
   protected it, but no agent writes there. The Tester writes `test-matrix.md` at the
   project root, not inside this subfolder. Removed from `iconix-init`, `iconix-init.ps1`,
   and `iconix-upgrade.md`'s never-touch list.
2. **Artifact-directory labels corrected** — the subtitle "created empty at install" was
   wrong for eight directories (`reviews/`, `change-impact/`, `bug-reports/`,
   `edge-case-reports/`, `test-plan/`, `migration/`, `src/`, `tests/`) that are created
   on-demand by agents, not by the installer. Every directory now carries an `[install]`
   or `[agent]` label.
3. **`.github/pull_request_template.md` added** — the GitHub default PR template is
   installed by `iconix-init` (for `git.provider = github`) but was missing from the
   README layout tree.
4. **README's `.github/` comment text** was also missing the `pull_request_template.md`
   file reference, which is now corrected.

Changes:
- **`iconix-init`**: removed `test-matrices` from `mkdir -p`
- **`iconix-init.ps1`**: removed `"test-matrices"` from `$folders` array
- **`agents/iconix-upgrade.md`**: removed `test-matrices/` from "What you NEVER touch" list
- **`README.md`**: `[install]`/`[agent]` labels on all artifact directories; `pull_request_template.md` added to `.github/` tree

## [0.9.39] — 2026-05-11

**Docs: add full project layout section to README; add layout-maintenance rule to CLAUDE.md.**

New `## Project layout` section in README.md documents the complete directory structure
of a project after `iconix-init`: kit machinery (agents, commands, templates, CI scripts,
provider-specific git integration) and artifact directories organized by pipeline phase
(M1 requirements → M2 analysis → M3 detailed design → Phase 9 implementation → audit
trail, traceability, metrics, migration). CLAUDE.md sync rule extended from 2 to 3 items;
item 3 requires the Project layout section to be updated in the same change whenever
installer folders, agent output directories, template destinations, or git-integration
paths change.

Changes:
- **`README.md`**: new `## Project layout` section between Per-project configuration and Usage
- **`CLAUDE.md`**: sync rule extended to item 3 — Project layout maintenance triggers documented

## [0.9.38] — 2026-05-11

**Fix: four follow-on gaps in per-container stack support.**

- **Architect** Stack resolution section extended to cover `package-map.md` alongside `container-mapping` files; PDR checklist gains a package-map Effective stack gate; consistency between both files is now a stated requirement
- **Reviewer** check #7 test-framework extension mapping is now explicit (`xunit`/`nunit` → `.cs`, `junit` → `.java`, `pytest` → `.py`, `jest`/`vitest` → `.ts`/`.tsx`/`.js`/`.jsx`, `rspec` → `.rb`, `gotest` → `.go`); Gherkin and config files explicitly excluded
- **Traceability agent + concurrent-touch template**: fix stale filename `container-mapping/<UC>-mapping.md` → correct pattern `container-mapping/<PREFIX>-UC-XXX-containers.md` (pre-existing bug; would have caused concurrent-touch DB detection to silently find no files)
- **CI script** (`validate-traceability.sh`): new check 4 — changed `container-mapping/*.md` files must have a non-empty "Effective stack" column on every data row; emits `MISSING_STACK_COL` or `BLANK_STACK` violations

Changes:
- **`agents/iconix-architect.md`**: Stack resolution covers both container-mapping and package-map; PDR checklist item added for package-map Effective stack consistency
- **`agents/iconix-reviewer.md`**: check #7 test-framework → extension mapping table; `.feature`/`.json`/`.xml` excluded
- **`agents/iconix-traceability.md`**: filename pattern corrected
- **`templates/concurrent-touch-template.md`**: filename pattern corrected
- **`templates/git-integration/generic/validate-traceability.sh`**: check 4 added; header comment updated

## [0.9.37] — 2026-05-11

**Enhancement: complete per-container stack support across Reviewer, Traceability, Migration, and package-map template.**

Follow-on to v0.9.36. Closes the remaining gaps in polyglot stack support:

- **Reviewer** gains check #7 — flags `[DRIFT]` when source files are placed in a directory that doesn't match their container, or whose language extension mismatches the container's "Effective stack"
- **Traceability** gains validation check #16 — blank "Effective stack" cells in any `container-mapping/*` file are an M2 blocker
- **Migration** emits a "Suggested per-container stack overrides" YAML snippet in the survey report (both modes), so the Architect can paste detected per-container languages straight into `iconix.config.yaml` without re-deriving them
- **Package-map template** gains an "Effective stack" column and a matching quality check, keeping stack context consistent between the package map and container-mapping files

Changes:
- **`agents/iconix-reviewer.md`**: new check #7 — container placement and stack alignment
- **`agents/iconix-traceability.md`**: new validation check #16 — "Effective stack" completeness (M2 blocker)
- **`agents/iconix-migration.md`**: Phase 1 (both modes) now produces "Suggested per-container stack overrides" YAML snippet in the survey
- **`templates/architecture-package-map-template.md`**: "Effective stack" column added to Package list table; matching quality check added

## [0.9.36] — 2026-05-11

**Enhancement: per-container `stack.language` / `stack.test_framework` overrides in `iconix.config.yaml`.**

Polyglot projects (e.g., C# backend + TypeScript frontend) can now declare a `stack:`
sub-key on any container entry to override the top-level language and test framework for
that container. Developer and Tester agents resolve stack settings via two-level lookup:
container-level first, global fallback. The container-mapping template gains an
"Effective stack" column so the Architect documents the resolved stack per container,
giving Developer and Tester a single authoritative source.

Changes:
- **`templates/iconix.config.yaml`**: optional `stack:` sub-key on container entries; example on the `Frontend` container
- **`agents/iconix-architect.md`**: new `# Stack resolution` section; Architect resolves and writes the "Effective stack" column when producing container-mapping files; PDR checklist gains a non-empty "Effective stack" gate
- **`agents/iconix-developer.md`**: new `# Stack resolution` section; artifact lines updated to reference container-level resolution
- **`agents/iconix-tester.md`**: new `# Stack resolution` section; `bdd`/`bdd_framework` remain global; test plan automation-status line updated
- **`templates/container-mapping-template.md`**: "Effective stack" column added to Containers traversed table

## [0.9.35] — 2026-05-11

**Add `docs/iconix-simulation.html` — interactive pipeline state machine simulation.**

Self-contained HTML file (no dependencies) that animates all 22 steps of the ICONIX
pipeline: happy path, M1/M2/M3 gates, concurrent-touch conflict resolution, Phase 9
implementation loop with drift-check alternates, escalation, bug triage, and REQ change
flow. Each step highlights the active state(s), shows a description and artifact list,
and marks previously-visited states. Includes Play/Pause auto-advance and Prev/Next
step controls. Open directly in any browser — no server or build step required.

Changes:
- **`docs/iconix-simulation.html`**: new file

## [0.9.34] — 2026-05-11

**Fix: sequence-template.puml rewritten as a minimal renderable scaffold.**

Previous attempts at incremental fixes still hit version-specific PlantUML edge
cases. Rewrote the template following the same approach as robustness-template.puml:
minimal working diagram with advanced patterns (invoked UC, UI dependency, downstream
handoff) as commented-out blocks. All guidance moved to comments.

Changes:
- **`templates/sequence-template.puml`**: full rewrite — clean scaffold, advanced patterns commented out, traceability block in comments

## [0.9.33] — 2026-05-11

**Fix: sequence-template.puml still fails to preview — two remaining causes.**

(1) `note over` block contained `<<controller>>` etc. which PlantUML misparsed even
inside a note. Moved the class-model reference block to `'` comments instead.
(2) Unused `MVC` lifeline declaration commented out; some PlantUML versions reject
declared-but-never-messaged lifelines.

Changes:
- **`templates/sequence-template.puml`**: `note over` replaced with comment block; unused MVC lifeline commented out

## [0.9.32] — 2026-05-11

**Fix: sequence-template.puml fails to preview in VS Code.**

Three causes: (1) angle brackets `<...>` in group labels — PlantUML interprets these
as HTML markup and fails to parse; (2) em dashes `—` in message labels; (3) stereotype
with spaces `<<from PREFIX-UC-XXX Other-UC-Title>>`. All replaced with safe equivalents.

Changes:
- **`templates/sequence-template.puml`**: replace `<...>` in group labels with `[...]`, em dashes with `-`, and stereotype `<<from PREFIX-UC-XXX Other-UC-Title>>` with `<<from_PREFIX-UC-XXX>>`

## [0.9.31] — 2026-05-11

**Enhancement: iconix-migration now drafts `docs/architecture/package-map.md` during Phase 4b/5b.**

For migration (legacy code), the package structure already exists — the migration agent
now documents it rather than leaving it for the Architect to design from scratch. Phase 4b
drafts the package list, layers, responsibilities, and cross-package rules using robustness
classification; Phase 5b fills in the UC → package allocation table once UC-DRAFTs exist.
Both modes (graph-assisted and code-walking) produce the draft. File is skipped if it
already exists. Also added a C4 Level 3 cross-reference section to the architecture
template pointing at `package-map.md`.

Changes:
- **`agents/iconix-migration.md`**: Phase 4b (both modes) drafts `docs/architecture/package-map.md`; Phase 5b (both modes) fills in UC → package allocation; file added to idempotency check; output structure updated
- **`templates/system-architecture-template.md`**: added C4 Level 3 section cross-referencing `package-map.md`

No ICONIX methodology rule affected — tooling enhancement only.

## [0.9.30] — 2026-05-11

**Enhancement: iconix-migration now drafts `docs/architecture/system-architecture.md` during Phase 1.**

The migration agent already observes the information needed for the architecture doc
(entry points, layer clusters, outbound infrastructure, external systems) but
previously discarded it. It now writes a DRAFT `system-architecture.md` at the end
of Phase 1 in both graph-assisted and code-walking modes, using the new template
structure. The file is skipped if it already exists (human-authored docs are never
overwritten). Added to the idempotency check so re-runs respect human edits.

Changes:
- **`agents/iconix-migration.md`**: Phase 1 (both modes) produces draft `docs/architecture/system-architecture.md`; file added to idempotency check Step 3; output structure updated

No ICONIX methodology rule affected — tooling enhancement only.

## [0.9.29] — 2026-05-11

**Add `system-architecture-template.md` — scaffold for the canonical architecture doc.**

The `architecture.canonical_doc` path in `iconix.config.yaml` had no template,
leaving users without guidance on what to write. Added a C4-flavoured template
covering Context, Containers table, Container interactions, External systems,
Architectural constraints, Scalability/deployment notes, and Open questions.

Changes:
- **`templates/system-architecture-template.md`**: new template
- **`iconix-init`** / **`iconix-init.ps1`**: template copied to `docs/iconix/templates/`; also seeded to `docs/architecture/system-architecture.md` on fresh install (guarded — skipped if file already exists)
- **`templates/iconix.config.yaml`**: added comment on `canonical_doc` pointing to the template
- **`agents/iconix-architect.md`**: agent now tells the user to copy the template if the file is missing
- **`README.md`**: added the new template to the directory listing

No ICONIX methodology rule affected — tooling/documentation gap closure only.

## [0.9.28] — 2026-05-11

**Enhancement: three-stage confirmation wizard with navigation and final submit.**

Extended the confirmation protocol with two new capabilities: the user can
navigate between items at any point using `edit N` / `back` to change a previous
answer, and after all items are confirmed a final summary is shown requiring an
explicit `submit` before anything is executed.

Changes:
- **`agents/iconix-orchestrator.md`**: Rewrote `# Confirmation protocol` as a
  three-stage wizard. Stage 1: overview list + item 1. Stage 2: sequential
  confirmation with navigation table (`yes`, `<edit>`, `edit N`, `back`). Stage 3:
  final summary block, waits for `submit`; `edit N` loops back to Stage 2.
  Rule added: nothing executes until `submit`.
- **`commands/iconix-next.md`**: Updated confirmation UX rule to reference the
  three-stage wizard and the `submit` requirement.

No ICONIX methodology rule affected — UX/interaction protocol only.

## [0.9.27] — 2026-05-11

**Fix: confirmation stops bundled into one response — user could not confirm each item separately.**

The orchestrator had multiple STOP points but no rule to prevent Claude from
grouping all confirmations into a single "yes/no for everything" message.

The correct UX: show all pending confirmations as a numbered list upfront so
the user has the full picture, then confirm each item individually in separate
replies — one item per response, one reply per item.

Changes:
- **`agents/iconix-orchestrator.md`**: Added `# Confirmation protocol` section.
  Two-part pattern: Part A shows all items as a numbered overview list; Part B
  confirms each item one at a time, ending the response after each until the
  user replies. Rules: always show all items upfront, one confirmation per
  response, each item requires its own reply, edits applied before proceeding.
- **`commands/iconix-next.md`**: Replaced one-question-at-a-time rule with the
  matching "show full list, confirm each separately" rule.

No ICONIX methodology rule affected — UX/interaction protocol only.

## [0.9.26] — 2026-05-11

**Fix: Phase 9.4 auto-opened PR and listed "Merge to main" with no confirmation.**

Both are consequential, externally visible actions. PR creation is visible to
teammates and triggers CI; merge to main is irreversible.

Changes:
- **`agents/iconix-orchestrator.md`**: Rewrote Phase 9.4 as 5 explicit steps:
  (1) STOP — Git agent prints PR details, waits for user confirmation;
  (2) open draft PR after approval;
  (3) STOP — wait for user to confirm CI green + PR approved;
  (4) print merge command for user to run manually — never auto-merge;
  (5) exit bookkeeping after user confirms merge done.
- **`iconix-state-machine.puml`**: Updated Phase9_4 label to show the two STOP points.
- **`README.md`**: Updated Phase 9.4 description in the implementation loop diagram.

No Rosenberg rule affected — kit infrastructure extension.

## [0.9.25] — 2026-05-11

**Fix: feature branch never created in the pipeline — added branch creation as Phase 0.**

`branch-conventions.md` stated "Created at M1 entry" but the orchestrator never
dispatched the Git agent to do it. Phase 9.1 assumed the branch existed but nothing
created it. All phases ran on whatever branch was currently active.

Changes:
- **`agents/iconix-orchestrator.md`**: Added step 0 to the phase order list; added new
  `# Phase entry — branch creation protocol` section (Git agent suggests
  `feature/UC-XXX-<slug>` → STOP for user confirmation → `git checkout -b`); updated
  Phase 9.1 to reference the already-existing branch and add a Git agent branch
  validation check before dispatching Developer + Tester.
- **`iconix-state-machine.puml`**: Added `BranchCreate` state between `Idle` and
  `Requirements`.
- **`README.md`**: Added Git Agent step to the `/iconix-next` pipeline diagram.

No Rosenberg rule affected — kit infrastructure extension.

## [0.9.24] — 2026-05-11

**Fix: /iconix-next missing confirmation stops at M1 and M2.**

The command said "stop before any milestone gate" but that was vague enough
that M1 and M2 were being auto-passed. Only the M3→Phase 9 transition
reliably paused because dispatching developers and creating branches gave
Claude a natural signal to confirm.

Changes:
- **`commands/iconix-next.md`**: Replaced the vague gate instruction with an
  explicit 4-step gate protocol: run Traceability → STOP → print gate name
  with `## Milestone N — waiting for approval` header → wait for explicit
  user approval. Protocol applies equally to M1, M2, and M3.

No ICONIX methodology rule affected — behavioral enforcement fix only.

## [0.9.23] — 2026-05-10

**Fix: phase9-cycles/UC-XXX-cycle.md never created in normal pipeline flow.**

`iconix-orchestrator.md` Phase 9 routing had the cycle log referenced only
as `Optional: append final entry … if the team uses cycle logs` at 9.4. No
sub-state created the file, no sub-state appended iteration rows.

Changes:
- **9.1**: Orchestrator now creates `phase9-cycles/UC-XXX-cycle.md` from
  `templates/phase9-cycle-template.md` with UC metadata pre-populated.
- **9.2**: Orchestrator appends one iteration-log row after each Reviewer
  verdict before routing to 9.3 or 9.4.
- **9.4**: Replaced `Optional: append final entry` with an explicit step to
  fill the `## Exit` section (final verdict, merge commit, iteration count,
  cap flag, drift patterns).
- **Template header**: Replaced "Optional artifact — skip if not needed"
  with a description of the automatic lifecycle (created at 9.1, rows at
  9.2, Exit at 9.4).

No Rosenberg rule row affected — kit extension artifact.

## [0.9.22] — 2026-05-10

**Fix: test-matrix.md never created in normal pipeline flow.**

`iconix-tester.md` listed `test-matrix.md` as an artifact it produces and
referenced it in Phase 9 update paths and coverage gates — but contained no
instruction to *create* the file during Phase 7 (after first TC batch). The
coverage-gates checklist said "run before release", not "before M3 gate",
so agents treated it as a final validation rather than a production trigger.

Changes:
- Added `# Test matrix lifecycle` section to `iconix-tester.md` with explicit
  **create** (Phase 7, first UC batch), **extend** (each additional UC), and
  **update** (Phase 9 / bug-fix) steps.
- Renamed coverage-gates heading to "run before M3 gate".
- Updated Ch12 #5 row in `docs/iconix/iconix-process-reference.md` noting the
  fix and clarifying creation ownership. No status shift (✅ was aspirational;
  now correctly enforced).

Theory audit: Ch12 #5 "Use a traceability matrix". PDF not read (gitignored);
matrix row is authoritative for this correction.

## [0.9.21] — 2026-05-10

Round 8 — first **real Phase 9** forcing-function walkthrough across
all three new Reviewer modes introduced in v0.9.8 (Pre-merge drift,
Bug-fix verification, Type 2 closure). Walked through the modes end-
to-end on hypothetical PR + bug-flow scenarios for BS-UC-001:
- Sub-round 8a — Greenfield Phase 9 (9.1 → 9.2 → 9.4) exercising
  Pre-merge drift mode
- Sub-round 8b — Type 1 bug flow (triage → fix → Bug-fix verification)
- Sub-round 8c — Type 2 bug flow (triage → REQ change flow → Type 2
  closure)

**Nine issues** found across the three modes. Slightly fewer than
M3 Tester (10) because the Reviewer's existing `# What you check`
infrastructure (6 categories) absorbed some surface that would
otherwise have been finding territory. Confirms the v0.9.20 pattern:
shipped infrastructure correlates inversely with finding count.

Pattern continues:
  - M1 PO:        prompt 13 + real 7  (v0.9.10/11 + v0.9.15)
  - M2 Analyst:   prompt 8  + real 6  (v0.9.13 + v0.9.17)
  - M2 Architect: prompt 10 + real 10 (v0.9.14 + v0.9.18)
  - M3 Developer: prompt 0  + real 12 (v0.9.19)
  - M3 Tester:    prompt 0  + real 10 (v0.9.20)
  - Phase 9:      prompt 0  + real 9  (v0.9.21) <-- this round

Nine fixes, three groups + one cross-cutting:

### Group A — Pre-merge drift mode (3 fixes)

  M3-Phase9-#1 `[INFO]` finding tag had no documentation; producing
        the 8a review I had to invent it. Fix: added formal severity
        table — `[DRIFT]` / `[TRACEABILITY]` / `[NFR]` are blocking;
        `[INFO]` is advisory and can produce APPROVE / APPROVE WITH
        NOTES.

  M3-Phase9-#2 `## Bug triage` section appeared awkwardly in non-bug
        Pre-merge reviews. Fix: section now explicitly conditional
        — included only when invoked via `/iconix-bug` (Bug triage
        mode); omitted in Pre-merge drift / Bug-fix verification /
        Type 2 closure modes. Disambiguation table added.

  M3-Phase9-#3 phase9-cycle template's "Reviewer verdict" column
        accepted free text. Fix: standardized to the four discrete
        tokens (APPROVE / APPROVE WITH NOTES / REQUEST CHANGES /
        BLOCK MERGE) at start of cell — machine-readable for
        iconix-metrics to compute Phase 9 iteration-count
        distributions per UC.

### Group B — Bug-fix verification mode (2 fixes)

  M3-Phase9-#4 The mode didn't say WHO populates the bug report's
        `## Closure` section. The bug-report template's wording
        ("Filled in by the Reviewer after triage") predates v0.9.8
        and was wrong post-v0.9.8. Fix: bug-report template now
        explicitly distinguishes Traceability (filled at triage) vs
        Closure (filled at verification/closure); Bug-fix
        verification mode step 5 now mandates populating the bug
        report's Closure section, not just the verification report.

  M3-Phase9-#5 Mode lacked regression-sweep guidance. Fix: new
        step 3 requires confirming the Tester's regression sweep
        result; if no shared classes (single-UC fix), state that
        explicitly. Silent skipping no longer allowed.

### Group C — Type 2 closure mode (3 fixes)

  M3-Phase9-#6 (combined with #4) Bug-report template's Traceability
        and Closure sections didn't distinguish triage-time vs
        verification/closure-time ownership. Fix: explicit "Filled
        by..." annotations on each section; empty Closure is now an
        auditable signal ("bug filed but not yet verified closed");
        section heading must NOT be deleted.

  M3-Phase9-#7 Closure schema missing `Driven by CI report:` field.
        Fix: added to the closure schema in Type 2 closure mode AND
        in the bug-report template — preserves the audit chain
        "what triggered this REQ change" on the closed bug report.

  M3-Phase9-#8 Where to post the closure verdict was unspecified.
        Fix: new "Where to post the closure verdict" sub-section —
        Type 2 closure runs AFTER the Implementation PR has merged;
        the verdict is posted as a comment on THAT SAME PR (not a
        separate PR). The bug-report file's updated Closure section
        is the durable record.

### Group D — Cross-cutting (1 fix)

  M3-Phase9-#9 Phase 9 routing had no escalation path for "Type 1
        fix attempt reveals it's actually Type 2." Naïve handling
        forced the Reviewer to either approve a still-broken fix
        or REQUEST CHANGES forever (looping inside the cap). Fix:
        new `RE-TRIAGE` recommendation token in Bug-fix
        verification mode (alongside APPROVE / REQUEST CHANGES) —
        Orchestrator routes back to Bug triage with the failed
        Type 1 fix attempt as new triage evidence. The in-the-wild
        case where a bug looks like code but turns out to be design.

Methodology audit per CLAUDE.md: methodology-surface change
(Reviewer rules + bug-report template + phase9-cycle template).
All cited rules already approved; v0.9.21 enriches kit-location
citations and closes the audit-trail gap on the bug-report's
Closure ownership. No status shifts. Cited Ch11 #1 (Model Update
at every gate), Ch10 #9 (if coding reveals design wrong, change
it AND review the process — Type 2 closure is the "review the
process" half), Ch11 #5 (follow up review with action points).

Cumulative: 11 forcing-function rounds, 91 issues fixed
(13+8+10+5+7+6+1[v0.9.16]+10+12+10+9). Phase 9 (the post-CDR
implementation loop) is now real-run-tested. Remaining real-run
rounds: `/iconix-metrics` real run (Round 9), real
`/iconix-upgrade` end-to-end (Round 10).

### Changed
- `agents/iconix-reviewer.md`:
  - `# Output format` adds an `[INFO]` example finding,
    finding-tag severity table, conditional bug-triage rule
    (M3-Phase9-#1, #2)
  - `# Bug-fix verification mode` adds regression-sweep step
    (M3-Phase9-#5), Closure-population step (M3-Phase9-#4),
    `RE-TRIAGE` recommendation (M3-Phase9-#9)
  - `# Type 2 closure mode` adds `Driven by CI report:` field
    (M3-Phase9-#7) and "Where to post the closure verdict"
    sub-section (M3-Phase9-#8)
- `templates/bug-report-template.md` — Traceability vs Closure
  ownership distinguished; explicit "Filled by..." annotations;
  Closure schema expanded with `Driven by CI report:` and
  `Drift closed:` fields (M3-Phase9-#4, #6, #7)
- `templates/phase9-cycle-template.md` — Reviewer-verdict column
  standardized to discrete tokens with format rule (M3-Phase9-#3)
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.21 with the Round-8-Phase-9 audit summary

## [0.9.20] — 2026-05-10

Round 7 — first **real M3 Tester** forcing-function run.
Followed the v0.9.13 Tester prompt against BS-UC-001 + BS-RB-001
+ my fresh BS-SD-001 + class model + container-mapping +
nfr-annotations to produce fresh test plan + per-course TCs +
per-controller unit TCs. Diffed against the example's 7 TCs +
test plan + sampled BS-TC-001 (system, basic) and BS-TC-002
(unit, alt-D) for code-level structure.

**Ten issues** found. Slightly less than M3 Developer (12)
because the Tester had two existing templates (`test-case-template`,
`test-plan-template`) absorbing some surface; Developer had only
one (`sequence-template`). **Confirms: shipped templates correlate
inversely with finding count.** Pattern continues:

  - M1 PO:        prompt 13 + real 7  (v0.9.10/11 + v0.9.15)
  - M2 Analyst:   prompt 8  + real 6  (v0.9.13 + v0.9.17)
  - M2 Architect: prompt 10 + real 10 (v0.9.14 + v0.9.18)
  - M3 Developer: prompt 0  + real 12 (v0.9.19)
  - M3 Tester:    prompt 0  + real 10 (v0.9.20) <-- this round

Ten fixes, three groups:

### Group A — Coverage strategy / rule contradicts example (2 fixes)

  M3T-R-#1 "One test per controller" was a mandatory rule but the
        example BS-UC-001 has 11 controllers and only 7 TCs total
        — many controllers have NO dedicated unit TC. Fix:
        reworded to "every controller exercised by ≥1 TC (unit OR
        system); unit preferred for non-trivial logic, system-
        transitive acceptable for orchestration steps." The
        example's strategy is now the documented strategy.

  M3T-R-#2 TC template's `Robustness controller:` field was
        SINGULAR; example uses `Robustness controllers exercised:`
        (plural, comma-separated). Fix: template renamed and
        reformatted; one TC may exercise multiple controllers.

### Group B — Implementation surface missing from templates (4 fixes)

  M3T-R-#3 TC template had NO `## Implementation note` section,
        but every example TC has runnable code (60+ lines of C#
        per TC). The biggest gap of this round. Fix: new
        `## Implementation note (<stack> + <test framework>, per
        <ADR>)` section in the TC template with explicit guidance:
        cite stack, test framework, ADRs, infrastructure
        dependencies. The example's runnable code blocks finally
        have a home in the kit. Closes the gap between TC-as-spec
        and TC-as-runnable-test.

  M3T-R-#4 Test-plan template had no Test-framework / dependencies
        section. Example's tests reference WebApplicationFactory,
        Testcontainers, NSubstitute, Reqnroll — none documented.
        Fix: new §6 "Test framework / dependencies" with rows for
        primary framework, mocking lib, integration infra, BDD
        framework (when applicable), test data builders, DB test
        doubles, HTTP/browser automation. Includes guidance for
        the per-TC BDD convention (BDD scoped to acceptance tests
        only).

  M3T-R-#6 `edge-case-reports/UC-XXX-edge-cases.md` declared as
        Tester output; no template. Fix: new
        `templates/edge-case-report-template.md` covering all 7
        edge-case families with one row per family — covering TC
        OR documented waiver. Silent omission no longer possible.

  M3T-R-#7 `test-matrix.md` declared as Tester output; no template.
        Fix: new `templates/test-matrix-template.md` with REQ↔UC↔TC
        coverage table, superseded-TC ledger, orphan/gap audit.
        `iconix-metrics` will parse Pass/Fail/Skip from this
        matrix.

### Group C — Convention / lifecycle ambiguities (4 fixes)

  M3T-R-#5 Per-TC BDD when project default is non-BDD was
        undocumented. Example has `bdd: false` in config but
        BS-TC-101 uses Reqnroll. Fix: new TC `## Type` value
        `acceptance-bdd` for stakeholder-signed acceptance TCs
        using Gherkin even when project default is xUnit. Tester
        agent prompt now formalizes the convention; test-plan §6
        documents the framework scope; `features/UC-XXX.feature`
        artifact rule updated.

  M3T-R-#9 Acceptance TCs in Gherkin format don't fit the
        template's two-column Steps/Expected mirror. Fix:
        template's Steps section now allows Given/When/Then prose
        when `## Type: acceptance-bdd`; Expected may be empty
        (Then clauses live inside Steps).

  M3T-R-#10 Regression TC's `Supersedes TC:` lifecycle was
        unspecified. Example BS-TC-021 supersedes BS-TC-003 but
        TC-003's file is still present and unmarked. Fix: new
        `## Status` field on TC template (`active` /
        `superseded by TC-XXX` / `retired`); Tester agent's new
        `# Superseded TC lifecycle` section formalizes the
        keep-and-mark convention; test-matrix template includes a
        "Superseded TC ledger" section.

  M3T-R-#12 `## Edge case family` was mandatory but always `n/a`
        for basic-course TCs. Fix: section made conditional —
        include only if the TC tests one of the edge-case
        families; omit entirely otherwise.

Methodology audit per CLAUDE.md: methodology-surface change. All
cited rules already approved; v0.9.20 enriches kit-location
citations and closes a major template-coverage gap. No status
shifts. Cited Ch12 Top 10 (test-design rules), Ch12 #7
(test-first thinking), Ch11 #6 (gather data; build boilerplate
checklists — extended to the test-matrix template's superseded-TC
ledger and orphan/gap audit).

Cumulative: 10 forcing-function rounds, 82 issues fixed
(13+8+10+5+7+6+1[v0.9.16]+10+12+10).

### Added
- `templates/edge-case-report-template.md` — per-UC edge-case
  enumeration with one row per of the 7 families; covering TC
  OR documented waiver. Includes coverage summary at the bottom.
- `templates/test-matrix-template.md` — living REQ↔UC↔TC matrix
  with status legend (Pass / Fail / Skip / Pending / Superseded),
  superseded-TC ledger, and orphan / gap audit (orphan TCs,
  uncovered UCs, stale automation entries).

### Changed
- `templates/test-case-template.md` — substantial rewrite:
  - New `## Type` value `acceptance-bdd` (M3T-R-#5)
  - New `## Status` field for superseded TCs (M3T-R-#10)
  - `Robustness controller:` → `Robustness controllers exercised:`
    (plural list) (M3T-R-#2)
  - Steps section accepts Given/When/Then for acceptance-bdd
    (M3T-R-#9)
  - `## Edge case family` made conditional (M3T-R-#12)
  - New `## Implementation note (<stack> + <test framework>, per
    <ADR>)` section with code block (M3T-R-#3)
- `templates/test-plan-template.md` — new §6 "Test framework /
  dependencies" with 7 layer rows (M3T-R-#4)
- `agents/iconix-tester.md`:
  - ICONIX rules reworded — controller-coverage rule now describes
    the two-path strategy (unit-preferred vs system-transitive)
    (M3T-R-#1)
  - New `# Per-TC BDD convention` section (M3T-R-#5)
  - New `# Superseded TC lifecycle` section (M3T-R-#10)
  - `# Artifacts you produce` updated with template references
    for all 5 outputs
  - `# Test case template` section expanded with field-by-field
    guidance keyed to the new template structure
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers copy the 2 new templates to `docs/iconix/templates/`.
- `.github/workflows/validate.yml` — smoke test asserts the 2 new
  templates are installed.
- `README.md` — 2 new templates added to the directory listing.
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.20 with the Round-7-real audit summary.

## [0.9.19] — 2026-05-10

Round 6 — first **real M3 Developer** forcing-function run.
Followed the v0.9.13 Developer prompt against my v0.9.17 fresh
BS-RB-001 + the example's analyst-refined domain model + my
v0.9.18 fresh container-mapping + BS-ADR-001. Mentally produced
fresh BS-SD-001 + class model + code skeleton structure; diffed
against `08-BS-SD-001-...example.puml`.

**Twelve issues — largest finding count of any round.** Two
reasons: (1) the Developer agent had **zero prior prompt review**,
so every issue is net-new; (2) the Developer integrates heavily
with v0.9.10–v0.9.18 upstream changes, surfacing many integration
gaps the upstream-only prompt review couldn't see.

Pattern continues:
  - M1 PO:        prompt 13 + real 7  (v0.9.10/11 + v0.9.15)
  - M2 Analyst:   prompt 8  + real 6  (v0.9.13 + v0.9.17)
  - M2 Architect: prompt 10 + real 10 (v0.9.14 + v0.9.18)
  - M3 Developer: prompt 0  + real 12 (v0.9.19) <-- this round

Twelve fixes, three groups:

### Group A — SD-rendering rules (3 fixes)

  M3D-R-#1 No rule for representing invoked UCs on the SD. The
        RB has `usecase` nodes (v0.9.13); the SD didn't have an
        equivalent. Fix: new SD-rendering rule — render as
        synthetic boundary lifeline + explanatory note describing
        the framework mechanism (e.g., cookie auth challenge,
        OAuth consent screen). Fallback: `note over` block when
        framework hides the invocation.

  M3D-R-#3 No rule for framework-helper lifelines. The example
        introduces `MVC ModelBinder + ModelState` as a lifeline;
        kit didn't say when. Fix: new heuristic — include when
        the framework's behavior maps to ≥1 RB controller; omit
        for trivial forwarding (DI resolution, routing).

  M3D-R-#4 v0.9.15's three Invokes sub-categories had no SD-level
        rendering rules. Fix: dedicated section mirroring the RB
        rules at SD level. UI dependencies → `<<from PREFIX-UC-
        XXX>>` stereotype on lifeline; downstream consumers →
        lifeline at right edge with dashed `..>` from producing
        entity. The example's BS-SD-001 is missing the Moderator
        downstream-consumer rendering — that's now flagged as
        SD-RB drift.

### Group B — Template / convention gaps (4 fixes)

  M3D-R-#6 Sequence template used generic `User` actor + bare
        `ScreenName` placeholders, violating PO actor rules and
        unrepresentative of real SDs. Fix: complete rewrite with
        stack-anchored multi-line labels (`\n` syntax),
        Razor-View paths, EF Core annotations, repository-pattern
        lifelines. Demonstrates rule 8 (design patterns visible
        on SD) instead of leaving it to readers.

  M3D-R-#7 No template for `class-model.puml`. Developer declared
        it as output; nothing existed. Same gap pattern as
        Architect pre-v0.9.14 (4 of 5 outputs untemplated). Fix:
        new `templates/class-model-template.puml` — distinct
        from `domain-model.puml` (entities only, attributes only)
        because the class model is the DETAILED static model
        (entities + DI interfaces + repositories + orchestrators
        with attributes AND operations). Six rules in the header,
        stack stereotypes (`<<entity>>`, `<<controller>>`,
        `<<repository>>`, `<<service>>`, `<<value>>`,
        `<<external>>`), interface↔implementation pairs.

  M3D-R-#8 No template for `cdr-report.md`. Same gap as v0.9.18
        milestone-report. Fix: new `templates/cdr-report-template.md`
        — per-UC M3 readiness report with SD↔RB-controller coverage
        table, lifelines-introduced-beyond-domain-model
        justification table, SD-rendering-rule mirror checks,
        cross-cutting allocation summary, code skeleton paths
        table, full CDR readiness checklist, open questions for
        the Tester running in parallel.

  M3D-R-#11 Sequence template didn't demonstrate design-pattern
        rendering. Rule 8 says "show patterns"; template didn't
        show how. Fix: rewrite (combined with M3D-R-#6) includes
        Repository (`IBookRepository` + `EfBookRepository`), DI
        interface (`ICurrentUserService`), framework controller
        as orchestrator lifeline.

### Group C — Allocation / structure rules (5 fixes)

  M3D-R-#2 "Controller" name collision (ICONIX RB controller vs
        framework controller class). Fix: rule 2 expanded with
        explicit name-collision warning. RB controllers become
        messages (logical actions); framework controllers
        (MVC controller, Spring controller, etc.) become
        orchestrator lifelines. The framework controller
        receives or initiates many RB-controller-derived
        messages.

  M3D-R-#5 Rule for DI interfaces vs domain classes was unclear.
        Architectural / DI interfaces (e.g., `ICurrentUserService`)
        are NOT domain classes; they appear as lifelines when
        the container-mapping allocates behavior to them. Fix:
        rule 4 expanded — DI interfaces don't violate the
        no-invent-classes rule but DO require justification (in
        class-model annotation, SD note, or cdr-report).

  M3D-R-#9 Code skeleton paths didn't align with v0.9.14
        package-map. Naive run produces `src/csharp/Class.cs`;
        real .NET solutions need `src/Bookstore.Web/Controllers/Class.cs`.
        Fix: new section "Code skeleton paths align with the
        architecture package map" — every source file's directory
        name MUST match a package row in `docs/architecture/
        package-map.md`. Files placed under non-package-map
        directories are flagged as architectural drift by the
        Reviewer.

  M3D-R-#10 Behavior allocation heuristic didn't address
        cross-cutting concerns. "Information expert" works for
        domain ops; auth lives elsewhere (controller `[Authorize]`,
        not on `CustomerSession`). Fix: explicit override —
        cross-cutting concerns listed in container-mapping's
        "Cross-cutting concerns" section override the
        information-expert default. Connects v0.9.14's
        cross-cutting section to the Developer's allocation rule.

  M3D-R-#12 Rule 6 "stable SD" was vague — no concrete signal.
        Fix: 6 explicit signals required — every RB controller
        has ≥1 message; every message has an allocated class;
        every UC course has its own group block; class-model
        annotation block filled in; `class-model.puml` exists;
        no Phase-9 commits yet.

CDR readiness checklist expanded to enforce all new rules
(11 items, up from 6).

Methodology audit per CLAUDE.md: methodology-surface change.
All cited rules already approved; v0.9.19 enriches kit-location
citations and closes a major template-coverage gap. No status
shifts. Cited Ch8 Top 10 (sequence diagrams and behavior
allocation), Ch9 CDR, Ch10 Implementation #1 (alternate courses),
Ch11 #6 (cross-cutting concerns).

Cumulative: 9 forcing-function rounds, 72 issues fixed
(13+8+10+5+7+6+1[v0.9.16]+10+12).

### Added
- `templates/class-model-template.puml` — detailed static model
  template; entity / controller / repository / service / value /
  external stereotypes; interface↔implementation pairs; six
  inline rules. Distinct from `domain-model-initial-template.puml`
  (which has attributes only and is the project glossary).
- `templates/cdr-report-template.md` — per-UC M3 readiness
  report. SD↔RB-controller coverage table, lifeline
  justifications, SD-rendering-rule mirror checks, cross-cutting
  allocation summary, code skeleton paths, full CDR checklist,
  Tester awareness section.

### Changed
- `agents/iconix-developer.md` — substantial overhaul:
  - Rule 2 expanded with controller name-collision warning
    (M3D-R-#2)
  - Rule 4 expanded for DI interfaces / Application-layer types
    (M3D-R-#5)
  - Rule 6 "stable SD" criteria made concrete (M3D-R-#12)
  - Behavior allocation heuristics include cross-cutting override
    (M3D-R-#10)
  - New section `# SD-level rendering rules` (M3D-R-#1, #3, #4)
  - New section `# Code skeleton paths align with the
    architecture package map` (M3D-R-#9)
  - CDR readiness checklist expanded from 6 to 11 items
- `templates/sequence-template.puml` — full rewrite with
  stack-anchored multi-line lifelines, repository pattern, DI
  interface, framework-controller orchestrator, downstream
  consumer dashed-arrow demonstration, UI-dependency
  stereotype demonstration, invoked-UC synthetic-boundary +
  note pattern (M3D-R-#6, M3D-R-#11)
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers copy the 2 new templates to `docs/iconix/templates/`.
- `.github/workflows/validate.yml` — smoke test asserts the
  2 new templates are installed.
- `README.md` — 2 new templates added to the directory listing.
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.19 with the Round-6-real audit summary.

## [0.9.18] — 2026-05-10

Round 5 — first **real M2 Architect** forcing-function run.
Followed the v0.9.14 Architect prompt to actually produce all 5
Architect artifact categories for BS-UC-001 (container-mapping,
nfr-annotations, NFR catalog, package-map, integration-surface),
then diffed against the example's BS-ADR-001 (the only Architect
artifact the example ships) plus the stack info in
`iconix.config.example.yaml`.

**Ten issues** only visible by producing artifacts — the largest
real-run finding count yet, matching v0.9.14's prompt-review count.
Architect templates were brand-new in v0.9.14 and untested under
real input; this run exercises all 5 of them at once.

Pattern continues:
  - M1 PO: prompt review 13 + real run 7 (v0.9.10/11 + v0.9.15)
  - M2 Analyst: prompt review 8 + real run 6 (v0.9.13 + v0.9.17)
  - M2 Architect: prompt review 10 + real run 10 (v0.9.14 + v0.9.18)

Ten fixes:

  M2A-R-#1 Example pre-dates v0.9.14 catalog template (NFRs are in
        config comments instead of `docs/nfr-catalog.md`). Known
        retrofit gap; deferred to example refresh.

  M2A-R-#2 Container-mapping testability column doesn't model
        "indirect seam via upstream container" (e.g., Database
        tested through Infrastructure adapter). Fix: explicit
        `(out of scope — covered via <upstream-container>'s seam)`
        convention added to template's testability values list.

  M2A-R-#3 NFR applicability duplicated across catalog ↔
        container-mapping ↔ nfr-annotations with no consistency
        check. Fix: new Traceability check #15 — per-UC NFR-list
        match between container-mapping and nfr-annotations is an
        M2 blocker. Closes the duplication trap.

  M2A-R-#4 nfr-annotations "Out-of-scope NFRs" framing biased
        toward expecting exclusions. For small catalogs, all NFRs
        usually apply; for large regulatory/security suites,
        explicit out-of-scope is the common case. Reworded to be
        size-aware.

  M2A-R-#5 package-map template has no convention for cross-team /
        infra-owned containers (e.g., PendingReviewsQueue owned by
        INFRA-88). Fix: new `Infrastructure (external)` layer
        marker; external packages exempt from cross-package /
        architecture-test rules.

  M2A-R-#6 integration-surface "Bidirectional integrations"
        section almost always empty for typical UCs. Fix: moved to
        commented-out optional block; uncomment-and-fill only if
        actually needed. Same pattern as v0.9.13's Alternate Course
        handling.

  M2A-R-#7 container-mapping "Open architectural questions"
        section had unclear format. Fix: standardized to
        `<question>. [Proposed ADR-XXX]` so future Traceability
        checks can mechanically validate the link.

  M2A-R-#8 nfr-catalog `Owner:` field couldn't model split
        ownership (PO defines target, Architect enforces). Common
        in regulated environments. Fix: split into `Defined by:`
        and `Enforced by:` fields.

  M2A-R-#9 integration-surface had a redundant `Failure handling`
        column AND a per-touchpoint failure-modes sub-section.
        Fix: dropped the column; kept the prose-friendly
        sub-sections. Failure handling needs prose, not keywords.

  M2A-R-#10 No template for the M2 milestone report (Traceability
        produces these but format was inline-prompt-only — same
        gap Architect had pre-v0.9.14). Fix: new
        `templates/milestone-report-template.md` formalizing
        gate-specific checks (M1/M2/M3 sub-sections), the
        machine-readable `Recommendation` token (`READY` /
        `NOT READY` — parsed by `iconix-metrics` for
        `gate_failure_rate`), and concurrent-touch summary
        section. Traceability agent's inline format pointer now
        delegates to this template.

Methodology audit per CLAUDE.md: methodology-surface change
(template + Traceability validation rule additions). All cited
rules already approved; v0.9.18 enriches kit-location citations
and closes the per-UC NFR-consistency gap. No status shifts.
Cited Ch7 Top 10 (architecture decisions, cross-cutting concerns,
testability seams), Ch6 PDR, Ch4 #5 (REQ traceability — extended
via NFR-list check #15).

Cumulative: 8 forcing-function rounds, 60 issues fixed
(13+8+10+5+7+6+1[v0.9.16]+10). Real-run methodology continues to
match or exceed prompt-review counts.

### Added
- `templates/milestone-report-template.md` — M1/M2/M3 readiness
  format. Machine-readable Recommendation token; gate-specific
  check sub-sections; M2 concurrent-touch summary. Subsumes the
  inline format previously in `iconix-traceability.md`.

### Changed
- `templates/container-mapping-template.md`:
  - Testability seam values list adds `(out of scope — covered
    via <upstream-container>'s seam)` for indirect seams (M2A-R-#2)
  - Open architectural questions section formalized to
    `<question>. [Proposed ADR-XXX]` format with usage example
    (M2A-R-#7)
- `templates/nfr-annotations-template.md` — Out-of-scope NFRs
  section reworded to be size-aware (M2A-R-#4)
- `templates/nfr-catalog-template.md` — `Owner:` field split into
  `Defined by:` + `Enforced by:` for split-ownership NFRs
  (M2A-R-#8)
- `templates/architecture-package-map-template.md`:
  - Package list table gains `Infrastructure (external)` example
    row + Layer-column note explaining the convention (M2A-R-#5)
  - Quality checks add the external-package coverage check and
    the architecture-test exclusion check
- `templates/integration-surface-template.md`:
  - Outbound integrations table drops the `Failure handling`
    column (M2A-R-#9)
  - Bidirectional integrations section moved to a commented
    optional block (M2A-R-#6)
- `agents/iconix-traceability.md`:
  - New validation check #15 — per-UC NFR-list consistency
    between container-mapping and nfr-annotations is an M2 blocker
    (M2A-R-#3)
  - `# Milestone gate report format` section now delegates to
    `templates/milestone-report-template.md` instead of carrying
    the inline format (M2A-R-#10)
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers copy `milestone-report-template.md` to
  `docs/iconix/templates/`.
- `.github/workflows/validate.yml` — smoke test asserts the new
  template is installed.
- `README.md` — `milestone-report-template.md` added to the
  templates listing.
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.18 with the Round-5-real audit summary.

## [0.9.17] — 2026-05-10

Round 4 — first **real M2 Analyst** forcing-function run. Followed
the v0.9.13 Analyst prompt to actually produce a fresh BS-RB-001
robustness diagram from BS-UC-001 + the PO-only initial domain
model, then diffed against the example's RB-001. **Six issues**
only visible by producing the diagram — net-new findings prompt
review couldn't catch.

The pattern from v0.9.15 holds: prompt-review of M2 Analyst
(v0.9.13) found 8 issues; real run added 6 more. Real production
keeps surfacing things prompt review missed.

Six fixes:

  R4-#1 Example RB violates v0.9.13's verb-led controller rule —
        uses question-form names like `Is user logged in?`, `Is
        Book Review length OK?`. Methodologically wrong (the
        v0.9.13 rule says controllers are *actions*, not
        *predicates*). Known limitation: example refresh deferred;
        v0.9.17 keeps the rule and notes the example needs retrofit.

  R4-#2 Analyst rules silent on rendering v0.9.15's `UI
        dependencies (page/component reuse)` sub-field. Both my
        run and the example drew reused pages identically to
        UC-owned pages — visually indistinguishable. Fix: new
        Analyst section `# Rendering UI dependencies and
        downstream consumers on the RB` — UI-reused boundaries get
        a `<<from PREFIX-UC-XXX Title>>` stereotype.

  R4-#3 Same gap for v0.9.15's `Downstream consumers` sub-field.
        Same fix: dashed arrow (`..>`) from produced entity to
        consumer actor distinguishes async handoff from
        synchronous flow.

  R4-#4 Analyst lacked a controller-granularity rule equivalent
        to PO rule 13. New section `# Controller granularity` —
        consolidate similar error paths producing the same
        response (alt B "too short" + alt C "too long" → one
        controller); split paths producing different responses.
        Default to consolidation; don't pre-fragment for testability.

  R4-#5 Workflow step 6 was unconditionally imperative ("Rewrite
        UC text"). Reworded to "Verify mapping; rewrite ONLY if
        mismatches surface." On real runs UC text often already
        maps cleanly — the prior wording read as "always rewrite."

  R4-#6 Analyst rules didn't say what to do with PO's `' VERIFY:`
        notes (v0.9.15 R3-#3 introduced them on the PO side
        without specifying Analyst-side processing). Asymmetric:
        PO wrote, Analyst silently improvised. Fix: Domain model
        rule 5 now mandates `' RESOLVED at M2:` reword OR class
        removal; unresolved VERIFY notes are an M2 PDR blocker.

Methodology audit per CLAUDE.md: methodology-surface change. All
cited rules already approved; v0.9.17 enriches kit-location
citations and resolves the PO↔Analyst handoff asymmetry from v0.9.15.
No status shifts. Cited Ch5 Top 10 #5 (RB syntax), Ch5
controller-as-action principle, Ch6 PDR.

Cumulative: 7 forcing-function rounds, 50 issues fixed
(7+6+5+8+10+7+6+1[v0.9.16]). Real-run methodology continues to
outpace prompt review by ~3-7 net-new findings per agent. M2
Architect (real run), M3, Phase 9 still ahead.

### Changed
- `agents/iconix-analyst.md`:
  - Workflow step 6 reworded from imperative-rewrite to verify-
    then-rewrite-only-if (R4-#5)
  - Workflow step 7 now references "Resolve every PO `' VERIFY:`
    note" (R4-#6)
  - New section `# Controller granularity (when to consolidate
    vs split)` — mirrors PO rule 13 at the controller level
    (R4-#4)
  - New section `# Rendering UI dependencies and downstream
    consumers on the RB` — formalizes the rendering rules for
    v0.9.15's three Invokes sub-categories (R4-#2, R4-#3)
  - Domain model rule 5 gains explicit `' VERIFY:` → `' RESOLVED at
    M2:` resolution procedure (R4-#6)
  - PDR readiness checklist gains four mirror checks: Invokes /
    UI dependencies / Downstream consumers / VERIFY-resolved
    (R4-#2, R4-#3, R4-#6)
- `templates/robustness-template.puml`:
  - Adds commented examples for UI-dependency boundary syntax
    (`<<from ...>>` stereotype) (R4-#2)
  - Adds commented examples for downstream-consumer dashed-arrow
    syntax (R4-#3)
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.17 with the Round-4-real audit summary

## [0.9.16] — 2026-05-10

PlantUML validation in CI. The forcing-function-within-forcing-
function pattern hit twice — v0.9.13 caught a robustness-template
bug at preview time (bare `<...>` in arrow labels), and v0.9.15
caught a domain-model-template bug (every line commented out;
PlantUML rendered nothing). Both were invisible to prompt review;
both got past every CI check we had until a human opened the file
in a previewer. v0.9.16 adds the missing CI step.

The new `validate-plantuml` job runs on every push and PR. It:

  1. Installs PlantUML on the runner (`apt-get install plantuml`).
  2. For every `.puml` file in the repo (templates/, examples/,
     root): runs `plantuml -checkonly` for syntax, AND counts
     diagram declarations + arrows for content.
  3. Fails the build with file-pinned errors if either check fails.

The content check specifically catches the v0.9.15 class of bug
(empty-but-syntactically-valid diagrams). Some PlantUML versions
return exit 0 even on parse warnings, so the syntax check also
greps output for known error markers as a safety net.

This is a tooling-only commit. No methodology changes, no
template additions, no new agents. Theory audit consciously
skipped per CLAUDE.md (same convention as v0.9.9 and v0.9.12).

### Added
- `.github/workflows/validate.yml` — new `validate-plantuml` job
  parallel to `validate-agents` and `smoke-test-installer`.
  Catches the two classes of rendering bug we hit in v0.9.13
  and v0.9.15.

### Carry-forward note
This was carried over as a robustness item across multiple
recent commits (v0.9.13, v0.9.15). Closing it now means future
PlantUML template work doesn't need preview-by-human as the
last line of defense.

## [0.9.15] — 2026-05-10

Round 3 — the **first real forcing-function run**. v0.9.10–v0.9.14
called themselves "forcing-function rounds" but were actually prompt
review: read the agent prompt, read the example, find gaps, fix.
v0.9.15 went further — produced fresh REQ + initial domain model +
UC by following the v0.9.14 PO prompt as if running it for the first
time, then diffed the fresh artifacts against the example's. Seven
issues that prompt review couldn't have caught surfaced — they only
became visible when actually producing artifacts and comparing.

The methodology shift matters: prompt review catches *prompt clarity*
problems; only artifact production catches *agent-execution* problems
(places where the prompt is clear but executing it on real input
reveals format gaps, missing fields, or arbitrary-judgment
requirements). v0.9.15 closes seven such gaps.

Seven fixes:

  R3-#1 REQ template gains `Related NFRs:` and `Related BRs:`
        fields. The example uses both; the kit had never
        standardized them. NFR linkage at REQ time means the
        Architect doesn't have to re-derive applicable NFRs at M2.
        BR linkage anticipates the deferred BR-NNN feature with
        a clean migration path ("(none — Business Rules not yet
        adopted)" until BR-NNN ships).

  R3-#2 Domain model template gains an "ownership over time"
        header (PO drafts initial at M1; Analyst refines at M2;
        both gates re-validate). The example's domain-model.example.puml
        has a similar header but with stale (pre-v0.9.3) "PO +
        Analyst joint initial pass" wording. The kit's template now
        ships the correct version.

  R3-#3 PO rule 9 + domain model template now formalize a
        `' VERIFY:` convention for PO-introduced ambiguities.
        When the PO is unsure whether a noun is a real entity or
        a state/value (e.g., "PendingQueue" in the WCR example),
        the PO marks the class with a `' VERIFY:` comment block
        for the Analyst to resolve at M2. Mirrors intake `[VERIFY]`.

  R3-#4 UC template's `Invokes:` field SPLIT into three sub-fields
        (`Invokes (UC calls)`, `UI dependencies (page/component
        reuse)`, `Downstream consumers`). The fresh-run UC for
        WCR exposed three meaningfully different cross-UC
        dependencies that v0.9.11's single `Invokes:` field
        conflated: alt A invokes Login (true call); alt E reuses
        the Book Not Found page (UI reuse, no flow invocation);
        Moderate Customer Reviews consumes the queue this UC
        writes to (downstream handoff, not invocation). PO rule 12
        rewritten with the three categories and the mirror rule
        per sub-field.

  R3-#5 PO rule 13 added: row granularity for the Basic Course
        table. One row per (a) user action + immediate system
        response, OR (b) system-only step that the Analyst would
        model as a separate controller at M2. Multiple system
        steps mapping to ONE controller collapse; multiple
        steps mapping to DIFFERENT controllers stay separate.
        "When in doubt, expand" — the Analyst can collapse but
        splitting later is harder.

  R3-#6 UC template's `Domain entities introduced or used:` field
        SPLIT into `introduced` (net-new on the domain model) and
        `used` (already on the model). The Analyst at M2 needs to
        know which entities are new vs reused; the prior single
        list didn't say.

  R3-#7 REQ acceptance criteria checkbox lifecycle documented
        (deferred from v0.9.11 / R2-#7). Tester ticks per TC pass
        (M3 / Phase 9); PO confirms at M3→Implementation merge
        during PR review; an unticked criterion at merge time is a
        Reviewer finding / blocker on the Implementation PR.

Methodology audit per CLAUDE.md: methodology-surface change. All
cited rules already approved; v0.9.15 enriches kit-location
citations. No status shifts. Cited rules: Ch3 #4 (UC in context
of object model), Ch3 #7 (event/response flow), Ch4 #5 (REQ
traced to UCs), Ch5 #1 (no GUI on domain model).

Cumulative: forcing-function arc has now produced 6 rounds
(prompt review v0.9.10/0.9.11/0.9.13/0.9.14, dogfood v0.9.12, real
run v0.9.15) and 43 issues fixed (7+6+5+8+10+7). v0.9.15 marks the
methodology shift to actual artifact production going forward.

### Changed
- `templates/req-template.md`:
  - `## Acceptance criteria` gets a checkbox-lifecycle note (R3-#7)
  - `## Traceability` gains `Related NFRs:` and `Related BRs:`
    fields (R3-#1)
- `templates/domain-model-initial-template.puml`:
  - New "Ownership over time" header explaining the v0.9.3+
    PO/Analyst split (R3-#2)
  - New rule 8 in the rules block: `' VERIFY:` convention for
    PO-introduced ambiguities (R3-#3); the rule places VERIFY
    comments IMMEDIATELY ABOVE the ambiguous class declaration
    (PlantUML treats `'` lines mid-class-block inconsistently)
  - **PlantUML rendering hardening** (caught at preview time —
    same forcing-function-within-forcing-function as v0.9.13's
    robustness template): the v0.9.10 file shipped with
    everything between `@startuml` and `@enduml` commented out,
    so PlantUML had no diagram content to render. v0.9.15 ships
    a worked example (Customer / Book / CustomerReview / status
    enum + PendingReviewsQueue with VERIFY example) that
    actually renders, with a loud "DELETE AND REPLACE" header
    instructing users to substitute their own domain entities.
    Lesson: kit-shipped PlantUML files must *render* on first
    open — empty-but-syntactically-valid `@startuml/@enduml`
    blocks aren't actually valid for users.
- `templates/use-case-template.md`:
  - `Invokes:` field replaced by three sub-fields:
    `Invokes (UC calls):`, `UI dependencies (page/component reuse):`,
    `Downstream consumers:` (R3-#4)
  - `Domain entities introduced or used:` split into
    `Domain entities introduced (new on domain model):` and
    `Domain entities used (already on domain model):` (R3-#6)
- `agents/iconix-product-owner.md`:
  - Rule 9 gains "Mark your ambiguities for the Analyst" sub-section
    on the `' VERIFY:` convention (R3-#3)
  - Rule 12 rewritten — now distinguishes three sub-categories
    of cross-UC dependency (Invokes/UI dependencies/Downstream
    consumers) with mirror rule per sub-field (R3-#4)
  - New rule 13: "Basic course row granularity" (R3-#5)
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.15 with the Round-3-real audit summary

### Note on the WCR example
The fresh-run M1 artifacts produced during this round were used as
diff input only; they were not committed. The example's existing
artifacts remain in their pre-v0.9.10 state and will surface as
Layer-D findings when `/iconix-upgrade` is run on the example.
Example refresh remains a deferred task.

## [0.9.14] — 2026-05-10

Round 2 forcing-function fixes (M2 Architect phase). We continued
the WCR run from v0.9.13 into M2 Architect. **Ten issues** found —
the largest single-agent finding count of any forcing-function
round. Why so many? The Architect was the most under-templated
agent in the kit: it produces 5 artifact categories but only ADRs
had a template, and the worked example only demonstrates 1 of the
5. Fresh users had no format guidance for 4 of the 5 outputs.

This commit ships 5 new templates and a substantial overhaul of
the Architect agent prompt to close the gap.

Ten fixes:

  M2A-#1 4 of 5 Architect artifacts had no template. Added
         container-mapping, nfr-annotations, nfr-catalog,
         architecture-package-map, integration-surface templates.
  M2A-#2 WCR example only demonstrates ADR. (Example expansion
         deferred to a future refresh; v0.9.14 ships the templates
         so future projects have format guidance.)
  M2A-#3 Folder mismatch — installer didn't create `packages/`
         or `integration-points/`. Resolved by relocating these
         project-wide artifacts to `docs/architecture/` (already
         created by installer).
  M2A-#4 "package-map" was semantically ambiguous (UC packages vs
         code packages). Renamed agent's output to
         `docs/architecture/package-map.md` and clarified in the
         prompt + template that this is CODE/deployment-level
         packaging, distinct from PO-owned `use-case-packages/`.
  M2A-#5 No template for `nfr-catalog.md`. Added.
  M2A-#6 Architect's input list named `nfr-catalog.md` (bare); the
         actual configured path is `docs/nfr-catalog.md`. Updated
         the agent prompt to read from the configured path.
  M2A-#7 Container-mapping format unspecified. Template added
         (containers + role + testability seam + NFR refs +
         cross-cutting concerns + open architectural questions).
  M2A-#8 NFR-annotations format unspecified. Template added
         (NFR ID + target + where enforced + Reviewer-checkable
         signal + test-design hints for Tester).
  M2A-#9 PDR readiness checklist had no item for "open
         architectural questions" per Decision rule 5. Added: "No
         blocking architectural questions remain open without a
         Proposed ADR."
  M2A-#10 Concurrent-touch resolver scope vs "never rewrite UCs"
         was ambiguous. Clarified routing: UC splits, entity-name
         changes in UC text, and RB updates are dispatched via
         /iconix-next to PO/Analyst respectively; the Architect
         never edits those files even when its decision drove the
         change.

Methodology audit per CLAUDE.md: methodology-surface change. All
cited rules already approved; v0.9.14 enriches kit-location
citations and closes a major template-coverage gap. No status
shifts. Cited Ch7 Top 10 (architecture decisions documented;
testability seams; cross-cutting concerns) and Ch6 PDR.

### Added
- `templates/container-mapping-template.md` — per-UC container
  mapping with role, testability seams, NFR refs, cross-cutting
  concerns, open architectural questions, traceability footer.
- `templates/nfr-annotations-template.md` — per-UC NFR
  enforcement detail with target, where-enforced, Reviewer-
  checkable signal, test-design hints for the Tester.
- `templates/nfr-catalog-template.md` — project-wide NFR catalog
  with stable IDs, categories, measurable targets, ownership,
  UC-applicability, covering-ADR references.
- `templates/architecture-package-map-template.md` — code /
  deployment package decomposition with allowed-dependencies
  matrix, UC→package allocation, architecture-test enforcement
  guidance.
- `templates/integration-surface-template.md` — inbound /
  outbound / bidirectional integration touchpoints with auth,
  rate limits, failure modes, ADR refs.

### Changed
- `agents/iconix-architect.md`:
  - `# Inputs you rely on` — NFR catalog path now references
    `iconix.config.yaml` `nfr_catalog` configuration; mentions
    template for first-time setup (M2A-#5, M2A-#6)
  - `# Artifacts you produce` — restructured into per-UC,
    project-wide, and ADR groups; each artifact references its
    template; project-wide artifacts relocated to
    `docs/architecture/` (M2A-#1, M2A-#2, M2A-#3, M2A-#4,
    M2A-#7, M2A-#8)
  - `# Resolving concurrent touches` — added explicit routing for
    UC splits, entity-name changes, RB updates (M2A-#10)
  - `# PDR readiness check` — expanded to enforce all 5 Architect
    artifacts; new "no blocking architectural questions without a
    Proposed ADR" item (M2A-#9)
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers copy the 5 new templates to `docs/iconix/templates/`.
- `.github/workflows/validate.yml` — smoke test asserts all 5 new
  templates are installed.
- `README.md` — 5 new templates added to the directory listing.
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.14 with the M2-Architect audit summary.

## [0.9.13] — 2026-05-10

Round 2 forcing-function fixes (M2 Analyst phase). We continued
the WCR run from v0.9.10/v0.9.11 into M2, walking the Analyst
agent prompt mentally against the example RB-001. Eight gaps
surfaced, all in the Analyst's prompt and the robustness template.

Eight fixes:

  M2-#1 UI sub-elements (buttons, fields, dropdowns) are NOT
        boundaries. The agent's `# Boundary object naming` rule now
        says so explicitly. Naive runs would have produced
        `boundary "Send button"` for every UI control mentioned.

  M2-#2 `Display X page` and `Load X entity` are SEPARATE
        controllers. The prior `# Display controllers` section
        conflated them. Renamed to `# Display vs data-fetch
        controllers` with explicit guidance: when the UC has "load
        then display", produce two controllers, connected.

  M2-#3 Robustness template's comment-block format mismatched the
        canonical example. Template had `User: <action>` /
        `System: <response>` literal labels; example uses concrete
        actor names. Aligned template to the example pattern.

  M2-#4 Robustness template shipped with `actor User as U`
        (generic). The kit's PO rule explicitly forbids generic
        actor names. Replaced with `actor "<Actor name from UC>"
        as Actor` placeholder.

  M2-#5 Robustness template used !define BOUNDARY()/ENTITY()/
        CONTROLLER() macros; example uses native PlantUML keywords
        (`boundary`, `entity`, `control`). Templates and examples
        now match — both use native keywords. Cleaner, more
        idiomatic, easier to read raw.

  M2-#6 Agent prompt and example disagreed on invoked-UC
        representation. Prompt: "use a usecase node, not a
        controller." Example: `control "Invoke Login"`. **Example
        violates the rule.** v0.9.13 keeps the rule (methodology-
        correct: use cases at this level are the thing being
        invoked, not implementation controllers) and adds rationale
        + a concrete PlantUML snippet. The example will surface as
        a Layer-D finding when /iconix-upgrade is run on it; an
        example refresh is deferred.

  M2-#7 Analyst's domain-model rule 5 said "Time-box the INITIAL
        domain model to ~2 hours." But since v0.9.3, the PO owns
        the initial draft. The Analyst REFINES. Reworded to
        "refinement at M2" with explicit reference to PO rule 9.

  M2-#8 Analyst's PDR readiness checklist had no item to validate
        v0.9.11's PO rule 12 mirror (Invokes: Traceability field
        ↔ usecase nodes on the RB). Added the mirror check; cited
        Traceability check #14 as the gate enforcer.

Methodology audit per CLAUDE.md: methodology-surface change
(Analyst rules + RB template). All cited rules already ✅;
v0.9.13 enriches kit-location citations. No status shifts.
Cited Ch5 #5 (RB syntax), Ch5 #1 (no GUI on domain model),
Ch6 #2 (no detailed design on RB).

### Changed
- `agents/iconix-analyst.md`:
  - `# Boundary object naming` adds the UI-sub-element exclusion
    rule (M2-#1)
  - `# Display controllers` renamed to `# Display vs data-fetch
    controllers` with the separate-controllers rule (M2-#2)
  - `# Invoked use cases on robustness diagrams` rewritten with
    a "why not a controller" rationale + native PlantUML example
    snippet (M2-#6)
  - `# Domain model rules` rule 5 reworded — "initial" → "refinement
    at M2"; references PO rule 9 explicitly (M2-#7)
  - `# PDR readiness check` gains three items: UI-sub-element
    check (M2-#1), human-verification note on the every-sentence-
    maps-to-element check, and Invokes-mirror check (M2-#8)
- `templates/robustness-template.puml` — full rewrite:
  - Comment block format aligned to example (no User:/System:
    label prefix; concrete actor names) (M2-#3)
  - `actor User as U` replaced by `<Actor name from UC>` placeholder
    (M2-#4)
  - !define macros removed; native `boundary`, `entity`, `control`,
    `usecase` keywords used throughout (M2-#5)
  - Header comment block adds notes referencing the agent's three
    new rules (UI sub-elements, invoked-UC representation, Display
    vs Load)
  - Example wiring shows the `usecase` node pattern for invoked UCs
    (M2-#6)
  - Layout defaults (`left to right direction`, `skinparam
    shadowing false`, `skinparam ArrowColor`) added — match the
    example's defaults
  - **PlantUML rendering hardening** (caught at preview time):
    arrow labels use `[bracket]` placeholders instead of
    `<angle-bracket>` (PlantUML interprets unquoted `<...>` in
    arrow labels as HTML/creole markup, which broke preview);
    `note bottom` block uses literal `PREFIX-UC-XXX` instead of
    `<PREFIX>-UC-XXX` (notes accept HTML markup, so unclosed
    `<PREFIX>` tags broke rendering); inline `' comment` after
    `as ALIAS` declarations moved to separate lines (mid-line
    comments were unreliable). Template header now documents the
    placeholder conventions explicitly so future template
    additions don't repeat the mistake.
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.13 with the M2-Analyst audit summary

## [0.9.12] — 2026-05-10

The v0.9.9 dogfood test we owed. We pointed `/iconix-upgrade
--dry-run` at the Write Customer Review example to exercise the
upgrade agent for the first time on a real-world target. The
forcing function found bugs in `/iconix-upgrade` itself — the
upgrade was designed for "freshly iconix-init'd standard project"
and didn't account for either tutorial structures (the example) or
projects with custom layouts (renamed config, custom doc paths,
flat directories). v0.9.12 closes all five issues found.

Issues #U-#1 through #U-#5:

  U-#1 Agent assumed config file is `iconix.config.yaml`. Wouldn't
       find `iconix.config.example.yaml` (the example) or any
       project-specific variant. Fix: explicit Step 1a config
       resolution with refusal messages — refuses on example-only
       configs ("this looks like a kit demo, not an installed
       project"); refuses on no-config-at-all; asks for choice on
       multiple variants.

  U-#2 Heuristic detection was path-exact, brittle to renames.
       The example has `domain-model.example.puml` (equivalent to
       v0.9.x's `domain-model/domain-model.puml`); heuristic only
       saw the latter and detected v0.3.0 even though the example
       was authored in v0.9.1+. Fix: two-pass detection — Pass 1
       canonical paths (existing), Pass 2 content-based search
       (UCs by `## Basic Course` content; REQs by `## Statement`
       content; source by `Traceability:` comment). When Pass 2
       finds higher version evidence, it's used AND recorded as a
       layout discrepancy in the report.

  U-#3 Layer C (template refresh) didn't handle missing parent
       directory. If `docs/iconix/templates/` doesn't exist, the
       agent's prompt was silent on what to do. Fix: explicit
       create-the-directory rule (it's harmless reference docs);
       opt-out via `--layers` for projects deliberately not using
       the docs/ pattern. Hand-edited templates now preserved with
       `.backup` suffix instead of overwritten.

  U-#4 Layer D (artifact detection) scanned canonical paths only.
       A project with flat or renamed structure returned "0
       artifacts found" even when artifacts clearly existed. Fix:
       same two-pass approach as U-#2 — Pass 1 canonical paths,
       Pass 2 content-based fallback. Layer D additionally now
       checks for v0.9.10+ and v0.9.11+ field gaps (Intakes, Invokes,
       Domain entities, Postconditions multi-state, alt-course
       preamble) which were missing from the agent's check list
       even though Layer-D's purpose was exactly this.

  U-#5 No per-layer opt-in. The upgrade was "all layers or
       dry-run" — no way to run "just the detection report." Fix:
       new `--layers <A,B,C,D,E>` flag (any subset). Combinable
       with `--dry-run`. Layers run is now surfaced in the
       report's Summary so reviewers know the scope.

Methodology audit: tooling-only change per CLAUDE.md (same as
v0.9.9). `/iconix-upgrade` is kit-version maintenance, not
methodology. Theory audit consciously skipped.

### Changed
- `agents/iconix-upgrade.md`:
  - Step 1 split into Step 1a (config-file resolution with refusal
    rules) and Step 1b (two-pass version detection) (U-#1, U-#2)
  - New Step 1.5 — `--layers <list>` filter handling (U-#5)
  - Layer C now handles missing `docs/iconix/templates/` parent;
    .backup suffix policy for hand-edited templates (U-#3)
  - Layer D now has Pass 1 canonical + Pass 2 content-based
    detection; expanded check list to include v0.9.10+ and v0.9.11+
    field gaps (Intakes, Invokes, Domain entities, multi-state
    Postconditions, alt-course preamble) (U-#4)
- `commands/iconix-upgrade.md`:
  - `argument-hint` advertises `--layers <A,B,C,D,E>` flag
  - Body explains useful `--dry-run --layers D` and similar combos
  - Explicit refusal-on-missing-config rule referenced (U-#1)
- `templates/upgrade-report-template.md` — Summary section
  expanded to surface: detection method (Pass 1 / Pass 2 / override),
  layers run, config-file used, layout (canonical / non-canonical).

### Note on the WCR example test run
This commit also serves as a record that `/iconix-upgrade --dry-run`
was first exercised on `examples/write-customer-review/` and that
the example deliberately remains a tutorial layout (flat numbered
files; `iconix.config.example.yaml` not `iconix.config.yaml`). With
v0.9.12 fixes, future upgrade attempts on similar non-canonical
projects will refuse cleanly (example case) or fall back to content-
based detection (real projects with custom layouts).

## [0.9.11] — 2026-05-10

Round 2 forcing-function fixes. We continued the real-world test
run from v0.9.10 (Write Customer Review example, M1 gate review).
Six more issues surfaced — gaps in template fields, the cross-UC
invocation citation rule, and the Traceability gate's coverage of
in-text UC references. v0.9.11 closes them.

Issues #R2-#1, #R2-#2, #R2-#3 — template gaps:

  R2-#1: UC template missing `Invokes:` and `Domain entities` fields
         that the example uses but the template doesn't ship. These
         carry real traceability value: Domain entities tells the
         Analyst which entities to expect on the robustness diagram;
         Invokes tells everyone downstream which UCs this one depends
         on.

  R2-#2: UC template's Postconditions field was a single string;
         real UCs split outcomes (Success vs Rejection vs ...). The
         example used `Success:` / `Rejection:` sub-headings; the
         template now formalizes that pattern.

  R2-#3: REQ template used `Source:` (free text); UC template uses
         `Intakes:` (structured list). Same concept, different field
         names — inconsistent. v0.9.11 aligns REQ to `Intakes:`.

Issues #R2-#4, #R2-#5, #R2-#6 — cross-UC invocation handling:

  R2-#4: The "cite invoked UCs with explicit IDs" rule lived only
         in the Analyst agent (M2) — but the PO drafts UC text at
         M1, before the Analyst sees it. So the Analyst had to
         retrofit invocation citations during M2 instead of finding
         them already correct. v0.9.11 adds rule 12 to the PO so
         the citation convention ships from M1.

  R2-#5: PO M1 checklist had no item for "UC-text invocations match
         the Traceability Invokes: block." Drift between the two
         was easy and undetected.

  R2-#6: Traceability agent had 13 validation checks; none covered
         in-text UC invocations. A UC saying "system invokes
         BS-UC-999" with no `BS-UC-999.md` file would slide past
         the M1 gate. v0.9.11 adds check #14 (invocation drift).

### Methodology audit (per CLAUDE.md)
- **Cited rules:** Ch3 #7 (two-column UC format), Ch4 #1 (8 easy
  steps to better use case), Ch3 #2 (UCs in context of object
  model — Domain entities field strengthens UC↔domain-model
  tracing). All already ✅.
- **Status shifts:** none. Citations get richer.
- **No contradictions found.** v0.9.11 unifies a citation
  convention that had been split across PO and Analyst agents.

### Changed
- `templates/use-case-template.md`:
  - Postconditions structured as Success/Rejection sub-bullets with
    a comment about additional states (R2-#2)
  - Traceability block adds `Invokes:` and `Domain entities
    introduced or used:` fields with example syntax (R2-#1)
- `templates/req-template.md` — `Source:` field replaced by
  `Intakes:` with same structure as UC template (R2-#3)
- `agents/iconix-product-owner.md`:
  - New rule 12 "Cross-UC invocations cite explicit IDs" with
    format spec `<PREFIX>-UC-XXX | <Title> | <Package>`, mirror
    rule between UC text and Traceability block, and
    `(downstream — not yet drafted)` escape for forward references
    (R2-#4)
  - M1 checklist gains an item enforcing the mirror rule (R2-#5)
- `agents/iconix-traceability.md` — new check #14 "invocation
  drift" added to the validation suite (R2-#6); broken / unmatched
  invocations are M1 blockers
- `docs/iconix/iconix-process-reference.md` — "Last reviewed"
  bumped to v0.9.11 with the Round-2 audit summary

### Note on the example
The Write Customer Review example was authored before v0.9.11 and
will not match the new template fields. This is intentional —
running `/iconix-upgrade --dry-run examples/write-customer-review/`
should now flag the example's UC as needing retrofit (missing
`Intakes:` field per v0.9.10, alt course A's preamble per v0.9.10,
plus the new v0.9.11 gaps). That's the v0.9.9 dogfood test we owe;
the example refresh itself is intentionally deferred until the
Round-2-and-beyond fixes are done.

## [0.9.10] — 2026-05-10

Forcing-function fixes. We started a real-world test run of the kit
on the Write Customer Review example (driving its 3 intakes through
the PO agent's intake checklist + REQ/UC drafting). Seven concrete
issues surfaced before reaching M1 gate — issues that no amount of
agent-prompt review could have caught. v0.9.10 fixes all seven.

This is exactly the kind of feedback that confirms the v0.9.5–v0.9.9
agent prompts need real-world exercise, not just internal logic
review. Future versions should keep running real examples through
the kit and folding back the findings.

### Issues found and fixed

1. **Multi-input intake convergence was unspecified.** Real projects
   often deliver several intakes (email + transcript + ticket) for
   the same feature. The PO agent told you what to do with one input,
   not several. Fix: new `## When multiple intakes describe the same
   goal` section in `agents/iconix-product-owner.md` with a 4-step
   consolidation rule. UC's Traceability block now lists ALL source
   intakes, not just the most recent one.

2. **REQ atomicity criteria not defined.** The kit said "atomic
   functional requirements" without telling you what *atomic* meant.
   You could plausibly produce 1, 2, or 3 REQs from the same intake.
   Fix: new rule 10 in PO agent — "one REQ per testable observable
   behaviour; alternates extending the same goal stay in the parent
   REQ unless they introduce a distinct measurable target, distinct
   user goal, or pass an orthogonality test." Bias toward fewer REQs
   with richer alternate-course coverage.

3. **Initial domain model lacked a template + inline guidance.** PO
   rule 9 said "draw an attribute-only class diagram" but shipped no
   PUML template, no concrete heuristic for "is this noun an entity
   or a state on another entity?", and forced you to bounce to the
   Analyst agent file for the rules. Fix: new
   `templates/domain-model-initial-template.puml` with inline rule
   comments AND the most critical heuristics inlined into PO rule 9
   (real-world only; attributes-only; type everything; skip state-
   machine entities; show relationships; domain model = glossary).

4. **Two-column UC format had no convention for runtime forks.**
   Some user actions branch on a runtime precondition (logged in
   yes/no). The format has no inline conditional. Fix: new rule 11
   in PO agent + comment in `templates/use-case-template.md` —
   "basic course is the happy path with preconditions met; runtime
   forks become alternate courses with `At step N, if <condition>:`
   preamble." Static preconditions go in the Preconditions metadata,
   not in alternates.

5. **"Two paragraphs total" prompt rule contradicted the UC template
   structure.** The PO agent's rule said "no UC exceeds two
   paragraphs total: paragraph 1 = basic course, paragraph 2 = all
   alternate courses" — but `templates/use-case-template.md` has
   separate `## Alternate Course A: <name>` H2 sections (one per
   alternate). A UC with 5 alternates (like Write Customer Review)
   has 5 H2 sections — clearly not "two paragraphs." Fix: rule 3
   restated as "fits on one page when rendered" (preserves the
   book's brevity intent without the literal-paragraph-count
   contradiction); template comment clarifies that the structured
   H2 alternates are correct format but total length stays
   page-length. M1 checklist item updated; feature-request
   template's INVEST line updated.

6. **Intake templates blurred raw input and PO output.** The email
   template had `## Verbatim text` (input) and `## PO restatement`
   (output) in the same file separated only by a `---`. A fresh
   reader couldn't tell at a glance what the email *was* vs what
   the PO *added*. Fix: explicit ⚠️ banner separator in
   `intake-email-template.md` and `intake-transcript-template.md`
   making input/output ownership unmistakable. (BRD and
   feature-request templates are single-author; no banner needed.)

7. **Intake `## Status` Ready/Blocked checkbox was never enforced.**
   The PO agent could happily extract REQs from an intake whose
   Status was still `Blocked` or unchecked, since nothing in the
   prompt told it to verify. Fix: new "Status-Ready check" paragraph
   in PO intake-checklist section — "before any REQ/UC drafting,
   verify the intake's `## Status` block is `Ready` and all
   `[VERIFY]` items resolved. If `Blocked`, refuse and surface the
   open items."

### Added
- `templates/domain-model-initial-template.puml` — new (issue #3).
  PUML skeleton with all six initial-domain-model rules as inline
  comments. Replaces the implicit "go read the analyst's rules"
  pointer.

### Changed
- `agents/iconix-product-owner.md`:
  - Rule 3 restated (issue #5 — "two-paragraph" → "one-page" + UC-template alignment)
  - Rule 9 expanded with inline critical heuristics + reference to
    new template (issue #3)
  - New rules 10 and 11 (issues #2 and #4 — REQ atomicity, conditional path forks)
  - New Status-Ready check paragraph in `# Intake checklist` (issue #7)
  - New `## When multiple intakes describe the same goal` section
    in `# Intake checklist` (issue #1)
  - M1 checklist item updated for one-page rule (issue #5)
  - Split-signals list adds "rendered UC overflows one page" (issue #5)
- `templates/intake-email-template.md` — ⚠️ banner between Verbatim
  text and PO restatement (issue #6)
- `templates/intake-transcript-template.md` — ⚠️ banner between
  interview content and Analyst summary (issue #6)
- `templates/intake-feature-request-template.md` — INVEST line
  updated from "two-paragraph rule" to "one page when rendered"
  (issue #5)
- `templates/use-case-template.md`:
  - Header comment block explaining the brevity rule + when to use
    Alternate Courses vs Preconditions vs basic-course path (issues #4 and #5)
  - Alternate course tables now have a leading "At step N, if
    `<condition>`:" example row (issue #4)
  - Traceability block adds an `Intakes:` field for multi-intake
    consolidation (issue #1)
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers copy `domain-model-initial-template.puml` to
  `docs/iconix/templates/`.
- `.github/workflows/validate.yml` — smoke test asserts
  `domain-model-initial-template.puml` is installed.
- `README.md` — `domain-model-initial-template.puml` in templates
  listing.
- `docs/iconix/iconix-process-reference.md` — "Last reviewed" bumped
  to v0.9.10. No status shifts (all fixes clarify existing ✅ rules);
  rationale notes the cited Ch3, Ch2, Ch4 rules.

### Methodology audit (per CLAUDE.md `# Auditing kit changes against ICONIX Theory`)
- **Cited rules:** Ch3 #7 (two-column UC format) — already ✅, fixes
  #4 and #5 strengthen citations. Ch3 #1 (UC brevity — "typically
  two paragraphs", but a *typical*, not *maximum*) — fix #5 restates
  the kit's hardened "no UC exceeds two paragraphs" to align with the
  book's softer intent. Ch2 #3 (initial domain model before UCs) —
  already ✅, fix #3 adds the missing template. Ch4 #1 (8 easy steps
  to better use case) — already ⚠️, no change to status.
- **Status shifts:** none. All seven fixes clarify or refine existing
  ✅ rows; the cited fixes don't move any cell from one status to
  another. Citations get more specific.
- **No contradictions found.** Fix #5 actually *resolved* a
  contradiction the kit had been shipping for several versions
  (agent prompt vs UC template).

## [0.9.9] — 2026-05-10

Closes the kit-version-evolution loop that v0.9.5–v0.9.8 implicitly
opened: every minor version added new templates, folders, or config
sections, but existing projects had no way to pick those up without
re-running `iconix-init --force` (which works for templates and
config but doesn't surface what's *different* about authored
artifacts). v0.9.9 adds `/iconix-upgrade` — a kit-version migration
agent that auto-applies safe additive changes and produces a
detect-and-report for project artifacts.

Three-layer migration model:

  Layer A (folders)     — auto-apply via mkdir -p
  Layer B (config)      — auto-apply with conservative defaults
                          (every new boolean toggle = false on upgrade,
                          even if the kit's seeded template has true)
  Layer C (templates)   — auto-apply, refresh reference docs
  Layer D (artifacts)   — DETECT ONLY. Never touch UCs / source /
                          tests / bug reports. Report what differs.
  Layer E (CI / git)    — auto-apply based on git.provider

The "conservative defaults during upgrade" rule is deliberate: the
upgrade itself must not change runtime behaviour. The user opts in
by editing iconix.config.yaml after reading the report.

Distinct from iconix-migration (which retrofits ICONIX onto legacy
CODE). Upgrade migrates the kit VERSION. Same word, different
problems; intentionally separate agents.

This is a **tooling-only** change per CLAUDE.md (no ICONIX rules
introduced; no methodology shifts). Theory audit consciously skipped
and noted here for clarity.

### Added
- `agents/iconix-upgrade.md` — new agent. Detects current installed
  version (from `kit_version` field, or heuristic feature-presence),
  computes the diff, applies layers A/B/C/E, produces a
  detect-and-report for layer D, updates `kit_version`. Read-only on
  project artifacts. Idempotent. Refuses if detected version < 0.9.0
  (recommends fresh install instead).
- `commands/iconix-upgrade.md` — new slash command. Supports
  `--dry-run` for preview-only, `--from <version>` to override
  detection, `--source <path>` to specify a kit-source path
  different from the original install.
- `templates/upgrade-report-template.md` — report format. Sections:
  Summary, Auto-applied (per layer), Detected for review (per
  artifact category), Suggested config flips, Recommended manual
  actions, Rollback notes, Traceability footer.
- `templates/iconix.config.yaml` — new `kit_version: "0.9.9"` field
  at the top of the config. Set automatically by `iconix-init` on
  fresh install; bumped by `/iconix-upgrade` after a successful
  migration. Used by `iconix-upgrade` for version detection (with
  heuristic fallback for pre-v0.9.9 projects).
- New folder seed: `upgrades/` — where upgrade reports are written.

### Changed
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers now create `upgrades/` folder, copy
  `upgrade-report-template.md` to `docs/iconix/templates/`, and
  list the new agent + command in the Next-steps output.
- `agents/iconix-orchestrator.md` — routing heuristic for "we're on
  an older kit version" / "how do I upgrade" → Upgrade agent
  (`/iconix-upgrade` or `/iconix-upgrade --dry-run`).
- `README.md` — `iconix-upgrade.md` in agents and commands listings;
  `upgrade-report-template.md` in templates listing; new full
  **Upgrading an existing installation** section explaining the
  three-layer model, what's auto-applied, what's never touched,
  what gets detected-and-reported, version detection logic, and
  the distinction from `iconix-migration`.
- `.github/workflows/validate.yml` — smoke test asserts
  `kit_version` field present in seeded `iconix.config.yaml`,
  `upgrade-report-template.md` installed, `upgrades/` folder exists.

### Methodology audit (per CLAUDE.md `# Auditing kit changes against ICONIX Theory`)
- **Tooling-only change.** `/iconix-upgrade` is kit-version
  maintenance — it does not introduce ICONIX rules, does not change
  any phase semantics, does not modify the matrix's coverage.
  Theory audit consciously skipped per CLAUDE.md's guidance: *"Tooling-
  only changes (installer scripts, CI workflow, version bumps, typo
  fixes, methodology-neutral bug fixes, formatting) do not require
  a theory audit."*
- The agent's "detect-and-report" of artifacts that don't match
  current template format is methodology-aware (it knows what
  current templates require) but doesn't change the rules — it
  surfaces drift between authored artifacts and the kit's evolved
  templates, leaving remediation to the user.

## [0.9.8] — 2026-05-10

Closes the largest remaining behavioural gap from the v0.9.4 kit
assessment: **Phase 9 — the implementation loop**. Until now, the
post-CDR phase was a one-line placeholder in the orchestrator
("Developer + Tester iterate") with no specification of who owns
which iteration, when the Reviewer kicks in, or what triggers
"done." v0.9.8 expands Phase 9 into 4 explicit sub-states
(9.1 kickoff → 9.2 pre-merge drift → 9.3 fix loop → 9.4 merge)
with handoff conditions, an iteration cap, and escalation paths.

Bundles backlog item #2 — **Reviewer Type 2 closure**. After a Type 2
bug's REQ change flow completes, the Reviewer now re-confirms the
*original* bug report against the *new* SD, appending a `## Closure`
section to the bug report. Without this, a Type 2 fix could merge
without anyone re-checking it actually solved the reported problem.
Both changes ship together because Phase 9 is the natural home for
the bug-fix paths.

Methodology audit: operationalizes existing Ch10 rules (#10, #9, #8,
#5, #4, #3, #1) — no new rules introduced. Verified via PDF read of
the Ch10 Top 10 list. Type 2 closure is a small refinement of Ch10
#9 ("review the process") — closing a missing step in the kit's
prior bug flow rather than inventing a new methodology.

### Added
- `templates/phase9-cycle-template.md` — optional per-UC cycle log.
  Records each Developer ↔ Tester ↔ Reviewer iteration's verdict and
  the final exit state. For teams wanting audit-grade evidence of
  the loop history (lives in `phase9-cycles/UC-XXX-cycle.md`).
- `agents/iconix-reviewer.md` — three new mode sections:
  - **Pre-merge drift mode (Phase 9.2)** — the canonical Phase 9
    review. Aggregates code↔SD, code↔class-model, robustness, NFR,
    framework/business-logic checks into one verdict (APPROVE /
    APPROVE WITH NOTES / REQUEST CHANGES / BLOCK MERGE). Drives 9.4
    or 9.3 routing.
  - **Bug-fix verification mode (post-Type 1)** — focused re-check
    that the *specific drift the original triage flagged* is closed.
    Not a full pre-merge review; just verification.
  - **Type 2 closure mode (post-REQ-change-flow)** — re-confirms the
    *original bug report* against the *new* SD. Appends a `## Closure`
    section to the bug report on success; recommends `REOPEN` if the
    new design or implementation doesn't address the reported issue.
- `agents/iconix-developer.md` — new **Implementation mode (Phase 9)**
  section with two sub-modes: initial implementation (9.1) and drift
  fix iteration (9.3). Cites Ch10 #1 explicitly for alternate-course
  coverage.
- `agents/iconix-tester.md` — new **Test implementation mode (Phase 9)**
  section with two sub-modes: initial test implementation (9.1) and
  test re-run after drift fix (9.3). Tester runs in parallel with
  Developer on the same `feature/UC-XXX-<slug>` branch.
- `templates/iconix.config.yaml` — new `phase9:` section with
  `enabled` (default true), `max_iterations_per_uc` (default 5 — the
  9.2↔9.3 cap), `reviewer_required_for_merge` (default true).

### Changed
- `agents/iconix-orchestrator.md`:
  - Phase 9 in the phase-order list expanded from one-line placeholder
    to a pointer to the new `# Phase 9 routing` section.
  - New section **Phase 9 routing — the implementation loop** with
    explicit 9.1 / 9.2 / 9.3 / 9.4 sub-state semantics, exit conditions,
    and the iteration-cap escalation logic (architectural drift →
    Architect; requirements-shaped → PO; either path effectively bumps
    a stuck Type 1 to Type 2).
  - Type 1 bug flow now ends with **Reviewer bug-fix verification mode**
    (the missing closure step the prior version skipped).
  - Type 2 bug flow now ends with **Reviewer Type 2 closure mode**.
- `iconix-state-machine.puml`:
  - `Implementation` state expanded to a composite state with
    sub-states 9.1 / 9.2 / 9.3 / 9.4 and an `Escalate` change-state.
    Loop transition 9.3 → 9.2; cap-hit transition 9.3 → escalate;
    merge transition 9.4 → done.
  - **Removed standalone `BugFix` and `BugVerify` states** — they
    redundantly modelled the same loop as Phase 9.3 → 9.2. The
    Type 1 bug flow now re-enters the Implementation Loop at 9.3
    on a `bugfix/T1-*` branch (book Ch10 #9 treats fix-and-verify
    as one process; the kit shouldn't draw two loops). Reviewer
    mode selection (Pre-merge drift mode vs Bug-fix verification
    mode) is an internal detail of the agent at 9.2 — not a
    separate state-machine flow. `Done` now has an outbound
    `--> BugTriage` transition for "bug reported on shipped feature."
- `agents/iconix-orchestrator.md` — `# Bug flow` Type 1 narrative
  rewritten to acknowledge it's the same loop as Phase 9.3 → 9.2,
  with the only differences being the branch name and the Reviewer's
  mode at 9.2. No new behaviour; just stops drawing the loop twice.
- `README.md`:
  - `phase9-cycle-template.md` added to the templates listing.
  - Pipeline diagram now shows `Implementation loop` with the four
    sub-states inline.
  - New full **Phase 9 — the implementation loop** section explaining
    the 4-sub-state flow, configuration, three new Reviewer modes,
    optional cycle log, and the methodology mapping to Ch10.
- `docs/iconix/iconix-process-reference.md`:
  - Ch10 row citations refreshed (#10, #9, #8, #5, #4, #3, #1) to
    point at the new Phase 9 sub-states and Reviewer modes. Status
    unchanged on every row (already ✅).
  - "Last reviewed" bumped to v0.9.8 with rationale citing PDF read
    of book p. 259.
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell):
  - Both create `phase9-cycles/` folder during folder-structure
    seeding.
  - Both copy `phase9-cycle-template.md` to `docs/iconix/templates/`.
- `.github/workflows/validate.yml` — smoke test asserts
  `phase9-cycle-template.md`, `phase9-cycles/` folder, and the
  `phase9:` section in seeded `iconix.config.yaml`.

### Methodology audit (per CLAUDE.md `# Auditing kit changes against ICONIX Theory`)
- **Cited rules:** Ch10 #10 (drive code from design), #9 (if coding
  reveals design wrong, change it AND review the process), #8 (regular
  code inspections), #5 (if code gets out of control, revisit the
  design), #4 (keep design and code in sync), #3 (focus on unit
  testing while implementing), #1 (implement alternate courses too).
- **Book verification:** PDF read of Ch10 Top 10 list (book p. 259).
  Confirmed Phase 9's sub-state design maps cleanly to Ch10's
  guidelines without inventing new ones.
- **Status shifts:** none. Every Ch10 ✅ row gets a richer kit-location
  citation pointing at the new Phase 9 sub-states / Reviewer modes.
- **Type 2 closure framing:** small refinement of Ch10 #9's "AND
  review the process" — closing a missing step in the prior bug flow.
  Not classified as a new methodology rule.
- **No contradictions found.**

## [0.9.7] — 2026-05-10

Closes the #1 gap from the v0.9.6 backlog: **metrics & audit evidence**.
The kit produces well-structured artifacts at every phase, but until
now there was no aggregation showing teams whether the process was
actually paying off — and no single artifact a regulated-environment
auditor could point at and say "this is your ICONIX evidence." v0.9.7
adds an `iconix-metrics` agent that scans the project's current state
+ git history at run-time and produces audit-friendly snapshots
(markdown for humans + JSON for dashboards).

Snapshot-based, not event-based. The agent reads everything that
already exists (artifacts, milestone reports, reviews, change-impact
reports, bug reports, git log) and computes ~15 metrics across 5
categories. No external state, no new infrastructure — fits the kit's
"all artifacts are files" principle.

Provider-neutral on visualization: the JSON conforms to a stable
schema (v1.0); teams build their own dashboards in Power BI, Grafana,
Azure Workbooks, GitHub Insights, or anything else that reads JSON.
The kit ships no vendor templates — same provider-neutrality stance
as v0.9.5 git integration.

Honestly marked as a kit extension. The book has only incidental
mentions of metrics (per-review data on Ch11 line 12405; the Code-
Inspection-vs-Code-Review sidebar acknowledging that formal
inspections gather metrics). v0.9.7 extends these to project-wide
aggregation, justified by Ch11 #6 and SME / regulated-environment
audit needs (ISO 27001 + 9001).

### Added
- `agents/iconix-metrics.md` — new read-only agent. Produces
  `metrics/snapshot-<date>.md` (audit-friendly markdown) and
  `metrics/snapshot-<date>.json` (validates against schema v1.0). On
  `/iconix-metrics trend`, also produces `metrics/trend-<date>.md`
  with deltas vs the prior snapshot. Read-only on everything except
  `metrics/`. Eight-step computation algorithm specified in the agent
  prompt: read config → throughput → cycle time (from
  `[<UC>] <phase>: ...` commits) → quality → process compliance →
  trends → blockers → render. Retention enforced: prunes old
  snapshots beyond `metrics.retention` (default 12).
- `commands/iconix-metrics.md` — new slash command.
  `/iconix-metrics` produces a snapshot; `/iconix-metrics trend`
  also produces the trend report.
- `templates/metrics-snapshot-template.md` — markdown format. Six
  numbered sections: throughput, cycle time, quality, process
  compliance, trend (when applicable), blockers and stale state.
  Includes ISO-audit framing.
- `templates/metrics-schema.json` — formal JSON schema (Draft
  2020-12, schema version 1.0). Stable contract for downstream
  dashboards. Required and optional fields explicitly documented.
- `docs/iconix/metrics-glossary.md` — authoritative definitions for
  every metric. Lists what's intentionally **not** a metric (no
  per-developer attribution, no LOC, no story-point velocity, no
  cost estimates — Ch13 #3 stays 🚫).

### Changed
- `templates/iconix.config.yaml` — new `metrics:` section with
  `enabled` (default true), `output_dir` (default `metrics`),
  `ci_snapshot` (default false), `retention` (default 12),
  `git_history_window` (default 12 months).
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell):
  - Both create `metrics/` folder during folder-structure seeding
  - Both copy `metrics-snapshot-template.md` and
    `metrics-schema.json` to `docs/iconix/templates/`
  - Both copy `metrics-glossary.md` to `docs/iconix/`
  - Bash "Next steps" lists `/iconix-metrics`
- `agents/iconix-orchestrator.md` — routing heuristic for "how is
  the project doing?" / "ISO audit evidence" → Metrics agent.
- `README.md` — `iconix-metrics.md` in agents listing;
  `iconix-metrics.md` command listing; `metrics-snapshot-template.md`
  and `metrics-schema.json` in templates listing; new full **Metrics
  & audit evidence** section explaining the 5 metric categories,
  output layout, configuration, and ISO-audit framing.
- `docs/iconix/iconix-process-reference.md`:
  - Drift-detection sub-table gains a "Project-wide metrics + audit
    evidence (kit extension)" row marked ✅, explicitly framed as
    not-in-book.
  - Ch11 #6 kit-location updated to cite the project-wide extension.
  - "Last reviewed" bumped to v0.9.7 with rationale (PDF grep
    confirms only incidental coverage of "metric/dashboard/measure/kpi").
- `.github/workflows/validate.yml` — smoke test asserts
  `metrics-snapshot-template.md`, `metrics-schema.json`,
  `metrics-glossary.md`, `metrics/` folder, and `metrics:` section
  in the seeded `iconix.config.yaml`.

### Methodology audit (per CLAUDE.md `# Auditing kit changes against ICONIX Theory`)
- **Cited rules:** Ch11 #6 (Gather data during the review) — kit
  location updated to add project-wide extension. Ch11
  Code-Inspection-vs-Code-Review sidebar — explicitly acknowledges
  formal code inspections gather metrics.
- **Book verification:** PDF grep for `metric|dashboard|measure|
  gate-failure|drift rate|kpi|throughput` returned only incidental
  hits (class-count metrics on line 648; the per-review note on
  line 12405). Confirmed: project-wide metrics is a kit extension.
- **Status shifts:** new ✅ row added to the Drift-detection
  sub-table for "Project-wide metrics + audit evidence", explicitly
  marked as kit extension. Ch11 #6 status unchanged (already ✅;
  citation extended).
- **No contradictions found.** The book's bias toward small co-
  located teams doesn't conflict with project-wide metrics — it just
  doesn't address them. Adding metrics doesn't violate any canonical
  principle.

## [0.9.6] — 2026-05-09

Closes the second-largest gap from the v0.9.4 kit assessment: **multi-
developer concurrency upfront detection**. Until now, two devs working
on UCs that quietly converged on the same domain class (or controller,
or DB table) only discovered the conflict when the Reviewer ran post-
implementation drift detection. v0.9.6 shifts that detection left to
**M2 / PDR**, when the robustness diagrams already make class
references explicit. Advisory by default — teams enable CI blocking
after they trust the detector.

This is honestly a **kit extension** over the canonical ICONIX text.
The book assumes a small co-located team sharing one whiteboard model;
it doesn't address cross-UC conflict detection (verified via grep of
the PDF: "concurrent" appears only in unrelated contexts). v0.9.6 fills
that gap, justified by Ch11 #1 (Model Update at every gate) extended
to the multi-dev reality. The matrix marks this clearly as a kit
extension rather than misclaiming book coverage.

### Added
- `commands/iconix-concurrent.md` — new slash command. Standalone
  invocation of the concurrent-touch detection (the same routine also
  runs automatically at M2 gate). Accepts an optional UC-ID to filter
  the report to conflicts involving that UC.
- `templates/concurrent-touch-template.md` — report format. Sections:
  detection scope, in-flight UCs, class-touch matrix, per-conflict
  detail with severity (HIGH / MEDIUM / LOW) and recommended
  resolutions, configuration echo, traceability footer. Installer
  copies it to `docs/iconix/templates/`; CI smoke test asserts it
  exists.
- `templates/iconix.config.yaml` — new `concurrent_check:` section:
  `enabled` (default true), `block_on_high_conflict` (default false —
  advisory), `detect_boundaries` (default true), `detect_db_containers`
  (default true).

### Changed
- `agents/iconix-traceability.md` — new section **Concurrent touch
  detection**. Six-step routine: read config → identify in-flight UCs
  via `git branch -r --list 'origin/feature/UC-*'` (or DRAFT artifacts
  as fallback) → build class-touch maps from RBs and class model →
  detect conflicts pairwise → recommend resolutions → render report.
  Integrated into the M2 gate report.
- `agents/iconix-architect.md` — new section **Resolving concurrent
  touches**. Architect is the canonical resolver for HIGH conflicts,
  proposing options (extract shared service, rename controllers, share
  migration, etc.) but never unilaterally rewriting UCs/RBs. PDR
  readiness checklist gains a concurrent-touch review item.
- `agents/iconix-orchestrator.md` — phase 5 (M2 gate) now explicitly
  includes concurrent-touch detection; HIGH conflicts route back to
  Architect before M2 promotion. New routing heuristic for
  `/iconix-concurrent`.
- `agents/iconix-git.md` — new section **In-flight UC detection** as a
  helper for Traceability's concurrent-touch check. Returns the list
  of `(UC-ID, phase, branch-age)` tuples from open feature branches.
  Falls back to empty list when no git context is available.
- `iconix-state-machine.puml` — M2 gate now branches to a new
  `Concurrent-touch resolution (Architect)` state on HIGH conflicts;
  loops back to the gate after resolution.
- `templates/git-integration/github/PULL_REQUEST_TEMPLATE/m2.md` and
  `templates/git-integration/azure-devops/pull_request_templates/m2.md`
  — both M2 PR templates gain a checklist item for concurrent-touch
  review with `[CT-ACCEPT-XXX]` markers for explicitly-accepted
  conflicts.
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers copy `concurrent-touch-template.md` to
  `docs/iconix/templates/`. Bash "Next steps" output mentions
  `/iconix-concurrent`.
- `README.md` — `iconix-concurrent.md` added to the commands listing;
  `concurrent-touch-template.md` added to the templates listing; new
  full **Multi-developer concurrency** section explaining detection
  scope, the M2 → Traceability → Architect flow, and configuration.
- `docs/iconix/iconix-process-reference.md` — new row in the Drift-
  detection sub-table for "Concurrent class touches across in-flight
  UCs" marked ✅ with explicit "kit extension" framing. "Last reviewed"
  bumped to v0.9.6 with rationale citing the book grep that confirmed
  no canonical coverage.
- `.github/workflows/validate.yml` — smoke test asserts
  `concurrent-touch-template.md` exists and the seeded
  `iconix.config.yaml` contains the `concurrent_check:` section.

### Methodology audit (per CLAUDE.md `# Auditing kit changes against ICONIX Theory`)
- **Cited rules:** Ch11 #1 (Model Update at every gate) — concurrent-
  touch detection extends the model-update concept across UCs at M2.
  Ch6 PDR readiness — gains a new technical check, no shift to
  existing rule statuses.
- **Book verification:** grep of the PDF for "concurrent / parallel
  develop / multi-dev / merge conflict / shared class" returned only
  unrelated hits (transaction throughput in REQ wording, concurrent
  activities in activity diagrams). Confirmed: this is a kit
  extension, not a re-derivation of an existing rule.
- **Status shifts:** new row added to the Drift-detection sub-table.
  Marked ✅ for the new check itself, with explicit "kit extension"
  framing in the kit-location cell so future audits aren't misled
  about book coverage.
- **No contradictions found.**

## [0.9.5] — 2026-05-09

Closes the largest gap identified in the v0.9.4-session kit assessment:
**git integration**. Until now only the Reviewer was git-aware (it read
`git diff`); no agent created branches, opened PRs, or enforced commit
hygiene. The kit's careful artifact discipline could be undone at the
merge stage by inconsistent git history. v0.9.5 adds a provider-agnostic
core (branch + commit conventions + a shell-script merge-gate) plus
first-class adapters for **GitHub** and **Azure DevOps** — chosen because
they cover the vast majority of regulated/enterprise iGaming
environments. GitLab and Bitbucket are deferred to a later version; the
generic adapter (any CI that can run a shell script) keeps them usable
in the meantime.

### Added
- `agents/iconix-git.md` — new agent. Owns branch creation/validation,
  PR opening, commit-message format checking, posting Reviewer findings
  as PR comments. Reads `git.provider` from `iconix.config.yaml`.
  Read-only on ICONIX artifacts; never force-pushes; never bypasses
  branch protection or required CI checks.
- `commands/iconix-pr.md` — opens a phase-appropriate draft PR (M1 / M2
  / M3 / Implementation) using the matching template. Detects phase
  from the diff; refuses on mixed-phase commits. Routes through `gh`
  (GitHub) or `az` (Azure DevOps) when configured; prints the suggested
  URL when `pr_cli: none`.
- `commands/iconix-trace-check.md` — runs the traceability validator
  locally with the same checks the CI merge-gate runs. Pre-push guard.
- `templates/git-integration/` — new top-level templates folder:
  - `branch-conventions.md` — `feature/UC-XXX-<slug>`, `arch/<scope>`,
    `bugfix/T1-<slug>`, `bugfix/T2-UC-XXX-<slug>`, `hotfix/T1-<slug>`,
    `release/<version>`. Trunk vs. GitFlow strategies.
  - `commit-conventions.md` — `[<artifact-id>] <phase>: <summary>`
    format. Phases: M1 / M2 / M3 / Impl / Fix / Doc / Refactor / Chore.
    Mixed-phase commits flagged. Optional work-item ref footer.
  - `generic/validate-traceability.sh` — provider-agnostic merge-gate.
    Checks every changed file under `src/` and `tests/` for a
    `Traceability:` comment; checks every cited ID points to an
    existing artifact. Self-contained POSIX shell; runs identically in
    CI containers and on developer laptops.
  - `generic/README.md` — how to wire the script into any CI provider
    not covered by a first-class adapter.
  - `github/workflows/iconix-validate.yml` — GitHub Actions workflow
    that runs the validator on every PR and pushes comment with fix
    instructions on failure.
  - `github/pull_request_template.md` + `PULL_REQUEST_TEMPLATE/{m1,m2,m3,implementation}.md`
    — default + phase-specific PR templates.
  - `azure-devops/azure-pipelines-iconix-validate.yml` — Azure
    Pipelines equivalent. Uses `SYSTEM_PULLREQUEST_TARGETBRANCH` for
    base-ref detection; posts a PR comment via REST on failure.
  - `azure-devops/pull_request_templates/{default,m1,m2,m3,implementation}.md`
    — Azure DevOps PR templates (loaded from
    `.azuredevops/pull_request_templates/`).
- `templates/iconix.config.yaml` — new `git:` section: `provider`
  (github / azure-devops / generic), `default_branch`,
  `branch_strategy` (trunk / gitflow), `work_item_prefix` (optional;
  `AB#` for Azure Boards, `#` for GitHub Issues, empty to disable),
  `pr_cli` (gh / az / none), `impl_squash`. Default `provider:
  generic`, `pr_cli: none` — the kit doesn't assume a provider until
  configured.

### Changed
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers now read `git.provider` from the just-seeded
  `iconix.config.yaml` and copy the matching subtree:
  - Always: `validate-traceability.sh` to `.ci/`; conventions docs to
    `docs/iconix/templates/git-integration/`.
  - `github`: workflow to `.github/workflows/`, PR templates to
    `.github/` and `.github/PULL_REQUEST_TEMPLATE/`.
  - `azure-devops`: pipeline to repo root, PR templates to
    `.azuredevops/pull_request_templates/`.
  - `generic`: just the script + a README explaining manual wiring.
  - "Next steps" output now lists the new agents and commands.
- `agents/iconix-orchestrator.md` — routing heuristics gain an entry
  for the Git agent (`/iconix-pr`, `/iconix-trace-check`).
- `agents/iconix-reviewer.md` — new section "Posting reviews on PRs"
  explaining that when git integration is configured, the Git agent
  posts the review report as a structured PR comment. Reviewer doesn't
  post directly — produces the report; Git agent handles delivery.
  When recommendation is BLOCK MERGE / REQUEST CHANGES, the Git agent
  also sets the PR to draft (when supported).
- `agents/iconix-traceability.md` — new section "CI counterpart"
  acknowledging that `.ci/validate-traceability.sh` runs a subset of
  the agent's validation as a fast pre-merge gate. The agent remains
  the canonical auditor for the full chain.
- `README.md` — `iconix-git.md` added to the agents listing;
  `iconix-pr.md`, `iconix-trace-check.md` added to the commands
  listing; `templates/git-integration/` added to the templates
  listing; new full **Git integration** section explaining
  configuration, conventions, what the installer drops in per
  provider, the merge-gate, and the Reviewer-as-PR-bot flow.
- `docs/iconix/iconix-process-reference.md` — Ch11 #5 row gains a
  citation for Reviewer-as-PR-bot (already ✅; kit-location updated
  only). "Last reviewed" bumped to v0.9.5.
- `.github/workflows/validate.yml` — smoke test now asserts
  `branch-conventions.md`, `commit-conventions.md`, and a working
  executable `validate-traceability.sh` are installed.

### Methodology audit (per CLAUDE.md `# Auditing kit changes against ICONIX Theory`)
- Cited rules: **Ch11 #5** (Follow up review with action points) — kit
  location updated; **Ch11 #2** (Just formal enough) — PR templates
  and check runs are "structured but lightweight"; **Ch11 #6** (Gather
  data; build boilerplate checklists) — already ✅, no shift; **Ch1
  milestones** — gates as PR boundaries doesn't change the methodology,
  it just expresses it through git.
- Status shifts: none. Git/PR is a tooling integration over existing
  rules.
- Out-of-scope unchanged: "Human review meeting" remains 🚫 — a PR
  comment thread is async/asynchronous, not the in-person whiteboard
  session the book describes.
- No contradictions found.

## [0.9.4] — 2026-05-08

Two changes that travel together: (1) a procedural rule in `CLAUDE.md`
forcing Claude to audit every methodology-surface kit change against the
process-reference matrix and the book before treating it complete — this
is the upstream check that prevents kit drift from accumulating one
well-intentioned edit at a time. (2) `/iconix-bug` exposes the Reviewer's
existing bug-triage workflow as a first-class slash command. The
workflow itself was already in `iconix-reviewer.md` `# Bug triage` and
already credited ✅ in the matrix (Ch10 #9, Ch10 #5, Ch11 #1,
Drift-detection sub-table); previously users had to invoke it
conversationally or wait for the Orchestrator to detect the input. Now
they can route directly. This v0.9.4 work was itself the first
methodology-surface change to follow the new audit rule from (1) — book
Ch11 cited inline in the new command for traceability.

### Added
- `commands/iconix-bug.md` — new slash command. Direct entry point to the
  Reviewer's `# Bug triage` workflow. Accepts a bug description, source
  path, or UC-ID; produces the standard `## Bug triage` block (Type 1
  implementation defect vs Type 2 design defect) and recommends the next
  step (Developer bug-fix mode for Type 1; `/iconix-impact` → REQ change
  flow for Type 2). Reviewer-only — no fixes made by this command.
- `templates/bug-report-template.md` — optional structured input for
  `/iconix-bug`, mirroring the existing intake-template pattern for the
  Product Owner. Sections: affected artifact, observed behaviour,
  **exception / stack trace** (top application frame is the Reviewer's
  direct anchor against SD methods; exception type often pre-classifies
  Type 1 vs Type 2), expected behaviour, reproduction, optional triage
  hint, Reviewer-filled traceability block. Installer (bash + PowerShell)
  copies it to `docs/iconix/templates/` alongside the intake templates;
  CI smoke test asserts it exists.
- `CLAUDE.md` — new section **Auditing kit changes against ICONIX
  Theory**. Defines what counts as a methodology-surface change (agent
  rules, templates, gates, pipeline order, the matrix itself,
  methodology-bearing commands) and what does not (installer scripts,
  CI, version bumps, typos, methodology-neutral bug fixes). Specifies a
  4-step audit procedure: cite the matrix row → verify against the book
  PDF when the matrix doesn't resolve the question → update the matrix
  in the same change if coverage shifted → surface contradictions
  rather than silently introducing them. Requires Claude to state in
  the response which rules were audited and what was cited.

### Changed
- `README.md` — `/iconix-bug` added to the directory listing and the
  command-routing table; the bug-flow narrative (Step 1 — Always triage
  first) gains a three-row **Input form** table (UC-ID / Source path /
  Free-text) showing example invocations and what the Reviewer does
  first for each; mentions both entry points (`/iconix-bug` direct and
  `/iconix-next` via Orchestrator); points users at the new template
  for larger bugs with stack traces. Templates listing in the directory
  layout adds `bug-report-template.md`.
- `iconix-state-machine.puml` — `BugTriage` state's note reframed from
  single-trigger ("Triggered at any time by the Orchestrator") to
  two-entry-point ("/iconix-bug" direct, "/iconix-next" via Orchestrator).
- `agents/iconix-orchestrator.md` — `# Bug flow` Step 1 now acknowledges
  the `/iconix-bug` direct entry point for users who already know it's
  a bug (the Orchestrator's input-detection is bypassed in that case;
  same triage workflow either way).
- `docs/iconix/iconix-process-reference.md`:
  - Drift-detection sub-table row "Bug type classification (Type 1 vs
    Type 2)" kit-location cell now cites both `iconix-reviewer.md`
    `# Bug triage` and `/iconix-bug <ref>`. Status unchanged (already ✅).
  - **Ch11 #10** ("Prepare for review; participants read material in
    advance") flips from ❌ to ⚠️ — `bug-report-template.md` forces the
    bug reporter to surface affected artifact, observed-vs-expected,
    exception trace, and reproduction *before* the Reviewer is invoked,
    which partially covers "prepare review material in advance"; full
    guideline still includes a human meeting the kit does not convene.
  - Summary Coverage Matrix: Ch11 chapter row updated from `8|0|2|0`
    (80%) to `8|1|1|0` (85%). "Last reviewed" bumped to v0.9.4 with
    inline rationale.
- `iconix-init` (bash) and `iconix-init.ps1` (PowerShell) — both
  installers now copy `bug-report-template.md` to
  `docs/iconix/templates/` alongside the intake templates.
- `.github/workflows/validate.yml` — smoke test asserts
  `docs/iconix/templates/bug-report-template.md` exists after install,
  mirroring the assertions for the four intake templates.

## [0.9.3] — 2026-05-08

Two themes: (1) corrects a misattribution of book Ch2 rule #3 ("Draw the
domain model before writing use cases") — the matrix marked it ✅ because
the Orchestrator forced PO → Analyst order, but in practice neither agent
drew an initial domain model from REQs; the Analyst drew the only one
*after* UC text was already written. v0.9.3 reassigns initial domain-model
authorship to the Product Owner, as the book intends, and reframes the
Analyst's role as "refine, not create." (2) post-v0.9.0 audit of the
process-reference matrix introduces a 🚫 (Out of scope) marker so
deliberate boundaries (persona research, TDD red-green, storyboards,
human review meetings, code-header generation, UC-point estimation) stop
appearing as ❌ gaps and inflating the apparent missing-coverage count.

### Changed
- `agents/iconix-product-owner.md` — role expanded to own the **initial
  domain model**; new rule 9 mandates drawing it after REQs and before UC
  flows (book Ch2 guideline #3); adds `domain-model/domain-model.puml` to
  the artifact list; adds matching M1 checklist item.
- `agents/iconix-analyst.md` — role reframed: Analyst now **refines** the
  domain model started by the PO rather than creating it; step 7 and the
  artifact-list comment updated accordingly.
- `agents/iconix-orchestrator.md` — phase 1 description now states the
  Product Owner produces "REQs, **initial domain model**, UCs, glossary".
- `iconix-state-machine.puml` — Product Owner state machine now has an
  explicit `DraftDomainModel` substate between `DraftREQs` and `DraftUCs`,
  matching the new rule 9 ordering.
- `examples/write-customer-review/README.md` — project-wide artifacts
  callout corrected: domain model is "Product Owner drafts; Analyst
  refines as entities are discovered" (was: "Analyst owns").
- `README.md` — pipeline diagram adds the **Implementation** phase
  (Developer + Tester iterate after M3); PO bullet mentions "initial
  domain model"; templates listing adds `use-case-diagram-template.puml`
  (already present in `templates/`, was missing from the doc).
- `CLAUDE.md` — pipeline diagram adds **Implementation** as phase 9,
  matching the orchestrator and state machine.
- `docs/iconix/iconix-process-reference.md` — Ch2 rule #3 row rewritten
  to credit the PO and note the v0.9.3 correction.

### Added
- `docs/iconix/iconix-process-reference.md` — new `🚫 Out of scope`
  status marker. Six items reclassified from ❌ to 🚫 because they are
  deliberate kit boundaries, not gaps:
  - Ch1: Persona analysis (requires primary user research)
  - Ch1: TDD red-green-refactor cycle (kit derives TCs from RBs;
    "test-first thinking" is separately ⚠️ in scope per Ch12 #7)
  - Ch3 #6 / Ch4 #3: UI storyboards (external tools — Figma, Balsamiq)
  - Ch4 #2 / Ch6 #4: Human review meetings (kit produces artifacts
    *for* meetings; doesn't convene them)
  - Ch9 #2: Generate code headers (IDE/toolchain concern)
  - Ch13 #3: Estimates from UC scenarios (UC-point estimation needs
    team calibration data)
- `docs/iconix/iconix-process-reference.md` — Summary Coverage Matrix
  now shows a 🚫 column; coverage formula updated to exclude 🚫 from
  the denominator (out-of-scope items don't penalize coverage).
- `CLAUDE.md` — new **ICONIX Theory References** section pointing
  Claude at `docs/iconix/iconix-process-reference.md` (committed) and
  the gitignored `Use Case Driven Object Modeling with UML.pdf` for
  resolving methodology questions, with guidance to always read the
  PDF with the `pages` parameter.
- `CLAUDE.md` — new **Keeping README and state machine in sync**
  section instructing Claude to review `README.md` and
  `iconix-state-machine.puml` whenever a change touches the kit's
  user-facing surface.

### Fixed
- `docs/iconix/iconix-process-reference.md` — Summary Coverage Matrix
  count errors corrected: Ch4 was listed `7|2|1`, actual was `7|1|2`
  (one ⚠️, two ❌); Ch7 was listed `7|1|2`, actual was `7|0|3`. Ch7
  coverage corrects from 75% to 70%; remaining ❌ items (#10 hardware
  cost, #9 legacy default, #6 unproven tech) are genuine gaps, not
  out-of-scope.

## [0.9.2] — 2026-05-07

Closes a gap left in v0.9.0: the migration agent now reverse-engineers all
project-wide ICONIX artifacts, not just the per-feature ones. Without this,
human reviewers had to author the domain model and UC package overviews on
a second pass — even though the migration agent already had the information
needed.

### Changed
- `agents/iconix-migration.md` — two new phases added to both workflows
  (graph-assisted and code-walking fallback):
  - **Phase 4b — Domain model synthesis.** Filters the Phase 2 class model
    down to entity classes (drops Boundary / Controller classes from RBs,
    drops framework-typed fields, drops methods); maps inheritance and
    field references to is-a / has-a relationships; emits
    `domain-model/domain-model-DRAFT.puml` with provenance per class.
  - **Phase 5b — Use case package overview synthesis.** Clusters UC drafts
    by source directory / namespace (or graph community-detection in
    graph-assisted mode); emits one
    `use-case-packages/<package-slug>-DRAFT.puml` per cluster; flags any
    UC that does not fit a cluster as an orphan in the handoff report.
- `agents/iconix-migration.md` — pre-run idempotency check (Step 3) now
  detects human-edited DRAFTs of the two new artifacts; agent description
  in YAML frontmatter mentions them.
- `agents/iconix-migration.md` — *Output structure* section updated.
- `agents/iconix-migration.md` — non-HTTP entry points are now recognised
  as first-class boundaries: `BackgroundService` / `IHostedService`,
  message-bus consumers (`IConsumer<T>`, MassTransit / Azure Service Bus
  handlers), Azure Functions, AWS Lambda handlers. Phase 1 entry-point
  detection (graph-assisted + code-walking) and Phase 4 boundary mapping
  both updated. New mixed-responsibility check in Phase 4: when a
  background-service node also has direct outbound edges to entity / DB
  nodes, the agent flags the class `[VERIFY]` and recommends extracting
  a controller so the boundary stays thin.

### Fixed
- `agents/iconix-migration.md` — Phase 3 (sequence diagram extraction)
  was overpromising in graph-assisted mode. The previous wording told
  the agent to use `shortest_path` and treat the result as a sequence
  diagram, but `shortest_path` returns *one* topological route and is
  blind to branching, loops, async semantics (`await` vs
  `Task.WhenAll`), exception flow, fire-and-forget patterns, and
  polymorphic dispatch — all of which a sequence diagram must capture.
  Phase 3 now mandates a two-step extraction in both modes:
  (a) bound the call graph by enumerating **all simple paths** to leaf
  operations; (b) recover behaviour by reading the source at each
  visited node (the graph already gives `file_path` + `line_range`),
  mapping `if` / `try-catch` / loops / `await` / `Task.WhenAll` to
  PlantUML `alt` / `loop` / `par` groups. Provenance discipline
  extended: every group is marked `INFERRED (control-flow: <kw>)`
  with the source file:line cited. The agent now states the
  topology-vs-behaviour disclaimer to the user at the start of Phase 3.
- `agents/iconix-migration.md` — entry-point detection (Phase 1, both
  modes) and stereotype mapping (Phase 4 graph-assisted) were leaning
  on .NET-flavoured class-name lists. Restructured to be tech-stack
  neutral: detection is now by **responsibility shape** (universal
  signals: inbound dispatch, outbound infrastructure imports,
  conditional logic over domain values), with cross-stack reference
  tables covering C#/.NET, Java, Python, Node.js/TypeScript, Go, and
  Ruby. The agent reads `iconix.config.yaml` `stack.language` to
  weight the most likely patterns first.
- `agents/iconix-migration.md` — added explicit **Outbound Boundary**
  classification for repositories, SDK / API clients, message
  publishers, file/blob writers, and email/SMS senders. Previously
  the Phase 4 mapping recognised only inbound boundaries (controllers
  / hubs / consumers / hosted services); outbound adapters were
  silently miscategorised as Controllers because of their
  `*Service` / `*Repository` names. Outbound boundaries now render
  on the right side of their controller on the SD and carry an
  `<<outbound>>` stereotype on the RB.
- `agents/iconix-migration.md` — added a **disambiguation rule**:
  when a node's name suggests one stereotype but its imports suggest
  another, trust the imports. (A class named `OrderService` that
  imports a Stripe SDK and a DbContext is an outbound boundary's
  worth of work, not a controller.)
- `agents/iconix-migration.md` — broadened the Phase 4
  mixed-responsibility check beyond background-service-with-DB-edges:
  it now triggers on **any** boundary node (inbound or outbound) that
  carries domain conditionals in its body, recommending a Controller
  extraction so the boundary stays thin.

## [0.9.1] — 2026-05-07

### Added
- `examples/write-customer-review/` — end-to-end worked example replaying
  the canonical *Internet Bookstore / Write Customer Review* use case from
  Rosenberg & Stephens (2007), adapted to this kit's templates and the
  C# / ASP.NET Core 9 / EF Core 9 / xUnit + NSubstitute stack. 21 files
  threading one feature through every ICONIX phase:
  - 3 intake artifacts (email, transcript, feature request)
  - 1 requirement (BS-REQ-001)
  - 1 use case (BS-UC-001) with basic + 5 alternate courses
  - 1 domain model (project-wide, continuously updated)
  - 1 UC package overview (Reviews & Ratings package)
  - 1 robustness diagram (BS-RB-001)
  - 1 ADR (BS-ADR-001 — IValidatableObject vs FluentValidation vs service-layer)
  - 1 sequence diagram (BS-SD-001) with full class model
  - 1 test plan + 7 test cases covering all five V-model levels:
    - unit (BS-TC-002 rating, BS-TC-003 review length)
    - system (BS-TC-001 basic course via WebApplicationFactory, BS-TC-004 not-logged-in)
    - integration (BS-TC-007 — Testcontainers SQL Server + Service Bus emulator)
    - acceptance (BS-TC-101 — Reqnroll Gherkin, stakeholder-signed by Doug, Sarah, Linda)
    - regression (BS-TC-021 — supersedes BS-TC-003 after BS-CI-001 lands)
  - 1 change-impact report (BS-CI-001 — adding a title-length rule)
  - 1 project config (`iconix.config.example.yaml`)
- Worked-example `README.md` documents the thread map, file index, and
  traceability chain (`grep -r BS-REQ-001 examples/write-customer-review/`
  recovers the full chain).
- Demonstrates the v0.9.0 UC-package-overview methodology in context, plus
  the test-case template's `Type` field (unit | integration | system |
  acceptance | regression) and `Supersedes TC` field for regression tests.

## [0.9.0] — 2026-05-07

Closes the methodology gaps tracked in `iconix-process-reference.md` as
Ch3 #9 (use cases organised with actors and use case diagrams / packages)
and Ch4 #6 (use cases organised into packages with at least one UC diagram
per package).

### Added
- `templates/use-case-diagram-template.puml` — PlantUML template for the
  per-package UC overview diagram. Actors, package boundary as a labelled
  rectangle, in-package use cases, cross-package use cases shown outside,
  `<<include>>` / `<<extend>>` arrow guidance, and a maintenance reminder
  note
- `use-case-packages/` — new ICONIX folder seeded by both installers; one
  `<package-slug>.puml` file per UC package
- `agents/iconix-product-owner.md` — new section `# Use case packaging rules`
  with five rules covering one-package-per-UC, one-overview-per-package, how
  to draw cross-package invocations, when to update the diagram, and the
  exact-title-match rule
- `agents/iconix-product-owner.md` — three new M1 checklist items: every UC
  belongs to one package and appears on its overview, every overview entry
  has a matching UC file, no dangling cross-package `<<include>>` /
  `<<extend>>` links
- `agents/iconix-traceability.md` — four new validation checks (#10–13):
  orphan UCs (file with no package entry), ghost UCs (overview entry with
  no file), title drift (overview label mismatched against UC heading),
  dangling cross-package links

### Changed
- `iconix-init` and `iconix-init.ps1` — both create `use-case-packages/`
  during folder seeding and copy `use-case-diagram-template.puml` into
  `docs/iconix/templates/`
- `.github/workflows/validate.yml` — smoke test now asserts the new
  template and folder are present after install
- `.gitignore` — adds `/use-case-packages/` so installed projects don't
  ship their UC packages back into the kit
- `agents/iconix-traceability.md` — orphan report scope expanded to cover
  the four new UC-overview check types
- `docs/iconix/iconix-process-reference.md` — Ch3 #9 (UC packages) moved
  ⚠️ → ✅; Ch4 #6 (one UC diagram per package) moved ❌ → ✅; Ch3 coverage
  85% → 90%, Ch4 coverage 70% → 80%; "Closed in v0.9.0" entry added

## [0.8.11] — 2026-05-07

### Added
- `README.md` — `## AI agent patterns` section documenting the four Anthropic
  agent design patterns the kit applies: orchestrator → subagents, prompt
  chaining, parallelization, and evaluator / gate

## [0.8.10] — 2026-05-05

### Changed
- `.github/workflows/validate.yml` — smoke test now asserts all four intake
  templates (`intake-transcript-template.md`, `intake-brd-template.md`,
  `intake-email-template.md`, `intake-feature-request-template.md`) are
  present in `docs/iconix/templates/` after installation

## [0.8.9] — 2026-05-05

### Added
- `templates/intake-transcript-template.md` — structured template for stakeholder
  interviews and meeting notes: metadata, stakeholder profile, current-state narrative,
  pain points, desired future state, scenario walkthrough table (Who/Action/Response),
  what-if-fails probes, NFR seeds, open questions, and analyst summary with candidate
  actors, UC stubs, and REQ stubs
- `templates/intake-brd-template.md` — 13-section Business Requirements Document template:
  executive summary, business objectives, explicit scope (in/out), stakeholders/actors,
  current state, future state, functional requirements table (observable behaviour, no tech
  names), NFR table (5 categories with measurable targets), business rules, assumptions /
  constraints / dependencies, glossary, per-requirement acceptance criteria, and approvals
- `templates/intake-email-template.md` — email/written-request intake template: source
  metadata, verbatim text block, PO restatement layer (stated request, inferred goal
  `[VERIFY]`, inferred actors, scope, NFR seeds, ambiguity questions), candidate artifacts
  section, and Blocked / Ready status
- `templates/intake-feature-request-template.md` — Connextra story + Gherkin acceptance
  criteria template with inline comments mapping Given/When/Then to two-column UC format;
  includes out-of-scope section, NFR notes table (separate from Gherkin), UI/screens,
  INVEST self-check, priority, and linked artifacts
- `agents/iconix-product-owner.md` — `# Intake checklist` section: maps each input type
  to its template, defines six cross-cutting quality checks (named actor, goal vs solution,
  alternate path, quantified constraints, named screens/domain objects, scope boundary),
  enforces `[VERIFY]` for all inferences, and requires multi-UC decomposition before
  drafting any artifacts
- `iconix-init` / `iconix-init.ps1` — both installers updated to copy the four new intake
  templates into `docs/iconix/templates/` during project-scope installation

## [0.8.8] — 2026-05-05

### Changed
- `README.md` — updated to reflect all changes since v0.7.2:
  - Added `iconix-state-machine.puml` to the kit tree listing
  - `/iconix-status` description updated to reflect 6-section output (artifact inventory,
    NFR coverage, test matrix, open CI reports, milestone readiness, next action)
  - Pipeline diagram: Architect now shows "testability seams"; M2 gate notes NFR→ADR
    validation; M3 gate notes test plan existence and completeness check
  - Bug triage section: added note on `reviews/review-checklist.md` accumulation
  - Philosophy footer: corrected "six primary agents" → "ten agents, seven commands"

## [0.8.7] — 2026-05-05

### Added
- `agents/iconix-product-owner.md` — `# When to split a use case` section: five split
  signals (basic course >~6 rows, >~4 alternate courses, alternate courses cover different
  goals, "and" in UC title, unreadable RB), step-by-step split procedure with invoked UC
  reference guidance, and three "do NOT split" counter-examples; rule 3 updated to
  reference the new section

## [0.8.6] — 2026-05-05

### Added
- `agents/iconix-developer.md` — rule 8: show design patterns on the SD as lifelines;
  a pattern hidden in code but absent from SD is flagged as drift (Ch9 #6 ❌→✅)
- `agents/iconix-reviewer.md` — check #2: untyped attributes in class model flagged as
  "attribute untyped" (Ch9 #3 ❌→✅)
- `agents/iconix-tester.md` — ICONIX rules: TCs are authored before code skeletons;
  deferring TC authoring until after implementation defeats design-first intent (Ch12 #7 ❌→⚠️)

### Fixed
- `docs/iconix/iconix-process-reference.md` — Ch4 Eight-steps #8 corrected ⚠️→✅; rule was
  already implemented in v0.6.0 M1 checklist item 8 but matrix was not updated

### Changed
- `docs/iconix/iconix-process-reference.md` — Ch9 60%→80%, Ch12 80%→85%; added "Closed in
  v0.8.6"; last-reviewed bumped to v0.8.6

## [0.8.5] — 2026-05-05

### Added
- `agents/iconix-reviewer.md` — check #6: Framework vs. business logic — flags framework
  concerns mixed into business classes, boilerplate-only methods, and framework trade-offs
  without an ADR (Ch10 #7 ❌→✅, Ch10 #6 ❌→✅); `Framework/business issues` count added
  to review report summary
- `agents/iconix-reviewer.md` — Rules: Reviewer accumulates recurring defect patterns into
  `reviews/review-checklist.md` after each review (Ch11 #6 ❌→✅)
- `agents/iconix-product-owner.md` — rule 8: requirements must describe observable
  behaviour, not implementation technology; REQs naming frameworks/libraries rejected and
  rewritten as constraints (Ch13 #1 ❌→✅)
- `agents/iconix-product-owner.md` — M1 checklist: two new items — domain model abstraction
  coverage (UC nouns with no model counterpart flagged, Ch4 #10 ❌→✅) and domain model
  relationship coverage (isolated entities with real-world relationships flagged, Ch4 #9 ❌→✅)

### Changed
- `docs/iconix/iconix-process-reference.md` — Ch4 50%→70%, Ch10 70%→90%, Ch11 70%→80%,
  Ch13 80%→90%; added "Closed in v0.8.5"; last-reviewed bumped to v0.8.5

## [0.8.4] — 2026-05-05

### Added
- `agents/iconix-analyst.md` — PDR readiness check: two new gate items: data flow
  documentation (Boundary↔Entity paths must have named data in UC text or analysis notes,
  Ch6 #8 ⚠️→✅) and no-detailed-design guard (method signatures/types on RB are a blocker,
  Ch6 #2 ⚠️→✅)
- `agents/iconix-reviewer.md` — check #2 attribute completeness: entity classes with ≥2
  operations and 0 attributes flagged as "attribute-sparse" (Ch9 #7 ⚠️→✅)

### Changed
- `docs/iconix/iconix-process-reference.md` — Ch6 75%→85%, Ch9 55%→60%; added "Closed in
  v0.8.4"; last-reviewed bumped to v0.8.4

## [0.8.3] — 2026-05-05

### Added
- `agents/iconix-developer.md` — rule 6: prefactor on SD before writing code; SD is
  complete when every RB controller has a message and every message has an allocated
  operation (Ch8 #2 ⚠️→✅)
- `agents/iconix-developer.md` — rule 7: don't worry about focus of control; activation
  bars are optional detail; SD purpose is operation allocation (Ch8 #5 ❌→✅)
- `agents/iconix-tester.md` — ICONIX rules expanded: explicit fine-grained unit test rule
  (one controller operation per TC, Ch12 #1 ⚠️→✅) and caller-POV unit test rule (test the
  contract the controller exposes to its caller, Ch12 unit test sub-table ⚠️→✅)
- `templates/req-template.md` — `## Examples` section: optional but encouraged; concrete
  example + counter-example per requirement (Ch13 #2 ❌→✅)

### Changed
- `docs/iconix/iconix-process-reference.md` — Ch8 85%→100%, Ch12 75%→80%, Ch13 70%→80%;
  added "Closed in v0.8.3" section; last-reviewed bumped to v0.8.3

## [0.8.2] — 2026-05-05

### Changed
- `commands/iconix-status.md` — expanded from a 4-line stub to a structured 6-section
  report template: artifact inventory (REQ/UC/RB/SD/CLS/TC/ADR + test plan + open CI
  reports), NFR coverage from `nfr_catalog`, test coverage summary from `test-matrix.md`
  (automated vs manual, UC coverage gaps), open change impact reports with blast-radius
  and pipeline re-run status, milestone readiness (M1/PDR/CDR), and next recommended action

## [0.8.1] — 2026-05-05

### Added
- `agents/iconix-analyst.md` — `# Robustness diagram principles` section with three explicit rules:
  arrow direction is irrelevant (Ch5 #5 ❌→✅); RB is conceptual design only — no method names
  or types (Ch5 #3 ⚠️→✅); controllers are logical functions, not control classes — map to
  messages on SD, not instantiated classes (Ch5 #6 ⚠️→✅)
- `agents/iconix-product-owner.md` — rule 7: noun-verb-noun sentence structure with rewrite
  instruction (Ch3 #3 ⚠️→✅)

### Changed
- `docs/iconix/iconix-process-reference.md` — Ch3 80%→85%, Ch5 75%→100%; added "Closed in
  v0.8.1" section; last-reviewed bumped to v0.8.1

## [0.8.0] — 2026-05-05

### Added
- `agents/iconix-architect.md` — rule 5: time-box architecture work; unresolved decisions
  become `Proposed` ADRs so the pipeline is not blocked (guards against architectural
  paralysis, Ch7 #4)
- `agents/iconix-architect.md` — rule 6: every ADR must cite ≥1 REQ-ID, NFR ID, or UC-ID
  in its Context section; uncited ADRs are flagged (requirement-driven TA validation, Ch7 #5)
- `agents/iconix-architect.md` — `# Testability annotations` section: every container with
  significant business logic must have ≥1 test seam (unit / integration / system) noted in
  the container mapping; no-seam containers flagged as testability risks at M2 gate (Ch7 #3)
- `agents/iconix-architect.md` — PDR readiness checklist expanded with two new items:
  ADR upstream traceability check and container testability seam check

### Changed
- `docs/iconix/iconix-process-reference.md` — Ch7 coverage updated: #3 ⚠️→✅, #4 ❌→✅,
  #5 ❌→✅; summary table Ch7 45%→75%; added "Closed in v0.8.0" section to gap list;
  last-reviewed version bumped to v0.8.0

## [0.7.6] — 2026-05-05

### Changed
- `docs/iconix/iconix-process-reference.md` — coverage matrix updated to v0.7.5:
  - Added `_Last reviewed: v0.7.5_` to summary table
  - Replaced "Priority 2 — Out of kit scope" list with a structured
    "Documented as intentionally out-of-scope in v0.7.2" table (6 items with
    rationale column: UI storyboards, stakeholder reviews, persona analysis,
    effort estimation, code headers, TDD red-green cycle)
  - Added "Added in v0.7.3/v0.7.4/v0.7.5" sections documenting
    `test-plan-template.md`, TC `## Type` field, and state machine diagram

## [0.7.5] — 2026-05-04

### Added
- `iconix-state-machine.puml` — PlantUML state machine diagram of the full ICONIX kit
  workflow: Idle → Requirements (M1 gate) → Preliminary Design (M2 gate) → CDR Phase
  (M3 gate) → Implementation → Done; includes bug triage flow (CDRPhase / Implementation /
  Done → BugTriage → BugFix → BugVerify) and REQ change flow (any active phase →
  REQChange → Requirements); states colour-coded by stereotype: `<<agent>>` blue,
  `<<gate>>` yellow, `<<bug>>` red, `<<change>>` green

## [0.7.4] — 2026-05-04

### Changed
- `templates/test-case-template.md` — added `## Type` field
  (unit | integration | system | acceptance | regression) with inline
  guidance on which traceability fields apply per type: `Robustness
  controller` for unit only; `Sequence diagram` for unit/integration only;
  `Supersedes TC` for regression only; angle-bracket placeholders wrapped
  in backticks for correct VS Code preview rendering
- `agents/iconix-tester.md` — test case template reference now instructs
  agent to set `## Type` and omit non-applicable traceability fields

## [0.7.3] — 2026-05-04

### Added
- `templates/test-plan-template.md` — pre-CDR test plan template with five sections:
  release scope (UC table), TC inventory by type, automation status, coverage status
  (blocker check), and outstanding risks
- `agents/iconix-tester.md` — `# Pre-CDR test plan summary` now references
  `templates/test-plan-template.md` as the authoritative format
- `agents/iconix-tester.md` — `test-plan/test-plan-<date>.md` added to
  `# Artifacts you produce` with downstream consumers noted (Traceability M3 gate, Docs)
- `agents/iconix-docs.md` — `test-plan/test-plan-<date>.md` added to `# Inputs you use`;
  release notes section now includes a test coverage summary from the test plan
- `iconix-init` + `iconix-init.ps1` — both installers now copy `test-plan-template.md`
  to `docs/iconix/templates/`

## [0.7.2] — 2026-05-04

### Added
- `README.md` — `## What the kit intentionally does not cover` section: six
  documented gaps (UI storyboards, stakeholder review meetings, persona analysis,
  effort estimation, code header generation, TDD red-green cycle) each with a
  brief rationale and recommended practice for teams

## [0.7.1] — 2026-05-04

### Added
- `agents/iconix-analyst.md` — `# Invoked use cases on robustness diagrams`: when a UC
  step invokes another UC, drag the invoked UC onto the diagram as a use case node (not a
  plain controller); it connects to the triggering controller following normal connection rules

## [0.7.0] — 2026-05-04

### Added
- `agents/iconix-tester.md` — `# Test types (V-model)` table: maps each test type
  (unit / integration / system / acceptance / regression) to the ICONIX phase that
  triggers it, its primary inputs, and its scope
- `agents/iconix-tester.md` — `# Pre-CDR test plan summary` section: Tester must
  produce `test-plan/test-plan-<date>.md` before the M3 gate, covering release scope,
  TC inventory by type, automation status, coverage status, and outstanding risks
- `agents/iconix-traceability.md` — NFR validation check (#9): every NFR in
  `iconix.config.yaml` `nfr_catalog` must be cited by ≥1 ADR or container-mapping
  annotation; uncovered NFRs are flagged as orphans
- `agents/iconix-traceability.md` — NFR added to the traceability chain diagram
  (`NFR-XXX → ADR-XXX / container-mapping`)
- `agents/iconix-traceability.md` — milestone gate report now includes NFR coverage
  row and test plan existence/completeness check

## [0.6.0] — 2026-05-04

### Added
- `agents/iconix-analyst.md` — `# Domain model rules` section: six explicit constraints
  (real-world objects only, not a data model, domain model = project glossary, only real-world
  relationships, time-box to ~2 hours, domain model will not match final class diagram)
- `agents/iconix-analyst.md` — `# Boundary object naming` rule: every distinct UI screen,
  page, dialog, or API surface must appear as a **named** boundary object; generic labels
  like "web page" are rejected; vague UC text must be rewritten before diagramming

### Changed
- `agents/iconix-product-owner.md` — added rule #6: "shall" statements belong in
  `requirements/REQ-XXX.md`, not in UC text; passive-voice statements found in UC flows
  must be moved to a REQ file and replaced with the active-voice behavior they imply
- `agents/iconix-product-owner.md` — M1 checklist expanded from 5 → 8 items, aligned to the
  book's eight-step Requirements Review: fixed "per course" wording (rule is two paragraphs
  **total**, not per course); added passive-voice/shall check; added abstraction-level check
  (no "the system", "a page", "the data"); added goal-oriented framing check
- `docs/iconix/iconix-process-reference.md` — coverage matrix updated: all five
  "Not fully extracted" placeholder rows filled in (Ch5 #5, Ch6 #1, Ch7 #4/#5, Ch8 #9,
  Ch12 #7); summary table percentages recalculated with consistent formula
  (✅×1 + ⚠️×0.5) ÷ total

## [0.5.3] — 2026-05-04

### Added
- `templates/adr-template.md` — Architecture Decision Record template with Status,
  Context (REQ/NFR/UC refs), Options considered, Decision with rationale, Consequences
  table (positive/negative/risks/follow-ups), and Traceability block

### Changed
- `agents/iconix-architect.md` — replaced inline ADR template block with reference to
  `templates/adr-template.md`; artifact declaration updated to reference the file
- `iconix-init` + `iconix-init.ps1` — both installers now copy `adr-template.md`
  to `docs/iconix/templates/`

## [0.5.2] — 2026-05-04

### Added
- `templates/sequence-template.puml` — PlantUML sequence diagram template with UC step
  text embedded as `group` blocks (basic course + alternate courses shaded `#Pink`)
- `templates/req-template.md` — atomic requirement template with statement, rationale,
  acceptance criteria, priority, and traceability block
- `templates/test-case-template.md` — test case template extracted from Tester agent
  inline format; mirrors UC two-column steps and expected results exactly
- `templates/change-impact-template.md` — CI report template with blast radius tree,
  flat affected artifact table, and recommended dispatch order

### Changed
- `templates/robustness-template.puml` — now embeds full UC scenario text (basic +
  alternate courses) as a numbered comment block at the top of the file
- `agents/iconix-analyst.md` — workflow step 4 now requires UC scenario text to be
  embedded in the RB `.puml` header comment block (references robustness-template.puml)
- `agents/iconix-developer.md` — workflow step 2 now requires each UC step to be wrapped
  in a PlantUML `group` block in the SD `.puml` (references sequence-template.puml)
- `agents/iconix-product-owner.md` — artifact declarations now reference
  `req-template.md` and `use-case-template.md` explicitly
- `agents/iconix-tester.md` — replaced inline test case template block with reference
  to `templates/test-case-template.md`; file template is the authoritative format
- `agents/iconix-traceability.md` — CI report artifact declaration now references
  `templates/change-impact-template.md`
- `iconix-init` + `iconix-init.ps1` — both installers now copy all 7 templates to
  `docs/iconix/templates/` (previously only 3 were copied)

## [0.5.1] — 2026-05-04

### Fixed
- **Product Owner change mode — brand new REQ detection**: when a new REQ has no
  existing UC citations, Traceability's CI report is empty and the change mode previously
  skipped straight to editing with no affected UCs identified. Added Step 0 (check CI
  report content) and Step 1 (manual candidate identification with human confirmation)
  before any UC edits are made. Uncertain candidates are flagged with `[VERIFY]` and
  require explicit user approval before proceeding.

## [0.5.0] — 2026-05-03

### Added
- **Bug flow in Orchestrator**: new `# Bug flow` section routes bug reports through a
  mandatory triage step before dispatching to Developer:
  - Type 1 (implementation bug — code diverges from correct design): Reviewer → Developer
    bug fix mode → Tester bug verification mode; no artifacts change
  - Type 2 (design bug — design is wrong): Reviewer → Traceability impact → full REQ
    change flow
- **Bug triage in Reviewer**: new `# Bug triage` section classifies bugs as Type 1 or
  Type 2 and appends a `## Bug triage` block to the review report with root artifact,
  affected UC, rationale, and recommended next step
- **Bug fix mode in Developer**: new `# Bug fix mode` section — fixes only the code
  identified in the Reviewer's drift-report; explicitly forbids modifying SDs, class
  model, or UCs; re-runs drift detection after fix to confirm the gap is closed
- **Bug verification mode in Tester**: new `# Bug verification mode` section — re-runs
  failing TCs for Type 1 fixes; follows Change mode for Type 2 fixes; includes a
  regression check for UCs sharing classes touched by the fix
- README: documented the bug triage flow with Type 1 / Type 2 decision table and agent
  dispatch diagrams

## [0.4.1] — 2026-05-03

### Fixed
- **Migration idempotency guard**: `iconix-migration` now runs a `# Pre-run idempotency
  check` before any Phase 1 work in both modes, preventing silent overwrites on repeated
  `/iconix-migrate` runs:
  - Detects artifacts already promoted to permanent IDs (via `ids.registry.md`) and skips them
  - Detects DRAFT files modified by humans since the last run and skips them by default
  - Outputs a pre-run summary before proceeding so the user knows exactly what will be (re)generated
  - Aborts cleanly if everything is already promoted or human-edited
  - Two new rules added to `# What you never do` to reinforce the constraints

## [0.4.0] — 2026-05-03

### Added
- **Change mode for artifact-producing agents**: Product Owner, Analyst, and Tester
  each have a new `# Change mode` section. When given a `change-impact/CI-<date>.md`
  report, each agent self-scopes to the blast radius only:
  - Product Owner: updates only the affected UCs and re-runs M1 checklist scoped to those UCs
  - Analyst: updates only the affected RBs in place; updates domain model only if new entities appear
  - Tester: revises only the affected TCs and `test-matrix.md` rows; re-runs coverage gates scoped to changed UCs
- **REQ change flow in Orchestrator**: new `# REQ change flow` section drives the full
  scoped pipeline automatically via `/iconix-next` when a REQ change is detected —
  Traceability → Product Owner → M1 → Analyst → M2 → Developer+Tester (parallel) → M3

### Changed
- Orchestrator passes the CI report path in its dispatch plan so downstream agents
  can self-scope without manual instruction
- README: documented the REQ change flow, plan mode behaviour per agent,
  migration→pipeline handoff, and added a Notation & abbreviations glossary

## [0.3.0] — 2026-04-19

### Added
- **Graphify integration (Phase 1, migration agent only)**: `iconix-migration`
  now runs in graph-assisted mode when `iconix.config.yaml` enables Graphify.
  In graph-assisted mode:
  - Phase 1 (code survey) uses graph queries instead of code walking
  - Phases 2-3 (class model, sequence diagrams) seed from graph nodes/edges
  - Every artifact carries a `## Provenance` footer showing
    EXTRACTED / INFERRED / AMBIGUOUS edge counts
  - Stale graphs (>30 days) block migration; >7 days warns
- `knowledge_graph:` section in `iconix.config.yaml` template
  (disabled by default; portability preserved)
- `/iconix-graphify` slash command — bootstraps Graphify in a project
- `templates/graphify-setup.md` — full setup guide with confidence tuning,
  MCP server config, troubleshooting

### Changed
- `iconix-migration` agent now declares "operating mode" at start of every
  run (graph-assisted | code-walking)
- Orchestrator routing recognizes graph-assisted vs code-walking flow
- Installer copies Graphify setup guide into project templates

### Notes
- Other 9 agents (orchestrator, product-owner, analyst, architect,
  developer, tester, traceability, reviewer, docs) are **unchanged** in this
  release. Phase 2 will extend graph integration to architect/reviewer/
  traceability/docs once Phase 1 is validated in real use.
- This is an additive change. Existing projects on v0.2.0 continue to work
  identically without enabling `knowledge_graph`.

## [0.2.0] — 2026-04-19

### Added
- `iconix-reviewer` agent — detects drift between code and design artifacts
  (sequence diagram, class model, NFRs); produces review reports with
  BLOCK / CHANGES / APPROVE recommendations
- `iconix-docs` agent — generates user guides, developer onboarding, API
  reference, release notes, and SRE runbooks from ICONIX artifacts
- `iconix-migration` agent — reverse-engineers draft ICONIX artifacts from
  existing legacy codebases in a 7-phase workflow
- `/iconix-review`, `/iconix-docs`, `/iconix-migrate` slash commands
- PowerShell installer (`iconix-init.ps1`) for Windows users
- GitHub Actions validation workflow
- `CONTRIBUTING.md`, `LICENSE` (MIT), `CHANGELOG.md`

### Changed
- Orchestrator routing heuristics extended to cover review, docs, and
  migration flows
- Installer success message now lists all 10 agents and 6 commands

## [0.1.0] — 2026-04-19

### Added
- Initial kit with 7 agents: orchestrator, product-owner, analyst, architect,
  developer, tester, traceability
- 3 slash commands: `/iconix-next`, `/iconix-status`, `/iconix-impact`
- Bash installer (`iconix-init`) with project-scope and user-scope modes
- `iconix.config.yaml` template with prefix, stack, containers, NFRs
- Use case and robustness diagram templates
- README with install recipe and portability matrix
