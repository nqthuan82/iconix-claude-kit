---
description: "Analyze downstream impact of changing an upstream artifact. Usage: /iconix-impact REQ-042 (or a UC, RB, SD or ADR ID)"
argument-hint: "<ARTIFACT-ID>"
---

Invoke the iconix-traceability agent with the argument: $ARGUMENTS

Ask it to produce a change impact report showing every downstream artifact (UC, RB, SD, CLS, TC) that depends on $ARGUMENTS, ordered by blast radius, and, for an RB, SD or ADR, to mark it a design change (`# Change impact analysis`), and to save it as `change-impact/CI-<date>.md` (template `change-impact-template.md`; add `-r2`, `-r3` when the name is taken). The report is the change flow's record, not an ICONIX artifact: write it even though the analysis changes nothing else. Do not modify any REQ, UC, RB, SD, class model or TC — analysis only.
