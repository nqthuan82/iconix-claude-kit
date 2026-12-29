# Intake log

> Save as `intake/intake-log.md`. Owned by the Product Owner: one row per file in `intake/`,
> added at intake triage, before any REQ or UC is drafted from it. An intake with no row here
> has not been processed yet; `/iconix-next` routes it to the Product Owner.

| Intake | Received | Class | IDs created / changed | Status | Notes |
|---|---|---|---|---|---|
| <!-- 2026-04-15-email-review-photos.md --> | <!-- YYYY-MM-DD --> | <!-- NEW / CHANGE / BOTH / DUPLICATE / NO-OP / DECISION --> | <!-- PREFIX-REQ-001, PREFIX-UC-001 --> | <!-- Processed / Blocked / In change flow --> | <!-- e.g. merged with 2026-04-16-transcript-... --> |

## Classes
- **NEW**: user goals no existing REQ or UC covers. Normal flow: draft REQs and UCs, then M1.
- **CHANGE**: alters an existing REQ or UC. `# REQ change flow` (`/iconix-impact`, scoped re-gating).
- **BOTH**: split it: the new goals take the normal flow, the changes take the change flow.
- **DUPLICATE**: says nothing an existing REQ or UC does not already say. Cite that ID in Notes.
- **NO-OP**: out of scope or rejected by the stakeholder. Say why in Notes.
- **DECISION**: a `<date>-decision-<slug>.md` intake, the user's own answer (wizard or conversation). Needs no class confirmation. Notes name the artifacts it changed and why no change flow was needed (for example `UC passed M1 only`). A part that changes a REQ, or a UC that passed M2, takes the change flow: Class `DECISION + CHANGE`.

## Status
- **Processed**: every REQ/UC it led to is written and cites this intake.
- **Blocked**: its `## Status` block says Blocked or has open `[VERIFY]` items. Re-triage when it is Ready.
- **In change flow**: waiting for the impact report and scoped re-gating.
