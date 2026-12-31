---
description: "Build the ICONIX progress report: one HTML page with each use case's steps, approvals and artifacts, in English and Vietnamese."
argument-hint: "[UC-ID ...] [--lang en|vi] [--out <file>] [--no-content] [--no-svg]"
---

Build the progress report with the script; do not dispatch an agent and do not edit any artifact.

1. Run `python3 .claude/scripts/progress_report.py $ARGUMENTS` from the project root (`python` or `py` when `python3` is missing). UC IDs in `$ARGUMENTS` go after `--uc`. Without Python, say so and stop.
2. From the JSON it prints, give the path of the page (default `iconix-progress.html`, kept out of git by the installer) and one line per UC: its ID and current step (`done`, `backlog`, or the step ID such as `p91`).
3. Say once that the page shows the files of the branch that is checked out now (`git` branch in the page header).

What the page shows: an overview table (UCs × steps: requirements and use case, M1, preliminary design, M2, detailed design and tests, M3, 9.1–9.4) and, for the selected UC, its steps as a flow. Below the steps, the two change loops of the state machine page: **REQ change** (the `change-impact/CI-*.md` reports whose "Changed artifact" line names the UC, open or closed) and **bug triage** (`reviews/REVIEW-*-bug-*.md` and `bug-reports/` naming the UC, Type 1 or Type 2, or not triaged yet); an open change flow becomes the UC's current step. A done step opens its artifacts with their content (Markdown rendered; PlantUML as SVG when Java and plantuml.jar are found, else the source). Each artifact is compared with the commit of the UC's latest approved gate report: unchanged, changed (with the diff), new, or an approved artifact that changed (red). A step not reached is greyed out and cannot be opened. The state comes only from `milestone-reports/` (`## Dispositions`), `phase9-cycles/` and git, so the script also runs on projects made with older kit versions; a gate whose approval it cannot find shows "done (approval not recorded)" when later work exists. The interface switches between English and Vietnamese; artifact content is shown as written. A link such as `iconix-progress.html#uc=<UC-ID>&step=m3&lang=vi` opens one step directly.

A project that has not installed this kit version can run the script from the kit folder: `python <kit>/scripts/progress_report.py --root <project>`.
