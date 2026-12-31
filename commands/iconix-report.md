---
description: "Build the ICONIX progress report: one HTML page with each use case's steps, approvals and artifacts, in English and Vietnamese."
argument-hint: "[UC-ID ...] [--lang en|vi] [--out <file>] [--no-content] [--no-svg] [--translate <lang>]"
---

Build the progress report with the script; do not dispatch an agent and do not edit any artifact. `--translate` is the one step that is not a script (see the end).

1. Run `python3 .claude/scripts/progress_report.py $ARGUMENTS` from the project root (`python` or `py` when `python3` is missing). UC IDs in `$ARGUMENTS` go after `--uc`; leave `--translate <lang>` out (it is handled below). Without Python, say so and stop.
2. From the JSON it prints, give the path of the page (default `iconix-progress.html`, kept out of git by the installer) and one line per UC: its ID and current step (`done`, `backlog`, or the step ID such as `p91`).
3. Say once that the page shows the files of the branch that is checked out now (`git` branch in the page header).

What the page shows: an overview table (UCs × steps: requirements and use case, M1, preliminary design, M2, detailed design and tests, M3, 9.1–9.4) and, for the selected UC, its steps as a flow. Below the steps, the two change loops of the state machine page: **REQ change** (the `change-impact/CI-*.md` reports whose "Changed artifact" line names the UC, open or closed) and **bug triage** (`reviews/REVIEW-*-bug-*.md` and `bug-reports/` naming the UC, Type 1 or Type 2, or not triaged yet); an open change flow becomes the UC's current step. A second table lists each change flow and each bug as a row of its own, with its own steps: a change-impact report (`CI-*.md`) runs Input → Impact analysis → M1 (skipped for a design change) → M2 → M3 → Closed, where the re-run gates are the gate reports of the affected UCs inside the report's time window (from its first commit to the commit that closed it) and the closing reason can name the gates re-run; a bug runs Bug report → Triage, then Type 1: 9.3 → 9.2 → 9.4 (from git branches, merges and the bug-fix verification review) or Type 2: the change-impact report that cites it → Closure. Opening a flow shows its artifacts per step and the artifacts the flow changed, with the diff. A step the files cannot settle shows "cannot tell". A done step opens its artifacts with their content (Markdown rendered; PlantUML as SVG when Java and plantuml.jar are found, else the source). Each artifact is compared with the commit of the UC's latest approved gate report: unchanged, changed (with the diff), new, or an approved artifact that changed (red). A step not reached is greyed out and cannot be opened. The state comes only from `milestone-reports/` (`## Dispositions`), `phase9-cycles/` and git, so the script also runs on projects made with older kit versions; a gate whose approval it cannot find shows "done (approval not recorded)" when later work exists. The interface switches between English and Vietnamese; artifact content is shown as written, or as its translation when one exists (see below), with a button back to the original. A link such as `iconix-progress.html#uc=<UC-ID>&step=m3&lang=vi` opens one step directly.

A project that has not installed this kit version can run the script from the kit folder: `python <kit>/scripts/progress_report.py --root <project>`.

## Translations (only when `$ARGUMENTS` has `--translate <lang>`)

The page shows a translation of an artifact next to the original when `translations/<lang>/<path of the artifact>` exists. The script never translates; you do, and only when asked:

1. Run `python3 .claude/scripts/progress_report.py --translate-list <lang>` (with the same UC IDs after `--uc`, if any). By default it lists what a reviewer reads (use cases, requirements, features, analysis notes, edge cases, ADRs, glossary, change-impact reports, reviews, bug reports); `--only <folder>...` picks others, `--only all` everything (test matrix, test plan, gate reports and TCs are large). It prints the selected Markdown and `.feature` artifacts with no translation (`missing`) or one older than its original (`stale`), and `tokens_estimate`.
2. Show the user the count and the estimate and ask before translating. Translating spends the user's plan.
3. Write each translation to the `out` path the list gives. Translate the prose only. Keep unchanged: IDs, headings' IDs, file paths, code blocks, inline code, PlantUML, Gherkin keywords, table structure and links. Do not add, drop or reword content. The original stays the authority, and you do not edit it.
4. Run `python3 .claude/scripts/progress_report.py --translate-stamp <lang> <path>...` with the artifact paths. It writes the original's sha256 into the first line of each translation, so the page marks a translation "outdated" once its original changes.
5. Build the page again (step 1 above, without `--translate`).

Keep `translations/` in git with the artifacts: it is review material, not build output.
