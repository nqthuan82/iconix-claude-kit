# UX reference (UI sketches and accessibility)

Loaded on demand when `ux.enabled: true`, by the Product Owner (M1), Analyst (M2), Tester and Reviewer. It fills the book's storyboard guidance (Rosenberg & Stephens, Ch3 #6 "Use UI storyboards and attach them to use cases", Ch4 #3 "UCs supplemented with storyboard / screen mock-up / GUI prototype"). Sketches are low fidelity and exist to check the use case: what the user sees and does at each step. Visual design (colours, fonts, spacing, branding) belongs to the designer and is only linked (`ux.design_link`).

## 1. Sketches (Product Owner, M1)

- One sketch per screen the UC names: `ui-sketches/<PREFIX>-UC-XXX-<screen-slug>.puml` from `templates/ui-sketch-template.puml` (PlantUML Salt; `ux.format: markdown` gives `.md` wireframes instead). `<screen-slug>` is the screen's name in lower case with dashes, the same name the RB boundary will use.
- The header cites the UC steps the screen serves. Field labels use domain-model names; actions match the UC's verbs.
- Run `python3 .claude/scripts/check_puml.py ui-sketches/` and show the sketches in the business review.
- A screen reused from another UC is not sketched again: its RB boundary carries `<<from_<PREFIX>-UC-XXX>>`.

## 2. Robustness check (Analyst, M2)

Every boundary on the RB that is a screen has a sketch. Boundaries stereotyped `<<api>>`, `<<external>>`, `<<system>>` or `<<from_…>>` are exempt. A screen found during robustness analysis gets a sketch in the same change (the Analyst drafts it, the PO confirms it at M2), like the UC text it disambiguates. Field labels match entity attributes. `trace_refresh.py`: `boundary_without_sketch` blocks M2; `sketch_without_uc` (a sketch whose UC does not exist) is a finding for the PO.

## 3. Accessibility (Tester)

With `ux.accessibility: wcag-2.2-aa`, each e2e TC that opens a screen also runs an automated accessibility scan (e.g. axe-core through the e2e tool) in the package C container environment. A level A or AA violation fails the TC. Automated scans find only part of WCAG; manual checks (keyboard only, screen reader) are listed in the release smoke as `[manual]`.

## 4. Review (Reviewer, Phase 9)

An implemented screen that lacks a field or action of its sketch, renames a domain field, or adds a screen with no sketch is `[DRIFT]`: fix the code or update the sketch through the change flow.
