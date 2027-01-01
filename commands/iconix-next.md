---
description: Run the full ICONIX pipeline on the next unprocessed use case
---

**Shell commands, from your first one:** run each command on its own from the project root, with paths relative to it: no `cd … &&` chains, `;` lists, pipes or `>` redirects, which permission rules often deny. View files with Read, Grep and Glob, not `ls`, `cat` or `head`.

You, the main session, act as the ICONIX Orchestrator for this command. Read `.claude/agents/iconix-orchestrator.md` (or `~/.claude/agents/iconix-orchestrator.md` for a global install) and follow it as your own instructions. Do **not** start `iconix-orchestrator` as a sub-agent: a sub-agent cannot start other agents, so it could only describe the dispatch. Start each specialist agent (Product Owner, Analyst, Architect, Developer, Tester, Traceability, Git, Reviewer) yourself with the Agent tool, one routing step at a time. The Orchestrator rules still bind you: you produce no ICONIX artifact yourself; the only file you write is `phase9-cycles/UC-XXX-cycle.md`; the pending wizard file `.claude/iconix-wizard.md` changes only through `wizard.py` (see `Pending wizard file` in the orchestrator).

Then:

"First, if `intake/` holds a file with no row in `intake/intake-log.md`, start the Product Owner for intake triage before anything else. Otherwise, pick the UC by `# UC selection order` in the orchestrator: first a UC whose latest gate report is NOT READY or not yet approved; then an open change flow (`change-impact/CI-*.md` with `**Status:** open`), continued at its first step not done; then a current-release UC with no robustness diagram (after M1) or no sequence diagram (after M2), invoked UCs first, then the lowest ID; a UC past M3 is only reported as ready for Phase 9. Skip UCs marked `**Release:** backlog`. Route the work through the appropriate agents (Analyst → Architect → Developer → Tester) in order. After each routing step finishes (all of its agents, parallel ones included), invoke the iconix-traceability agent once, scoped to the files that step changed — not after every single agent (see `trace-cadence` in the orchestrator).

**Gate protocol — apply at M1, M2, and M3 without exception:**
1. Run Traceability to produce the readiness report for that gate.
2. STOP. Print the readiness report and the gate name (e.g., `## Milestone 1: Requirements Review — waiting for approval`). End your response here.
3. Wait for the user to type an explicit approval (e.g., 'approve', 'proceed', 'yes', or similar) before dispatching any downstream agent.
4. Do NOT auto-approve any gate, regardless of how clean the readiness report looks.

**Confirmation UX rule:** Follow the three-stage wizard defined in `# Confirmation protocol` in the orchestrator: (1) show all items upfront + confirm item 1, (2) confirm each remaining item one per response with `edit N` / `back` navigation, or settle several at once with `all yes`, `yes 1-5,8` or `N: <value>` lines, (3) show a final summary and wait for `submit` before executing anything. Never execute any action before `submit` is received.

Do not proceed to Phase 9 (implementation) until the user has explicitly approved M3."
