# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Repo Is

**iconix-kit** is a portable Claude Code agent kit that applies the ICONIX software-development methodology (requirements → use cases → robustness → architecture → design → testing) to any software project. It ships 16 sub-agent definitions (`agents/`), 14 slash commands (`commands/`), installer scripts, and templates. There is no compiled code — agents and commands are Markdown files with YAML frontmatter consumed by Claude Code.

## Validation & Testing

There is no build step. Correctness is verified via CI:

```bash
# Run the full GitHub Actions validation locally via act, or inspect the steps manually:
cat .github/workflows/validate.yml
```

The workflow has five jobs:
1. **`validate-agents`**
   - **Frontmatter lint**: every `agents/*.md` must have `name` and `description`; every `commands/*.md` must have `description`.
   - **Uniqueness check**: no duplicate agent `name` values.
   - **Agents list REPL** (v1.0.114+): fails if an agent's `tools:` lacks `REPL` (see `**Code Mode.**` under `## Adding or Modifying Agents/Commands`).
   - **Agent token budget**: chars/4 per agent; warns above 10,000, fails above 12,000 (see `## Agent token budget`).
   - **Agent tool consistency check**: fails if an agent's body writes files but `tools:` lacks `Write`/`Edit` (see `## Adding or Modifying Agents/Commands`).
   - **README Model assignments sync** (v1.0.87+): fails if the `## Model assignments` table in `README.md` disagrees with any agent's `model:` frontmatter. When you change an agent's `model:`, update that table in the same change.
   - **Agent translation freshness** (v1.0.125+, warn only): flags `docs/vi/agents/` and `docs/vi/commands/` copies that are missing or stale (see `## Vietnamese agent and command translations`), missing or stale Vietnamese page strings in `docs/i18n/` (v1.0.129+), and a `docs/iconix-state-machine.html` header version that differs from the newest CHANGELOG entry (v1.0.128+; see item 4 of `## Keeping README and state machine in sync`), and page coverage gaps (v1.0.175+): a state panel that does not mention a folder its agent lists under `# Artifacts you produce`, or a `*.enabled` switch of `templates/iconix.config.yaml` that no page string mentions.
2. **`validate-plantuml`**: every `.puml` must pass `plantuml -checkonly` and contain at least one declaration or arrow.
3. **`smoke-test-installer`** (Linux, bash): runs `iconix-init` in a scratch directory and asserts the expected files, folders and config sections exist.
4. **`smoke-test-installer-windows`** (Windows PowerShell 5.1): the same for `iconix-init.ps1`. When you add a file the installer must copy, add an assertion to **both** smoke tests.
5. **`test-scripts`**: `python -m pytest scripts/tests/ tools/tests/ -q` on Python 3.10 (the documented minimum), Linux and Windows.

To manually smoke-test the installer:
```bash
bash iconix-init --source . --prefix TEST --language typescript /tmp/smoke-test-project
# Verify: .claude/agents/ has ≥10 files, .claude/commands/ exists, iconix.config.yaml created
```

For Windows:
```powershell
.\iconix-init.ps1 -Source . -Prefix TEST -Language typescript -Target C:\Temp\smoke-test
```

## Architecture

### Agent Pipeline Order

Agents are not standalone — the Orchestrator enforces phase gates:

```
Product Owner → (M1 gate) → Analyst → Architect → (M2 gate) → Developer → Tester → (M3 gate) → Implementation
                                                                      ↑
                                                          Traceability runs at every gate
```

Implementation is phase 9 in `iconix-orchestrator.md` — Developer + Tester iterate after M3 to build to the approved design and fix drift surfaced by the Reviewer.

`iconix-orchestrator.md` is the entry point for `/iconix-next`. It never produces artifacts itself — it routes work and enforces that upstream phases are complete before dispatching downstream agents.

### Methodology-in-Config Split

Agent system prompts encode **ICONIX rules** (e.g., the four robustness diagram connection constraints, two-column UC format, max 3 revisions per artifact). Stack-specific details (language, test framework, containers, NFR catalog) live in `iconix.config.yaml` per project. When modifying agent behavior, distinguish between changes to the ICONIX process (edit the agent `.md`) vs. changes to a project's tech context (edit `iconix.config.yaml`).

### Traceability ID Chain

Every artifact carries a `## Traceability` section. The enforced chain is:
```
REQ-XXX → UC-XXX → RB-XXX → SD-XXX → CLS-<Name> → TC-XXX
```
IDs use the format `<PREFIX>-<TYPE>-<NNN>` where PREFIX comes from `iconix.config.yaml`; classes are the exception, `<PREFIX>-CLS-<ClassName>` (the class-model name, never numbered or allocated). IDs are **never reused** — the Traceability Agent validates this at each milestone gate and reports orphans.

### Migration reads the code directly

The Migration sub-agents walk the source code (Glob / Grep / Read); there is one mode, `code-walking`. Findings carry confidence labels: `EXTRACTED` (read directly from code, schema, config or an API spec), `INFERRED` (from naming, comments or conventions), `AMBIGUOUS` (always a `[VERIFY]` item). The Graphify knowledge-graph mode was removed in v1.0.131.

## ICONIX Theory References

When reviewing ICONIX artifacts (use cases, robustness diagrams, sequence diagrams, domain models, test cases) or auditing the kit itself for methodology compliance, treat these as the authoritative sources:

- **`docs/iconix/iconix-process-reference.md`** (committed) — coverage matrix mapping every Top 10 list and key rule from Rosenberg & Stephens to the agent/template/command that enforces it, with a ✅/⚠️/❌ status per rule. **Look here first** to find which agent owns a given ICONIX rule and whether it's currently enforced. Use it to detect mismatches between an artifact and the rule it's supposed to satisfy.
- **`Use Case Driven Object Modeling with UML.pdf`** — Doug Rosenberg & Matt Stephens (Apress, 2007), the canonical ICONIX text. **Gitignored** (copyrighted), so only available on machines where the user has placed it locally. When present, use it as the source of truth for resolving ambiguities the matrix doesn't settle (e.g., subtle robustness-diagram connection rules, exact GRASP application). The file is large — always read with the `pages` parameter for a specific chapter range, never the whole file. If the PDF is not present locally, fall back to the reference matrix and say so explicitly.

When flagging a possible methodology violation (e.g., a robustness diagram with boundary→entity links, a UC missing alternate courses, a sequence diagram with controllers calling boundaries directly), cite the specific rule from the matrix — and quote the relevant passage from the book when available — rather than asserting it from memory.

## Adding or Modifying Agents/Commands

Each agent file must have YAML frontmatter at the top:
```yaml
---
name: iconix-<role>
description: <one-line summary>
---
```

Each command file must have:
```yaml
---
description: <one-line summary>
---
```

Missing or malformed frontmatter will fail CI. Agent names must be globally unique across all files in `agents/`.

**Code Mode.** Every agent's `tools:` list ends with `REPL` (v1.0.113+). Claude Code fixes a sub-agent's tools when it starts the agent, so an agent cannot switch Code Mode on at run time: listing `REPL` makes the sub-agent use Code Mode when the session has it on (`CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=1`) and ordinary tool calls otherwise. Add `REPL` to every new agent.

**Tool-list discipline.** The `tools:` field must list every tool the agent's body
actually invokes. CI step `Agent tool consistency check` (v1.0.68+) scans each
agent for file-writing action verbs (`Produce`, `Save`, `Create`, `Write`, `Refine`,
`Append`, `Update`, `Aggregate`, `Emit`) paired with backticked paths ending in
`.md` / `.puml` / `.json` / `.yaml` / `.sh`, plus the `# Artifacts you produce`
section header. If either signal fires and the `tools:` list lacks both `Write`
and `Edit`, the build fails. Past bugs that motivated this gate:
- v1.0.58 — `iconix-reviewer` body produced `reviews/REVIEW-*.md` but tools omitted `Write`
- v1.0.62 — `iconix-metrics` body wrote `metrics/snapshot-*.md` but tools omitted `Write`

The check also warns (does not fail) on descriptions containing version tags like
`v0.9.7+` — descriptions should be evergreen; version notes belong in CHANGELOG.

## Agent token budget

**Priority instruction:** Token size is a first-class concern when modifying agent files. Check impact before and after every non-trivial change.

Current budget status (chars/4 estimate, refresh when files change materially):

| Agent | Approximate tokens | Status |
|---|---|---|
| `iconix-migration-semantic.md` | ~8,840 | ✅ (one code-walking workflow since v1.0.131; [VERIFY] tier tables → `migration-verify-tiers-reference.md`; Phase 5d/6 lookup tables → `migration-phase5d-reference.md`, v1.0.85) |
| `iconix-migration-structural.md` | ~6,600 | ✅ (one code-walking workflow since v1.0.131) |
| `iconix-migration-infra.md` | ~7,880 | ✅ (Steps 0–4 detection moved to `migration_preflight.py` + fallback reference in v1.0.82) |
| `iconix-migration.md` (router) | ~1,590 | ✅ |
| `iconix-traceability.md` | ~7,880 | ✅ |
| All other agents | ≤ ~8,320 each (largest: `iconix-orchestrator.md` ~8,500 after the v1.0.200 merge-reference extract, `iconix-tester.md` ~8,500, `iconix-architect.md` ~8,300) | ✅ |

Reference files extracted (loaded on-demand by the cited agent):
- `docs/iconix/templates/migration-schema-detection-reference.md` — semantic Phase 5c
- `docs/iconix/templates/migration-stack-patterns-reference.md` — structural Phases 1, 1b, 3, 4
- `docs/iconix/templates/migration-preflight-fallback-reference.md` — infra Steps 0–4 manual fallback (when `python3` absent)
- `docs/iconix/templates/promote-fallback-reference.md` — traceability/`/iconix-promote` manual fallback (when `python3` absent)
- `docs/iconix/templates/migration-verify-tiers-reference.md` — semantic [VERIFY] HIGH/MEDIUM/LOW tier tables (Phases 5–7)
- `docs/iconix/templates/migration-phase5d-reference.md` — semantic Phase 5d Track V/D tables, classification, UC match, Phase 6 test patterns
- `docs/iconix/templates/architecture-style-reference.md` — Architect decision rule 9: style choice method, partitioning, styles, costs of going distributed
- `docs/iconix/templates/nfr-characteristics-reference.md` — Architect `# Architecture characteristics`: goals → characteristics, composite split, implicit cues, statistics, fitness functions
- `docs/iconix/templates/e2e-performance-reference.md` — Tester `# E2E and performance tests` and the Orchestrator release gate: container environment, e2e runs, release smoke, load tests
- `docs/iconix/templates/phase9-merge-reference.md` — Orchestrator 9.4: the six merge steps (Exit before the PR, PR and CI STOPs, manual merge, the merge-SHA commit, docs sync) and the Phase 9 exit release checks
- `docs/iconix/templates/security-reference.md` — security pack (`security.enabled`): baseline, relevance rule, threat model, security TCs, review check 9, tool evidence
- `docs/iconix/templates/ux-reference.md` — UX pack (`ux.enabled`): sketches per screen, RB boundary check, accessibility, review
- `docs/iconix/templates/governance-reference.md` — risk tiers (`risk.enabled`), tracker linkage (`tracker.kind`), review policy (`REVIEW.md`)
- `docs/iconix/templates/operations-reference.md` — operations pack (`operations.enabled`): OpenTelemetry baseline, signals per NFR, instrumentation, observability TCs, runbooks and deploy checklist, Maintain loop
- `docs/iconix/templates/data-migration-reference.md` — data migrations pack (`data_migrations.enabled`): roles, expand/contract, large tables and backfill, migration and rehearsal TCs, checks
- `docs/iconix/templates/policy-reference.md` — organization policy sources (`policies.sources`): who consults which `use_for`, citing, `Policy conflict:` lines, gate-report sections

**Deterministic-logic venue (SDK Hybrid — Option B, v1.0.82+):** mechanical steps —
migration routing, checkpoint I/O, ID allocation, pre-flight idempotency detection, the
already-promoted scan, DRAFT promotion, the PlantUML syntax check (`check_puml.py`), the mechanical traceability refresh with gate-report provenance (`trace_refresh.py`), the pending-wizard file (`wizard.py`), the progress report (`progress_report.py`), the installer's permission and hook merge (`settings_merge.py`) the gate guardrail hook (`gate_guard.py`) and the Maintain-loop detection (`maintain_detect.py`) — live in `.claude/scripts/*.py` (stdlib-only,
invoked via the Bash tool). The affected agents (`iconix-migration`, `-infra`,
`-semantic`, `iconix-traceability`) carry a `<gate>` telling them to **trust the script's
JSON** and fall back to in-prompt logic / an on-demand fallback reference only when
`python3` is absent. This is execution-venue only — the ID format, `[VERIFY]` gate
semantics, and the REQ→UC→RB→SD→CLS→TC chain are unchanged, so no process-reference-matrix
row changes status. Scripts are tested by `scripts/tests/` (pytest, Linux + Windows in CI).

**CI enforcement (v1.0.60+):** `.github/workflows/validate.yml` step **Agent token budget**
measures chars/4 for every `agents/*.md`, warns past 10,000 tokens, hard-fails past 12,000.
Drift past the soft ceiling used to be invisible (structural silently grew from 7.1K to
9.75K between v1.0.40 and v1.0.58); the check now surfaces it on every PR.

Before adding content to any agent that is near or over budget:

1. **Extract lookup tables to a reference file** — move static reference material (language detection tables, cross-stack lookup grids, enum lists) to `docs/iconix/templates/` and replace with a single `Read <file> before Step X` instruction. This is how Phase 5c BDD tables were moved to `migration-schema-detection-reference.md` (~6K tokens saved in semantic) and how Phase 1/1b/3/4 cross-stack patterns were moved to `migration-stack-patterns-reference.md` (~1.7K tokens saved in structural).

2. **Grep before writing** — if the same instruction already exists in another agent, do not duplicate it; reference or cross-link instead.

3. **Prefer XML gate tags over markdown headers** for mandatory STOP points — they are shorter and more reliably parsed at long context: `<gate id="x" mandatory="true">...</gate>`.

4. **Watch the migration sub-agents.** If `iconix-migration-structural.md` or `iconix-migration-semantic.md` crosses ~9,500 tokens again, the next extract target is the Phase 4b domain-model filter rules (structural) or the BDD-DRAFT feature-block output templates (semantic — currently the largest remaining inline block).

## Vietnamese agent and command translations

`docs/vi/agents/<name>.md` is a 1:1 Vietnamese review copy of `agents/<name>.md`, and `docs/vi/commands/<name>.md` of `commands/<name>.md`; they are shown on the agent and command pages of `docs/iconix-state-machine.html`. They are documentation only and are never installed or loaded. Each copy starts with `<!-- vi-source: <agents|commands>/<name>.md sha256=<hex> -->`.

When you change an agent or a command: re-translate the changed parts in its copy (prose in Vietnamese; frontmatter, code blocks, inline code, paths, IDs, `$ARGUMENTS` and `<gate>` tag lines unchanged), then run `python tools/build_agent_docs.py --stamp <name>` (a command: `--stamp commands/<name>`) and `python tools/build_agent_docs.py` to re-embed. CI step **Agent translation freshness** warns (never fails) on missing or stale copies and on an out-of-date HTML.

## Agent prompt discipline

When adding or modifying an instruction in any `agents/*.md` file, before writing:

1. **State ownership explicitly.** Ask: "If this behavior were wrong, which agent's
   *role* would be violated?" — that is the agent that owns the instruction.

   | Responsibility | Owner agent |
   |---|---|
   | Drift detection between code and design | Reviewer |
   | ID allocation rules, `ids.registry.md`, ID validation, DRAFT promotion (each producing agent allocates its own IDs via `ids.py`) | Traceability |
   | Phase routing, gate enforcement | Orchestrator |
   | Code generation, unit test bodies | Developer |
   | Test plan, integration/system/acceptance tests | Tester |
   | Container mapping, stack decisions, ADRs | Architect |
   | Use case text, robustness diagrams | Analyst |
   | Actor goals, requirements | Product Owner |
   | Reverse-engineering existing code | Migration |

2. **Grep before writing.** Before adding new behavior to Agent X, grep the other
   agent files for the same concept — if it already exists in Agent Y, do not
   duplicate it; reference or cross-link instead.

3. **Cross-agent instructions go in the receiving agent.** If Agent A requires Agent B
   to do something, write the instruction in Agent B's file. Agent A may say
   "Agent B will handle X" but must not encode B's logic.

## Installing Into a Project

```bash
# Bash (Linux/macOS)
bash iconix-init --source /path/to/iconix-kit --prefix MYPRJ --language csharp

# PowerShell (Windows)
.\iconix-init.ps1 -Source . -Prefix MYPRJ -Language csharp

# Global install (all projects)
bash iconix-init --source . --global
```

After install: edit `.claude/iconix.config.yaml` to add containers and NFR catalog path, then open Claude Code and run `/iconix-next`.

## Auditing kit changes against ICONIX Theory

Whenever a change in this conversation touches the kit's **methodology surface** — anything that encodes an ICONIX rule, gate, or process step — audit it against the references in `## ICONIX Theory References` (above) before treating the change as complete. This is what keeps the kit faithful to the source methodology over time and prevents drift from accumulating one well-intentioned edit at a time.

Treat the following as methodology-surface changes:
- Agent system prompts (`agents/*.md`) — rules listed under headings like `# ICONIX rules`, `# Domain model rules`, milestone checklists, phase order, artifact responsibilities
- Templates (`templates/*`) — section structure, mandatory fields, traceability blocks
- Milestone gate criteria (M1 / M2 / M3) wherever defined
- Pipeline order in `iconix-orchestrator.md` and `iconix-state-machine.puml`
- The process reference matrix itself (`docs/iconix/iconix-process-reference.md`)
- Commands that introduce methodology semantics (e.g., `/iconix-impact`, `/iconix-bug`)

Tooling-only changes (installer scripts, CI workflow, version bumps, typo fixes, methodology-neutral bug fixes, formatting) do **not** require a theory audit.

For each methodology-surface change, before treating it complete:

1. **Cite the matrix row.** Find the rule in `docs/iconix/iconix-process-reference.md` that the change implements, modifies, or contradicts. Quote the chapter and rule number in the response (e.g., "Ch2 #3 — Draw the domain model before writing use cases").
2. **Verify against the book** when the matrix does not fully resolve the question. Read `Use Case Driven Object Modeling with UML.pdf` with the `pages` parameter for the relevant chapter range — never the whole file. Quote the relevant passage. If the PDF is not present locally, say so explicitly and proceed using the matrix alone.
3. **Update the matrix in the same change** if the kit's coverage status for any rule has shifted (✅ ⚠️ ❌ 🚫). Bump the "Last reviewed" version line. Re-check the chapter's ✅/⚠️/❌/🚫 counts in the Summary Coverage Matrix.
4. **Surface contradictions.** If the proposed change conflicts with the book or matrix, do not silently introduce it. Flag the conflict and let the user decide whether to revise the change or revise the matrix row (with a justification).

In the response, mention which rules were audited, what was cited, and whether the matrix was updated. If a change initially appeared methodology-relevant but turned out not to be, say so explicitly so the user knows the audit was considered and consciously skipped.

Same applicability as the sync rule below: this fires while Claude is actively making or reviewing changes in Claude Code; it does not fire for edits made outside Claude Code.

## Keeping README and state machine in sync

Whenever a change in this conversation touches the kit's user-facing surface — files under `agents/`, `commands/`, `templates/`, the installers (`iconix-init`, `iconix-init.ps1`), `templates/iconix.config.yaml`, the directory layout, or the agent pipeline / milestone gates — review all of these before treating the change as complete:

1. **`README.md`** — confirm it still accurately states the agent count, the command list, installer flags, and any examples that reference renamed or removed items.
2. **`iconix-state-machine.puml`** (root) — confirm states, transitions, M1/M2/M3 gates, and agent labels still match the pipeline. If a new agent, gate, or transition was introduced or one was renamed/removed, update the diagram in the same change.
3. **`README.md` `## Project layout` section** — confirm it still reflects every directory that `iconix-init` creates, every directory any agent writes to, and every file the installer drops. Update in the same change when any of these fire:
   - Installer `$folders` array or `Copy-Item` calls change (new folder or template destination)
   - An agent starts writing to a directory not already listed in the layout
   - A new git-integration provider path is added
   - A new template file is added to `docs/iconix/templates/`
4. **`docs/iconix-state-machine.html`** — the hand-written parts: the pipeline and migration diagrams (states, transitions, notes), the Vietnamese panel of every state and transition, the template and command catalogues, the scenarios, and the agent → state map (`AGMAP`, `AGROLE`). The page is bilingual (EN default, VI): its text lives in `docs/i18n/state-machine.en.json` (the source, written first) and `docs/i18n/state-machine.vi.json` (the translation), keyed `ST.<id>.title|html`, `ED.<id>.html`, `TPL.<id>.g|d`, `CMD.<id>.g|ag|d`, `SCEN.<n>.n`, `ui.*`, …; the HTML keeps only structure. Update the English string, then the Vietnamese one, run `python tools/build_agent_docs.py --stamp-i18n <key>` and `python tools/build_agent_docs.py`. Then set the header version (`iconix-kit vX.Y.Z`) to the new CHANGELOG version, which records that the page was reviewed for that release. The full agent and command texts embedded in the page follow `## Vietnamese agent and command translations` instead.

If a mismatch is found, fix it in the same change rather than deferring. Mention in the response which files were updated and why.

This is a CLAUDE.md instruction, so it applies while Claude is actively making or reviewing changes; it does not fire for edits made outside Claude Code. A PostToolUse hook at `.claude/settings.json` (calling `.claude/hooks/check-iconix-surface.sh`, added in v1.0.60) provides a complementary stderr reminder whenever an in-session Edit/Write touches the user-facing surface — but the hook is non-blocking and only fires after Claude Code has loaded the settings file, so the in-prompt rule above remains primary.

## Kit evals (F3, level A)

Before a release that changes `agents/`, `commands/`, `templates/` or `scripts/`, offer to run `python tools/run_evals.py` (see `evals/README.md`; it spends the user's Claude plan, about $0.5–3 per case, so ask first) and put its summary line in the CHANGELOG entry. A defect found in a trial or a project becomes a new case in `evals/cases/`. CI runs only the runner's own tests.

## Commit workflow

Before committing any changes to this repo:
1. Update `CHANGELOG.md` with a new version entry describing what changed and why.
2. Show the user the planned commit message and wait for explicit acceptance.
3. Only then run `git commit`.

Never commit without completing both steps first.
