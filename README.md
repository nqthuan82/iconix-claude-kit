# ICONIX Claude Code Kit

A reusable set of Claude Code sub-agents and commands that apply the ICONIX
software-development process (Rosenberg & Stephens) to any project.

**Interactive process map:** [ICONIX state machine](https://nqthuan82.github.io/iconix-claude-kit/docs/iconix-state-machine.html) — the full
pipeline and migration diagrams, gates, templates, commands and every agent's
text, in English or Vietnamese (source: `docs/iconix-state-machine.html`).

## What's inside

```
iconix-kit/
├── iconix-init              # installer CLI (bash)
├── iconix-init.ps1          # installer CLI (PowerShell)
├── iconix-state-machine.puml  # PlantUML state machine of the full kit workflow
├── BACKLOG.md               # proposed enhancements not yet scheduled (status, design, trade-offs per entry)
├── tools/                   # kit-maintenance tools, never installed (build_agent_docs.py embeds agent and command docs into the state machine HTML)
├── docs/vi/agents/          # Vietnamese review copies of agents/*.md, stamped with the source sha256
├── docs/vi/commands/        # Vietnamese review copies of commands/*.md, stamped the same way
├── docs/i18n/               # state machine page text: state-machine.en.json (source) + .vi.json (translation)
├── agents/                  # Claude Code sub-agent definitions
│   ├── iconix-orchestrator.md
│   ├── iconix-product-owner.md
│   ├── iconix-analyst.md
│   ├── iconix-architect.md
│   ├── iconix-developer.md
│   ├── iconix-tester.md
│   ├── iconix-traceability.md
│   ├── iconix-reviewer.md     # code ↔ design drift detection
│   ├── iconix-git.md          # branch/PR/commit hygiene; provider-agnostic (v0.9.5+)
│   ├── iconix-metrics.md      # project metrics + audit-friendly snapshots (v0.9.7+)
│   ├── iconix-upgrade.md      # kit-version migration; never modifies project artifacts (v0.9.9+)
│   ├── iconix-docs.md         # user / dev / API doc generation
│   ├── iconix-migration.md    # retrofit ICONIX onto legacy code — router
│   ├── iconix-migration-infra.md      # migration Phase 0: pre-flight, dep recon (v1.0.47+)
│   ├── iconix-migration-structural.md # migration Phases 0–4b: survey, class model, SDs, RBs (v1.0.47+)
│   └── iconix-migration-semantic.md   # migration Phases 5–7: UCs, BDD, rules, handoff (v1.0.47+)
├── commands/                # Claude Code slash commands
│   ├── iconix-next.md
│   ├── iconix-status.md
│   ├── iconix-impact.md
│   ├── iconix-review.md
│   ├── iconix-bug.md          # bug triage entry point (Type 1 vs Type 2)
│   ├── iconix-pr.md           # open phase-appropriate PR (v0.9.5+)
│   ├── iconix-trace-check.md  # local trace validation, mirrors CI gate (v0.9.5+)
│   ├── iconix-report.md       # HTML progress report per UC (script, no agent)
│   ├── iconix-concurrent.md   # detect class-level conflicts between in-flight UCs (v0.9.6+)
│   ├── iconix-metrics.md      # produce metrics snapshot (markdown + JSON) (v0.9.7+)
│   ├── iconix-upgrade.md      # migrate kit installation to current version (v0.9.9+)
│   ├── iconix-docs.md
│   ├── iconix-migrate.md
│   ├── iconix-promote.md      # promote reviewed migration DRAFTs to permanent IDs
└── templates/               # per-project templates
    ├── iconix.config.yaml
    ├── req-template.md          # atomic requirement
    ├── use-case-template.md
    ├── use-case-diagram-template.puml   # one PlantUML diagram per UC package
    ├── domain-model-initial-template.puml  # PO's initial domain model draft (v0.9.10+)
    ├── robustness-template.puml # includes UC scenario text as comment block
    ├── sequence-template.puml   # UC steps as group blocks
    ├── test-case-template.md
    ├── test-plan-template.md
    ├── adr-template.md          # architecture decision record
    ├── container-mapping-template.md       # per-UC container mapping (v0.9.14+)
    ├── nfr-annotations-template.md         # per-UC NFR enforcement (v0.9.14+)
    ├── nfr-catalog-template.md             # project-wide NFR catalog (v0.9.14+)
    ├── system-architecture-template.md        # canonical architecture doc scaffold (C4-flavoured)
    ├── architecture-package-map-template.md  # CODE/deployment packages (v0.9.14+)
    ├── integration-surface-template.md     # external touchpoints (v0.9.14+)
    ├── milestone-report-template.md        # M1/M2/M3 readiness format (v0.9.18+)
    ├── traceability-matrix-template.md     # REQ↔UC↔RB↔SD↔CLS↔TC + BR-NNN matrix (v1.0.40+)
    ├── class-model-template.puml           # detailed static model (v0.9.19+)
    ├── cdr-report-template.md              # per-UC M3 readiness report (v0.9.19+)
    ├── edge-case-report-template.md        # per-UC edge-case enumeration (v0.9.20+)
    ├── test-matrix-template.md             # living REQ↔UC↔TC matrix (v0.9.20+)
    ├── feature-template.feature            # Gherkin BDD feature file scaffold (v0.9.48+)
    ├── change-impact-template.md
    ├── intake-transcript-template.md   # stakeholder interview / meeting notes
    ├── intake-brd-template.md          # Business Requirements Document
    ├── intake-email-template.md        # email or written request
    ├── intake-feature-request-template.md  # feature request / ticket / user story
    ├── intake-log-template.md          # intake/intake-log.md — one row per triaged intake
    ├── bug-report-template.md          # optional structured input for /iconix-bug
    ├── concurrent-touch-template.md    # M2-gate concurrent-touch report format (v0.9.6+)
    ├── phase9-cycle-template.md        # optional Phase 9 cycle log format (v0.9.8+)
    ├── metrics-snapshot-template.md    # markdown format for metrics snapshots (v0.9.7+)
    ├── metrics-schema.json             # JSON schema for snapshot output (v0.9.7+)
    ├── upgrade-report-template.md      # kit-version upgrade report format (v0.9.9+)
    ├── handoff-report-template.md      # migration handoff report format (v0.9.44+)
    ├── business-rules-template.md      # business rules catalog scaffold (greenfield + migration) (v1.0.44+); examples BR-NNN.N (v1.0.149+)
    ├── business-review-template.md     # one-page business review per UC at M1 (v1.0.149+)
    ├── threat-model-template.md        # STRIDE threat model per security-relevant UC at M2 (v1.0.151+)
    └── git-integration/                # v0.9.5+ — provider-agnostic + provider-specific
        ├── README.md
        ├── branch-conventions.md       # branch naming reference (any provider)
        ├── commit-conventions.md       # commit message format (any provider)
        ├── generic/
        │   ├── validate-traceability.sh   # core merge-gate validator
        │   └── pre-commit              # git hook: approved artifacts changed outside Claude Code (v1.0.186+)
        ├── github/                     # workflows + PR templates (per phase)
        └── azure-devops/               # pipeline + PR templates (per phase)
docs/
└── iconix/
    └── templates/                      # reference files loaded on-demand by agents (not user-facing)
        ├── migration-schema-detection-reference.md  # Track B1-B5 / Track C lookup tables → migration-semantic Phase 5c (v1.0.47+)
        ├── migration-stack-patterns-reference.md    # Block A-D cross-stack patterns → migration-structural Phases 1/1b/3/4 (v1.0.59+)
        ├── migration-verify-tiers-reference.md      # [VERIFY] HIGH/MEDIUM/LOW severity tables → migration-semantic Phases 5-7 (v1.0.85+)
        ├── migration-phase5d-reference.md           # Track V/D tables, classification, UC match, Phase 6 test patterns → migration-semantic (v1.0.85+)
        ├── architecture-style-reference.md          # style choice method, partitioning, styles, costs of distribution → Architect decision rule 9 (v1.0.136+)
        ├── nfr-characteristics-reference.md         # goals → characteristics, composite split, implicit cues, statistics, fitness functions → Architect (v1.0.137+)
        ├── e2e-performance-reference.md
    ├── phase9-merge-reference.md             # container environment, e2e runs, release smoke, load tests → Tester, Orchestrator release gate (v1.0.149+)
        ├── phase9-merge-reference.md                # 9.4 merge steps and Phase 9 exit release checks → Orchestrator (v1.0.200+)
        ├── security-reference.md                    # security pack: baseline (STRIDE, OWASP ASVS, Top 10), checks → PO, Architect, Tester, Reviewer (v1.0.151+)
        ├── policy-reference.md                      # organization policy sources: consulting, citing, conflicts → PO, Architect, packs, Traceability (v1.0.153+)
        ├── data-migration-reference.md              # data migrations pack: roles, expand/contract, large tables, migration TCs, checks → Architect, Developer, Tester, Reviewer (v1.0.154+)
        ├── operations-reference.md                  # operations pack: OpenTelemetry baseline, signals per NFR, observability TCs, runbooks, deploy checklist, Maintain loop (v1.0.156+)
        ├── ux-reference.md                          # UX pack: sketches per screen, RB check, accessibility, review → PO, Analyst, Tester, Reviewer (v1.0.157+)
        └── governance-reference.md                  # risk tiers, tracker linkage, review policy → PO, Orchestrator, Git, Reviewer (v1.0.157+)
```

## Install into a project

```bash
# Option A: from a local clone of this kit
./iconix-init --source /path/to/iconix-kit --prefix MYPRJ --language csharp

# Option B: globally (agents available in every project on your machine)
./iconix-init --global --source /path/to/iconix-kit

# Option C: from a git repository
./iconix-init --source https://github.com/your-org/iconix-claude-kit.git --prefix ACME

# Option D: into another directory (created if missing); PowerShell: -Target
./iconix-init --source /path/to/iconix-kit --prefix MYPRJ --target ../my-project
```

## Project scope vs user scope

- **Project scope** (`./iconix-init`): installs into `./.claude/` and seeds
  `iconix.config.yaml` + the ICONIX folder structure. Recommended when
  different projects have different prefixes, stacks, or architectures.
- **User scope** (`--global`): installs into `~/.claude/` — agents are
  available in every project on your machine, but configuration is
  still per-project via `iconix.config.yaml`.

When both scopes define the same agent, project scope wins (Claude Code behavior).

At project scope the installer also adds the kit's recommended permissions to `.claude/settings.json` (`settings_merge.py`, additive: your own rules are kept, a re-run adds only what is missing). Allow rules cover the kit's safe inner loop: the `.claude/scripts/` helpers, the traceability validator, read-only git, the PlantUML check and the build and test commands of `stack.language`. Deny rules keep `.env`, `.env.*`, `*.pem`, `*.key` and `*.pfx` out of reach; the `.env.*` rule also hides `.env.example`, so agents never write one (the compose file names the variables as `${VAR:-<test value>}`); a team that wants the file creates it by hand. Claude Code applies the allow rules only after each teammate trusts the folder; deny rules apply at once. Sub-agents inherit these rules. Without Python the installer prints the command to run later.

## Required tooling

- [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) installed and authenticated
- `bash`, `git`, `sed` (standard on macOS/Linux; use WSL on Windows)
- **Python 3.10+** on PATH (invoked as `python3`) — recommended. Powers the
  deterministic `.claude/scripts/` helpers (migration routing, checkpoint I/O, ID
  allocation, DRAFT promotion, traceability refresh, the wizard file). They are **stdlib-only** (no `pip install`). If Python
  is absent the agents fall back to their in-prompt logic, so the kit still works — it
  just does the mechanical steps by reasoning instead of by script.
- Optional: a PlantUML renderer for diagrams
- Optional: Claude Code **Code Mode** (experimental). Every agent lists `REPL` in its
  `tools:` frontmatter, so sub-agents use Code Mode whenever the session has it on.
  Enable it for your user with `"env": { "CLAUDE_CODE_EXPERIMENTAL_CODE_MODE": "1" }` in
  `~/.claude/settings.json` (project settings cannot enable it). For `claude -p` and
  Agent SDK runs the environment variable alone is not enough: pass it in the `env`
  block of `--settings`, e.g. `--settings '{"env":{"CLAUDE_CODE_EXPERIMENTAL_CODE_MODE":"1"}}'`.
  Without it the agents use ordinary tool calls. In Code Mode, agents tend to write compound
  shell commands (`cd <dir> && grep …`), which match fewer `Bash(...)` allow rules, so a session
  that asks for permission may prompt more often.

## Per-project configuration

Edit `iconix.config.yaml` at your project root:

- `project.prefix` — ID prefix (e.g., `RGS` → `RGS-UC-017`)
- `project.current_release` — the release being built (e.g., `R1`). The Product Owner writes full use cases only for UCs you put in it; the rest stay `backlog` stubs on the package diagrams. Optional: without it, every UC counts as in the current release (`/iconix-upgrade` does not add keys to an existing section, so add it by hand)
- `stack.language` + `stack.test_framework` — drives Developer & Tester output
- `architecture.containers` — list of containers the Architect maps UCs to
- `milestones.max_revisions_per_artifact` — anti-analysis-paralysis guardrail: gate runs per UC and gate (each report shows `Run: N of <max>`); at the cap with NOT READY the Orchestrator asks to split, approve with conditions, defer, or run once more
- `use_cases.max_course_words` / `split_signal_steps` / `split_signal_alternates` — measured split signals (`trace_refresh.py`): each needs a split or a reason in the M1 report, never blocks M1 on its own
- `wizard.auto_confirm` — `none` (default) or `low`: low-risk Confirmations are applied at once; Decisions always wait
- `requirements.rule_examples` — `required` (default): every business rule has ≥ 2 confirmed examples (one edge case) before M1, each with an acceptance TC before M3
- `testing.e2e` — on by default (v1.0.196+): a UC is done only when its system and acceptance TCs pass against the release build in containers (podman, else docker), before the 9.2 review and on the merged commit (`e2e_evidence_missing`); the release smoke re-checks the deployment; off only for a project with no deployable build. `testing.performance` — off by default; load tests in containers. See `docs/iconix/templates/e2e-performance-reference.md`
- `policies.sources` — organization policies (file, URL or an MCP connector) the agents consult, read-only and never copied into the repo: the Product Owner for REQs (`use_for: requirements`), the Architect for ADRs (`design`), the packs for their steps; each artifact cites what it used on a `Policies:` line, a contradiction becomes a `Policy conflict:` line that blocks M2 until its owner answers; see `docs/iconix/templates/policy-reference.md`
- `hooks` — on by default: the `gate_guard` PreToolUse hook blocks edits to approved artifacts (UC and RB after M2, a REQ that a UC approved at M2 cites and a business rule or NFR entry such a UC applies, SD after M3, Accepted ADRs) outside a change flow (`/iconix-impact`, report `**Status:** open`), a Developer sub-agent editing a Tester-owned test, and `git commit` while `validate-traceability.sh` fails; it asks before a merge into `git.default_branch` and before each `deploy_commands` entry. Every block names its reason and the route to approval; `hooks.enabled: false` turns it off. It runs with Python (python3, python or py) through Git Bash on Windows
- `data_migrations` — off by default; database schema and data changes (not the `iconix-migration*` agents): Architect ADR `## Data evolution` with a Volume block for large tables and `data-evolution/<release>.md`, Developer migrations named with the UC ID and separate backfill jobs, Tester `migration` and `rehearsal` TCs in a container DB; see `docs/iconix/templates/data-migration-reference.md`
- `operations` — off by default; OpenTelemetry baseline (golden signals, a span per controller, W3C trace context across containers, `trace_id` in logs, no personal data in telemetry): Architect adds `## Operational signals` per NFR (`nfr_without_signal` blocks M2), Developer instruments, Tester writes `observability` TCs against an OTel Collector in containers, Docs writes a runbook per container and a deploy checklist per release (`container_without_runbook` blocks the release merge), `maintain_detect.py` turns signal samples into `signal` intakes for the PO; see `docs/iconix/templates/operations-reference.md`
- `ux` — off by default; low-fidelity UI sketches (PlantUML Salt) per screen in `ui-sketches/`, drawn by the PO at M1 and checked against RB boundaries at M2 (`boundary_without_sketch`); `accessibility: wcag-2.2-aa` adds automated scans to the e2e run; see `docs/iconix/templates/ux-reference.md`
- `risk` — off by default; `**Risk:** routine | standard | critical` per UC, set by the PO at M1: routine UCs answer confirmations with one reply, critical UCs need the `critical_approver` role on every gate; see `docs/iconix/templates/governance-reference.md` §1
- `tracker` — `kind: none` by default; with `azure-devops`, `github` or `jira`, every REQ carries its work-item ID (`req_without_tracker` blocks M1), `source_of_truth.requirements: tracker` makes the work item the record, `write_back: true` lets the Git agent offer to post commit SHAs (never without your yes); see governance-reference.md §2
- `review` — optional `REVIEW.md` (template `review-policy-template.md`) for the Reviewer: passes, Important vs Nit, nit cap, skipped paths; recurring findings propose a CLAUDE.md line; see governance-reference.md §3
- `security` — off by default; kit baseline from public standards (STRIDE, OWASP ASVS level 1, OWASP Top 10, CWE Top 25); organization policy is consulted from `policies.sources` (`use_for: security`), never built into the kit; threat models at M2, security TCs at M3, scans at merge and release; see `docs/iconix/templates/security-reference.md`

### Multi-repo / microservices (v1.0.0+)

When each container lives in its own git repository (cloned locally), add `path:` per container:

```yaml
architecture:
  containers:
    - name: "OrderService"
      path: "../order-service"          # local clone path
      git_url: "https://github.com/org/order-service"  # for /iconix-pr
      src_dir: "src"                    # default; omit if your layout matches
      test_dir: "tests"                 # default; omit if your layout matches
      reviewers: ["@team-a"]            # optional PR reviewers
```

- Agents resolve source at `<path>/<src_dir>/` and tests at `<path>/<test_dir>/`
- Containers without `path:` fall back to `./src/<ContainerName>/` (single-repo behaviour unchanged)
- Cross-container system tests and BDD step definitions live in the meta-project under `meta.system_tests_dir` / `meta.acceptance_tests_dir`
- The migration agent in multi-repo mode walks each container's source root independently and produces a unified survey
- UC selection: `/iconix-next` continues a UC with an open gate first, then an open change flow (`change-impact/CI-*.md` with `**Status:** open`) at its first step not done, then moves invoked UCs ahead of the UCs that invoke them, and only reports (never starts) Phase 9 for a UC past M3 — see `# UC selection order` in `agents/iconix-orchestrator.md`.
- The git agent syncs all repos at Phase entry: shows a per-repo plan, waits for confirmation, then creates the same feature branch in every repo simultaneously. Set `base_branch:` on a container to override `git.default_branch` for that repo (e.g., `develop` in gitflow services).
- `/iconix-pr` opens one PR per unique `path:` at Implementation phase (plus one meta-project PR for traceability artifacts); M1/M2/M3 always use a single meta-project PR
- Mixed topology (multiple containers in one repo): use the same `path:` and different `src_dir:` subdirectories — the git agent treats them as one repo and creates one branch + one PR
- Developer and Tester agents resolve the correct source/test root per container (`<path>/<src_dir>/` and `<path>/<test_dir>/`); unit and integration tests go to the container repo, system and acceptance tests go to the meta-project
- The traceability CI script supports `ICONIX_CONFIG_PATH` for service repo pipelines — set it to the meta-project checkout so the script resolves artifact folders (use-cases/, robustness/, etc.) from the right location

## Project layout

After `iconix-init` the project gains two layers: **kit machinery** (agents, commands, templates installed once) and **artifact scaffolding** (empty directories the pipeline fills over time).

### Kit machinery — installed by `iconix-init`

```
.claude/
├── settings.json                    ← recommended permissions (v1.0.153+) and the gate_guard hook (v1.0.154+), merged additively
├── agents/                          ← 16 agent definitions
│   ├── iconix-orchestrator.md
│   ├── iconix-product-owner.md
│   ├── iconix-analyst.md
│   ├── iconix-architect.md
│   ├── iconix-developer.md
│   ├── iconix-tester.md
│   ├── iconix-traceability.md
│   ├── iconix-reviewer.md
│   ├── iconix-git.md
│   ├── iconix-metrics.md
│   ├── iconix-upgrade.md
│   ├── iconix-docs.md
│   ├── iconix-migration.md          ← thin router
│   ├── iconix-migration-infra.md    ← pre-flight + dep recon (v1.0.47+)
│   ├── iconix-migration-structural.md ← survey + class model + SDs + RBs (v1.0.47+)
│   └── iconix-migration-semantic.md   ← UCs + BDD + rules + handoff (v1.0.47+)
├── commands/                        ← 14 slash commands
│   ├── iconix-next.md               /iconix-next
│   ├── iconix-status.md             /iconix-status
│   ├── iconix-impact.md             /iconix-impact
│   ├── iconix-review.md             /iconix-review
│   ├── iconix-bug.md                /iconix-bug
│   ├── iconix-pr.md                 /iconix-pr
│   ├── iconix-trace-check.md        /iconix-trace-check
│   ├── iconix-concurrent.md         /iconix-concurrent
│   ├── iconix-metrics.md            /iconix-metrics
│   ├── iconix-upgrade.md            /iconix-upgrade
│   ├── iconix-docs.md               /iconix-docs
│   ├── iconix-migrate.md            /iconix-migrate
│   ├── iconix-promote.md            /iconix-promote
│   ├── iconix-report.md             /iconix-report
└── scripts/                         ← deterministic Python helpers, invoked via Bash (v1.0.82+)
    ├── _common.py                   shared: config/prefix resolve, ID regex, checkpoint selector
    ├── checkpoint.py                migration checkpoint read/write/update/validate
    ├── check_puml.py                PlantUML syntax + content check (Traceability check #19; a plantuml.jar with Java — config diagrams.plantuml_jar, PLANTUML_JAR, tools/, ~/.claude/tools/ or the VS Code extension — or plantuml on PATH)
    ├── ids.py                       ID allocation (highest+1 per type, never reuse)
    ├── trace_refresh.py             mechanical UC chain + orphan/registry/TC-status checks, gate-report provenance and policy citations; rewrites the generated block of traceability-matrix.md and orphan-report.md
    ├── settings_merge.py            adds the kit's recommended permissions and the gate_guard hook to .claude/settings.json (additive; run by iconix-init)
    ├── maintain_detect.py           Maintain loop: signal samples + bands (Western Electric rules) → findings, optional signal intakes
    ├── gate_guard.py                PreToolUse hook: guardrails behind the gates (approved artifacts, Tester-owned tests, commit validation, merge/deploy ask)
    ├── wizard.py                    keeps .claude/iconix-wizard.md in step (open, settle, amend, submit, done, discard; show re-checks lock claims)
    ├── progress_report.py           /iconix-report: one HTML page (EN/VI) of each UC's steps, approvals and artifacts, with changes since the latest approval; writes iconix-progress.html
    ├── migration_params.py          normalize --scope / --max-uc / --entry-point
    ├── router.py                    migration routing (checkpoint Cases A–E)
    ├── migration_preflight.py       pre-flight idempotency detection (Steps 0–4)
    ├── migration_promoted.py        already-promoted entry-point scan
    └── promote.py                   DRAFT promotion (IDs, rename, [VERIFY] gate, xrefs)

docs/iconix/
├── metrics-glossary.md
└── templates/                       ← all kit templates (reference copies for agents)
    ├── req-template.md
    ├── use-case-template.md
    ├── use-case-diagram-template.puml
    ├── domain-model-initial-template.puml
    ├── robustness-template.puml
    ├── sequence-template.puml
    ├── class-model-template.puml
    ├── container-mapping-template.md
    ├── nfr-annotations-template.md
    ├── nfr-catalog-template.md
    ├── architecture-package-map-template.md
    ├── integration-surface-template.md
    ├── adr-template.md
    ├── milestone-report-template.md
    ├── traceability-matrix-template.md
    ├── cdr-report-template.md
    ├── test-case-template.md
    ├── test-matrix-template.md
    ├── test-plan-template.md
    ├── edge-case-report-template.md
    ├── feature-template.feature
    ├── change-impact-template.md
    ├── concurrent-touch-template.md
    ├── bug-report-template.md
    ├── phase9-cycle-template.md
    ├── metrics-snapshot-template.md
    ├── metrics-schema.json
    ├── system-architecture-template.md
    ├── upgrade-report-template.md
    ├── handoff-report-template.md
    ├── business-rules-template.md
    ├── business-review-template.md
    ├── threat-model-template.md
    ├── migration-schema-detection-reference.md
    ├── migration-stack-patterns-reference.md
    ├── migration-preflight-fallback-reference.md
    ├── promote-fallback-reference.md
    ├── migration-verify-tiers-reference.md
    ├── migration-phase5d-reference.md
    ├── architecture-style-reference.md
    ├── nfr-characteristics-reference.md
    ├── e2e-performance-reference.md
    ├── security-reference.md
    ├── policy-reference.md
    ├── data-migration-reference.md
    ├── data-evolution-template.md
    ├── operations-reference.md
    ├── runbook-template.md
    ├── deploy-checklist-template.md
    ├── ux-reference.md
    ├── governance-reference.md
    ├── ui-sketch-template.puml
    ├── review-policy-template.md
    ├── ids-registry-template.md
    ├── intake-transcript-template.md
    ├── intake-brd-template.md
    ├── intake-email-template.md
    ├── intake-feature-request-template.md
    ├── intake-log-template.md
    └── git-integration/
        ├── README.md
        ├── branch-conventions.md
        └── commit-conventions.md

.ci/
├── validate-traceability.sh         ← CI merge-gate validator (always installed)
├── hooks/pre-commit                 ← blocks a commit of an approved artifact changed outside a change flow; enable with git config core.hooksPath .ci/hooks
└── scripts/                         ← only if git.provider = github | azure-devops
    ├── setup-branch-protection.sh   ← github only: enforce CI gates as required checks
    └── setup-branch-policies.sh     ← azure-devops only: enforce CI gates as branch policies

.github/                             ← only if git.provider = github
├── pull_request_template.md         ← default PR template
├── workflows/
│   └── iconix-validate.yml
└── PULL_REQUEST_TEMPLATE/
    ├── m1.md
    ├── m2.md
    ├── m3.md
    └── implementation.md

.azuredevops/                        ← only if git.provider = azure-devops
└── pull_request_templates/
    ├── default.md
    ├── m1.md / m2.md / m3.md / implementation.md

docs/architecture/
└── system-architecture.md           ← seeded from template; fill in before running Architect

iconix.config.yaml                   ← project config (root)
```

### Artifact directories

Directories marked **[install]** are created empty by `iconix-init`. Directories marked **[agent]** are created on demand the first time the relevant agent runs — they will not exist until that phase is reached.

```
Phase 1 — Requirements (M1)
  intake/          [install]  <YYYY-MM-DD>-<type>-<slug>.md (raw intakes you add)
                              <date>-signal-<signal>.md written by maintain_detect.py (operations pack)
                              intake-log.md ← one row per triaged intake (Product Owner)
  requirements/    [install]  <PREFIX>-REQ-XXX-<slug>.md
  use-cases/       [install]  <PREFIX>-UC-XXX-<slug>.md
  use-case-packages/ [install] <package-slug>.puml

Phase 2 — Analysis / Preliminary Design (M2)
  domain-model/    [install]  domain-model.puml
  robustness/      [install]  <PREFIX>-RB-XXX-<slug>.puml
  container-mapping/ [install] <PREFIX>-UC-XXX-containers.md
  nfr-annotations/ [install]  <PREFIX>-UC-XXX-nfr.md
  adrs/            [install]  <PREFIX>-ADR-XXX-<slug>.md
  docs/architecture/ [install] package-map.md, integration-surface.md

Phase 3 — Detailed Design (M3)
  sequence/        [install]  <PREFIX>-SD-XXX-<slug>.puml
  class-model/     [install]  class-model.puml
  test-cases/      [install]  <PREFIX>-TC-XXX-<slug>.md
  features/        [install]  UC-XXX.feature      ← BDD projects or acceptance-bdd TCs
                              BDD-DRAFT-*.feature ← also written by Migration Phase 5c
                                                    (when stack.bdd: true); promoted to
                                                    TC-XXX by Tester at M3
  test-plan/       [agent]    test-plan-<date>.md
  edge-case-reports/ [agent]  <PREFIX>-UC-XXX-edge-cases.md
  test-matrix.md   [agent]    root level; single living document

Phase 9 — Implementation
  src/<container-name>/  [agent]  source files; one folder per container; language per Effective stack
                                  ‣ multi-repo: code goes to <path>/<src_dir>/ in each container's
                                    external repo; meta-project src/ is empty (no source in meta)
  tests/<container-name>.Tests/ [agent]  unit/integration tests; mirrors src/
                                  ‣ multi-repo: tests go to <path>/<test_dir>/ in each container's
                                    external repo
  tests/SystemTests/    [agent]  cross-container system tests (multi-repo; meta.system_tests_dir)
  tests/AcceptanceTests/ [agent] BDD acceptance step definitions (multi-repo; meta.acceptance_tests_dir)

Audit trail and tracking
  reviews/         [install]  REVIEW-<date>-<scope>.md, review-checklist.md
  change-impact/   [agent]    CI-<date>.md (REQ change), CT-<date>.md (concurrent-touch)
  bug-reports/     [agent]    BUG-<date>-<slug>.md
  translations/    [session]  <lang>/<artifact path>: translations shown by /iconix-report (--translate); first line holds the original's sha256
  milestone-reports/ [install] M1-<date>.md, M2-<date>.md, M3-<date>.md
  phase9-cycles/   [install]  UC-XXX-cycle.md     ← optional Phase 9 audit log per UC
  metrics/         [install]  snapshot-<date>.md, snapshot-<date>.json, trend-<date>.md
  upgrades/        [install]  upgrade-<from>-to-<to>-<date>.md
  business-reviews/ [agent]   <PREFIX>-UC-XXX-review.md (PO, one page per UC at M1)
  perf/            [agent]    <TC-ID>.js|.py|.jmx load scripts (testing.performance)
  threat-models/   [agent]    <PREFIX>-UC-XXX-threats.md (security.enabled)
  spikes/          [agent]    <ADR-ID>-<slug>/RESULTS.md + throwaway code (Developer spike mode, M2 conditions)
  perf-reports/    [agent]    <TC-ID>-<date>.md performance results
  release-reports/ [agent]    <release>-smoke-<date>.md (release smoke, testing.e2e)
                              <release>-deploy-checklist.md (operations pack)
  operations/      [user]     bands.json — Maintain-loop detection bands (operations pack)
  docs/ops/        [agent]    runbook-<container>.md (operations pack; operations.runbook_dir)
  ui-sketches/     [agent]    <PREFIX>-UC-XXX-<screen>.puml (UX pack; PO at M1, Analyst at M2)
  REVIEW.md        [user]     optional review policy for the Reviewer (from review-policy-template.md)

Traceability (root level — accessible by all agents without path resolution)
  ids.registry.md  [agent]
  traceability-matrix.md [agent]
  orphan-report.md [agent]

Migration (legacy codebases only — produced by /iconix-migrate)
  migration/       [agent]    survey-<date>.md, coverage-gaps.md, handoff-<date>.md,
                              domain-glossary.md (Phase 5c Steps 1–3 — domain vocabulary from
                              schema analysis; always generated when any schema source detected,
                              regardless of stack.bdd)
                              (business-rules.md moves to docs/ — see below)
  features/                   BDD-DRAFT-*.feature (Phase 5c Steps 4–6 — written when
                              stack.bdd: true and UC-DRAFTs exist; shares directory with Tester)
```

## Usage

In Claude Code:

```text
/agents                 # confirm agents loaded
/iconix-next            # next pipeline step
/iconix-status          # current-release UCs + milestone readiness
/iconix-impact REQ-042  # downstream impact of a change
```

Or invoke agents explicitly:

> "Use the iconix-product-owner agent to process this stakeholder transcript: [paste text]"
> "Use the iconix-product-owner agent to process this feature request: [paste ticket]"
> "Use the iconix-product-owner agent to triage the new intakes in intake/ and draft use cases from them"
> "Use the iconix-analyst agent to produce robustness diagrams for UC-017 and UC-018"

## How agents hand off

Every artifact ends with a `## Traceability` block citing upstream IDs. The
`iconix-traceability` agent validates these links at every milestone gate.
If a link is missing or an ID is reused, downstream work is frozen until the
issue is resolved.

## Command → Agent communication flow

### Command routing

| Command | Dispatches to | Purpose |
|---|---|---|
| `/iconix-next` | Main session acting as Orchestrator → current phase agent | Advance the pipeline one step |
| `/iconix-status` | Traceability (read-only) | Current-release UC table (release, RB/SD/TC, latest gate, next step), artifact inventory, NFR coverage, test matrix, open CI reports, milestone readiness, next action |
| `/iconix-impact <ID>` | Traceability | Downstream blast-radius of a change |
| `/iconix-review` | Reviewer | Code ↔ design drift on current git diff |
| `/iconix-bug <ref>` | Reviewer (bug-triage mode) | Classify a bug as Type 1 (code defect) or Type 2 (design defect); recommend next step |
| `/iconix-pr [draft\|ready] [--reviewers ...]` | Git | Open a phase-appropriate PR (M1/M2/M3/Impl) on the configured provider |
| `/iconix-trace-check [<base>]` | Git | Run the traceability validator locally (same checks as the CI merge-gate) |
| `/iconix-concurrent [<UC-ID>]` | Traceability (concurrent-touch mode) | Detect class- and container-level conflicts between in-flight UCs at M2 (or any time) |

To work on two UCs at once, open one Claude Code session per git worktree (the Git agent creates it: `git worktree add ../<repo>-<UC-ID> -b feature/<UC-ID>-<slug>`); `ids.py` reads the ID registry on every branch and worktree, so parallel sessions never issue the same ID.
| `/iconix-metrics [trend]` | Metrics | Produce snapshot (markdown + JSON) of throughput, cycle time, quality, process compliance; `trend` arg for delta vs. prior snapshot |
| `/iconix-upgrade [--dry-run]` | Upgrade | Migrate the project's installed kit version to current; auto-applies safe additive changes; checks the installed agents, commands and scripts against the kit and offers the `iconix-init --force` re-run; produces detect-and-report for project artifacts |
| `/iconix-docs <type> [scope]` | Docs | Generate user / dev / API / release / ops docs |
| `/iconix-migrate [path]` | Migration | Reverse-engineer ICONIX artifacts from legacy code |
| `/iconix-promote [slug\|all]` | Migration | Promote reviewed DRAFTs to permanent IDs; runs after human review of migration output |
| `/iconix-report [UC-ID ...] [--lang vi] [--translate <lang>]` | Script (no agent) | HTML progress report: UCs × steps (M1, M2, M3, 9.1–9.4) plus the REQ change, bug triage, concurrent touch (`CT-*.md`, `CT-ACCEPT`) and escalate-to-Architect side flows (the Orchestrator also builds the page before each gate approval and before the 9.4 merge confirmation), and a second table with each change flow and bug as its own row (re-run gates, closure, Type 1 fix or Type 2 change flow, artifacts it changed); each done step opens its artifacts with their content and the changes since the latest approval; English and Vietnamese, with artifact translations from `translations/<lang>/` (`--translate` has the session write the missing or outdated ones after asking, the only step that uses the model); also runs from the kit folder on projects made with older kit versions |

### `/iconix-next` pipeline

The Orchestrator inspects the current artifact state and dispatches to whichever phase is
incomplete. It never produces artifacts itself. `/iconix-next` runs the Orchestrator's
instructions in the main session rather than as a sub-agent, because only the main session
can start other agents in Claude Code.

```
/iconix-next
  └─► Orchestrator
          │
          ▼
   [phase detection]
          │
          ├─► Git Agent        — suggest feature/UC-XXX-<slug> (one UC) or requirements/<release>-<slug>
          │                      (a batch: triage → M1; then one feature/UC-XXX-<slug> per UC at
          │                      Analyst entry); STOP for user confirmation; git checkout -b
          │
          ├─► Product Owner    — intake triage (NEW / CHANGE / …, user confirms) → intake checklist
          │                      → draft REQs, initial domain model, candidate UCs
          │                      → release scoping (user picks current release; rest = backlog stubs)
          │                      → full UCs for the current release, glossary
          │        │
          │    [M1 gate] ── Traceability ── validates REQ→UC links; freezes on failure
          │
          ├─► Analyst          — robustness diagrams, domain model
          │
          ├─► Architect        — container mapping, NFRs, ADRs, testability seams
          │        │
          │    [M2 gate] ── Traceability ── validates UC→RB→container links;
          │                                 checks every NFR cited by ≥1 ADR
          │
          ├─► Developer        — sequence diagrams, class model, code skeletons
          │
          ├─► Tester           — test cases, Gherkin, coverage matrix, test plan
          │        │
          │    [M3 gate] ── Traceability ── validates SD→CLS→TC links;
          │                                 checks test-plan exists and is complete
          │
          ├─► Implementation loop  — Phase 9: 9.1 kickoff → 9.2 pre-merge drift → 9.3 fix → 9.4 merge
          │       (capped at phase9.max_iterations_per_uc; escalates to Architect / PO if hit)
          │
          └─► (done — release)
```

Traceability runs **at every gate**, not just at the end. If a link is missing or an ID is
reused, it freezes downstream work until resolved.

**Architecture decisions (v1.0.136+):** the Architect's first ADR records the architecture style. It names at most three NFRs as decision drivers and counts the architecture quanta: one quantum defaults to a modular monolith, more than one needs at least two styles compared (method in `docs/iconix/templates/architecture-style-reference.md`). The result goes into section `0. Architecture style` of the system architecture doc. Every ADR compares at least two options, the status quo among them, in a trade-off table, records evidence and cost, and names a **Compliance** check (a fitness function) that the Developer, Tester or Reviewer applies in Phase 9. An ADR that adds cost, touches security or affects another team stays `Proposed` until the person named in `Approval needed:` accepts it.

**NFRs as architecture characteristics (v1.0.137+):** at M2 the Architect reviews the NFR catalog with `docs/iconix/templates/nfr-characteristics-reference.md`. It proposes characteristics the requirements leave unstated (`Origin: implicit`, confirmed by the user at the M2 gate), splits composite goals such as "maintainable" into measurable NFRs that name their statistic and load, marks which NFRs shape the structure (`Structural impact`), fills the catalog's `Decision drivers (top 3)`, and gives every structural NFR a **fitness function** with an owner. Developer and Tester implement the fitness functions in Phase 9; the Reviewer checks them (check #5). The package map gets a default "no dependency cycles" rule.

### Handling a new REQ that affects existing use cases (Change mode)

When a `new` or `changed` requirement touches use cases that already have downstream artifacts
(robustness diagrams, sequence diagrams, test cases), the pipeline does **not** restart
from scratch — only the affected slice is updated.

**Step 1 — Run impact check before touching anything**

```text
/iconix-impact REQ-XXX
```

Traceability maps the full blast radius and produces `change-impact/CI-<date>.md`:

```
New/changed REQ-XXX
  └─► UC-005, UC-012, UC-019        (UCs that cite this REQ)
        ├─► RB-005, RB-012, RB-019  (robustness diagrams for those UCs)
        │     └─► SD-008, SD-014    (sequence diagrams citing those RBs)
        │           └─► CLS-PaymentService, CLS-OrderCart
        │                 └─► TC-022, TC-031, TC-047
        └─► any other UC sharing the affected classes → also flagged
```

**Step 2 — Product Owner updates requirements and affected UCs**

- Creates `REQ-XXX-<slug>.md` for the new requirement
- Revises each affected UC's two-column flow
- Updates `## Traceability` block in each UC to cite the new REQ

**Step 3 — M1 gate re-runs (scoped to changed UCs)**

Traceability re-validates only the touched UCs. Freezes downstream if any check fails.

**Step 4 — Analyst updates only the affected robustness diagrams**

Only `RB-005`, `RB-012`, `RB-019` — unaffected RBs are untouched.

**Step 5 — M2 gate re-runs (scoped)**

**Step 6 — Developer and Tester update in parallel (scoped)**

- Developer revises only the SDs and class model entries in the blast radius
- Tester revises only the TCs linked to the affected UCs

**Step 7 — M3 gate re-runs**

Full chain validated for the changed slice. Artifacts outside the blast radius are not
re-validated and do not block the gate.

> **Change mode:** The Orchestrator has a `# REQ change flow` that drives this entire
> sequence automatically via `/iconix-next`. Product Owner, Analyst, and Tester each have
> a `# Change mode` section — the Orchestrator passes the CI report path in its dispatch
> plan so each agent self-scopes to the blast radius only.
>
> **Brand new REQ (empty CI report):** If no UC currently cites the new REQ, Traceability
> produces an empty CI report. The Product Owner's change mode detects this, reads all
> existing UCs to identify candidates with semantic overlap, and presents a confirmed list
> to the user before editing anything. Uncertain candidates are flagged `[VERIFY]`.

### Handling a bug that affects existing use cases

Bugs must be triaged before routing — the defect may be in the code or in the design.
Never go straight to Developer without a triage step.

**Step 1 — Always triage first**

Invoke the Reviewer against the affected UC or source file — either via the dedicated
`/iconix-bug <ref>` command (direct entry point) or via `/iconix-next` (Orchestrator
detects the bug input and dispatches the Reviewer in triage mode automatically).

`/iconix-bug` accepts three argument forms, in increasing order of how much work the
Reviewer has to do up front to find the affected artifacts:

| Input form | Example | What the Reviewer does first |
|---|---|---|
| **UC-ID** | `/iconix-bug UC-017 customer says PlaceBet allows negative balance` | Reads the UC, then greps for source files with `Traceability: ... UC-017 ...` |
| **Source path** | `/iconix-bug src/Bet/BetController.cs returns 200 on insufficient funds` | Reads the file's `Traceability:` comment to find UC-XXX and SD-XXX |
| **Free-text only** | `/iconix-bug PlaceBet allows negative balance` | Asks the user for a file path or UC-ID — does not guess |

For larger bugs (extended repro, stack traces, multiple affected files), fill in
`docs/iconix/templates/bug-report-template.md`, save it as
`bug-reports/BUG-<date>-<slug>.md`, and pass the saved path to `/iconix-bug`. The
template has a dedicated section for exception / stack-trace input — the Reviewer
uses the top application frame in the trace as a direct anchor against SD methods.

It classifies the bug in a `## Bug triage` section of its report:

| Type | Meaning | Indicator |
|---|---|---|
| **Type 1 — Implementation bug** | Code diverges from a correct design | Code does not match the SD |
| **Type 2 — Design bug** | Design is wrong; code faithfully implements the wrong thing | Code matches the SD but behaviour is still wrong |

**Type 1 flow — implementation bug**

```
Reviewer (triage → Type 1)
  └─► Developer — bug fix mode
        │  fix code to match existing SD only; no artifacts change
        └─► Tester — bug verification mode
              re-run failing TCs; check for regressions in UCs sharing touched classes
```

No ICONIX artifacts change. Traceability chain stays intact.

**Type 2 flow — design bug**

```
Reviewer (triage → Type 2)
  └─► /iconix-impact UC-XXX (Traceability) → produces CI report
        └─► follow the REQ change flow from this point
              (Product Owner → M1 → Analyst → M2 → Developer + Tester → M3)
```

When only the design is wrong (the UC text and REQs stay right, or a Phase 9 loop hit its cap on an architectural problem), the flow starts at the design: `/iconix-impact SD-XXX` (or `RB-XXX`, `ADR-XXX`) skips the Product Owner and M1 and runs Architect / Analyst → M2 → Developer + Tester → M3; when only SDs change (no RB, ADR or container), M2 is skipped too. A business rule or an NFR that an approved UC applies changes through `/iconix-impact BR-NNN` (or `NFR-NNN`), starting from the UCs that apply it.

> **Bug modes:** Reviewer has a `# Bug triage` section; Developer has `# Bug fix mode`;
> Tester has `# Bug verification mode`. The Orchestrator's `# Bug flow` drives the full
> sequence automatically via `/iconix-next` when a bug is reported.
>
> **Review checklist:** After each review the Reviewer appends recurring defect patterns
> to `reviews/review-checklist.md`. Over time this becomes a project-specific checklist
> of the most common drift types, used to front-load future reviews.

### Upgrading an existing installation (v0.9.9+) — `iconix-upgrade` agent

When the kit evolves (new templates, new agents, new config sections), existing projects can pick up the new features without losing their state. `/iconix-upgrade` does the migration safely.

**What it auto-applies** (additive, can't break existing behaviour):

- **Folders** — `mkdir -p` for any missing structural folder (e.g., `metrics/`, `phase9-cycles/`, `upgrades/`)
- **Config sections** — adds missing sections to `iconix.config.yaml` with **conservative defaults** (every new boolean toggle defaults to `false`, even if the kit's seeded template has `true`). The principle: the upgrade itself must not change runtime behaviour. You opt in by editing the config after reading the report.
- **Reference templates** in `docs/iconix/templates/` — refreshes the team-reference docs (warns before overwriting any user-edited copy)
- **CI / git integration files** — copied from kit source based on `git.provider` (skip if not set)

**What it never touches** (your authored content):

- `requirements/`, `use-cases/`, `robustness/`, `sequence/`, `class-model/`, `test-cases/`, `bug-reports/` — your artifacts
- `src/`, `tests/` — your code
- Existing values in `iconix.config.yaml` — only ADDS missing sections

**What it detects-and-reports** (Layer D — for human review):

- UCs missing newer `## Traceability` blocks or M1 checklist references
- Source files missing or using older `Traceability:` comment format
- Type 2 bug reports missing the `## Closure` section (introduced v0.9.8)
- Bug-fix branches not following the v0.9.5 naming convention
- Milestone reports in older formats

**Version detection:**

- Reads `iconix.config.yaml` `kit_version: "X.Y.Z"` field if present
- Otherwise, heuristic detection by feature presence (e.g., `phase9-cycles/` → v0.9.8+; `metrics/` → v0.9.7+; `concurrent-touch-template.md` → v0.9.6+)
- Override with `/iconix-upgrade --from 0.9.5` if heuristics are ambiguous

**Usage:**

```bash
# Preview the upgrade — produces report, applies nothing
/iconix-upgrade --dry-run

# Apply (writes to upgrades/upgrade-<from>-to-<to>-<date>.md)
/iconix-upgrade

# Override version detection
/iconix-upgrade --from 0.9.5
```

**Supported range:** v0.9.0 → current. Pre-v0.9.0 installations should do a fresh `iconix-init` instead.

**Distinct from `iconix-migration`:** the migration agent retrofits ICONIX *onto legacy code* (reverse-engineers source). Upgrade migrates the *kit version itself*. Different problems, different agents.

### Phase 9 — the implementation loop (v0.9.8+)

After M3 / CDR passes, the implementation phase isn't a black box ("Developer + Tester iterate") — it's a 4-sub-state loop owned by the Orchestrator, with explicit handoffs and an iteration cap.

```
9.1 Kickoff    │  Developer codes from SD + implements unit test bodies (from
               │  unit TCs); Tester implements integration/system/acceptance
               │  TCs + verifies unit coverage. Both on feature/UC-XXX-<slug>.
               │  Commits: [UC-XXX] Impl: <summary>.
   ▼
9.2 Pre-merge  │  Reviewer drift check. Verdict: APPROVE | APPROVE WITH NOTES |
   drift       │  REQUEST CHANGES | BLOCK MERGE.
   ▼
[if APPROVE / WITH NOTES]            [if REQUEST CHANGES / BLOCK MERGE]
   │                                              ▼
   │                                  9.3 Drift fix loop
   │                                  Developer fixes the specific findings;
   │                                  Tester re-runs affected TCs + regression.
   │                                  Back to 9.2.
   │                                  Capped at phase9.max_iterations_per_uc
   │                                  (default 5); escalate to Architect (if
   │                                  architectural) or PO (if scope-shaped).
   ▼
9.4 Merge      │  STOP: Git agent prints PR details — user confirms before PR opens.
               │  Draft PR opened via /iconix-pr.
               │  STOP: user confirms CI is green + PR approved.
               │  Orchestrator prints merge command — user runs it manually.
               │  UC moves to "Done" in /iconix-metrics.
```

**Configuration** (`iconix.config.yaml`):

```yaml
phase9:
  enabled: true
  max_iterations_per_uc: 5         # cap on the 9.2↔9.3 loop per UC
  reviewer_required_for_merge: true   # pre-merge drift check is mandatory

testing:
  code_coverage:
    enabled: false        # opt in: Tester checks code coverage at 9.1
    on_fail: block        # block | warn
    min_line: null        # e.g. 80
    min_branch: null      # e.g. 70
    no_drop_vs_base: true # changed files must not lose coverage vs the base branch
  contract:
    enabled: false        # opt in: contract tests across process boundaries
    framework: ""         # e.g. Pact, Spring Cloud Contract, schema validation
    external_providers: consumer_only
```

**Code coverage gate (v1.0.133+, off by default):** when enabled, the Tester runs the project's coverage command at 9.1 and checks the floors and the no-drop rule. Each gap is classified (missing unit test → Developer, missing TC → Tester, code outside the design → Reviewer, not worth testing → user) and `/iconix-next` puts the list to the user before anyone is dispatched. Only the user waives a gap. It is a kit extension: the ICONIX gate (every course and RB controller has a TC) stays the M3 gate.

**Contract tests (v1.0.134+, off by default):** when enabled, the Architect lists every interaction that crosses a process boundary (HTTP / gRPC between containers, queues and events, third-party APIs, runtime plugins) in the container mapping's `## Contract seams` table. The Tester derives a `contract` TC from each SD message that crosses a seam marked yes (consumer side, error responses from alternate courses, and the provider side when the team owns it; third-party APIs are checked consumer-side against their published spec). A seam marked yes without its contract TCs blocks M3. Calls inside one process are never contract seams.

**Three new Reviewer modes:**

- **Pre-merge drift mode** (9.2) — full code↔SD↔class-model drift check on the PR diff
- **Bug-fix verification mode** (post-Type 1) — verify the *specific* drift the original triage flagged is actually closed
- **Type 2 closure mode** (post-REQ-change-flow) — re-confirm the original bug report against the new SD; appends a `## Closure` section to the bug report. **This closes the loop that opens when a Type 2 bug is filed** — without it, a fix could merge without anyone re-checking that it actually addressed the reported problem.

**Optional cycle log:** teams that want audit-grade evidence of the loop history can maintain `phase9-cycles/UC-XXX-cycle.md` per UC (template at `templates/phase9-cycle-template.md`).

**Methodology:** operationalizes book Ch10 #10 (drive code from design), #9 (if coding reveals design wrong, change it AND review the process), #8 (regular code inspections), #5 (if code gets out of control, revisit the design), #4 (keep design and code in sync), #3 (focus on unit testing while implementing), #1 (implement alternate courses too) — all already ✅ in the matrix; v0.9.8 just makes the loop routing explicit.

### Metrics & audit evidence (v0.9.7+) — `iconix-metrics` agent

The kit's artifact discipline produces signals teams can measure: throughput, cycle time, gate-failure rates, drift findings, process compliance. v0.9.7 ships an agent that scans the project's current state + git history and produces audit-friendly snapshots — markdown for humans, JSON for dashboards.

**What gets measured** (full glossary at `docs/iconix/metrics-glossary.md`):

| Category | Examples |
|---|---|
| **Throughput** | UCs by phase; REQs added; bug volume; Type 2 / total ratio |
| **Cycle time** | Days from M1 entry to M1 pass; M2→M3; branch-to-merge — derived from `[<UC>] <phase>: ...` commits |
| **Quality** | M1/M2/M3 gate-failure rates; drift findings per Implementation PR; concurrent-touch outcomes (HIGH resolved/accepted/unresolved) |
| **Process compliance** | % of UCs through all 3 gates; trace-comment coverage; REQ/UC linkage; NFR/ADR linkage. **Target ≥95%** for ISO audits. |
| **Trends** | Deltas vs. the previous snapshot, with directional indicators |

**Output:**

```
metrics/
├── snapshot-2026-05-09.md     # human-readable, audit-friendly
├── snapshot-2026-05-09.json   # validates against metrics-schema.json (v1.0)
└── trend-2026-05-09.md         # only on /iconix-metrics trend
```

The JSON conforms to a versioned schema (`templates/metrics-schema.json`), so dashboards built against v1.0 stay stable. Provider-neutral: hook your own viz onto the JSON — Power BI, Grafana, Azure Workbooks, GitHub Insights, anything that can read JSON.

**Configuration** (`iconix.config.yaml`):

```yaml
metrics:
  enabled: true
  output_dir: "metrics"
  ci_snapshot: false             # generate on push to main (CI integration)
  retention: 12                  # keep N most recent snapshot pairs
  git_history_window: "12 months"
```

**For ISO 27001 / 9001 audits:** the markdown snapshots are themselves audit artifacts. Preserve them under your retention policy. The four process-compliance metrics (UCs through all gates, trace-comment coverage, REQ/UC linkage, NFR/ADR linkage) are the bridge between *"we follow ICONIX"* and *"here's the evidence."*

**Why this is a kit extension over the canonical text:** Rosenberg's process doesn't prescribe project-wide metrics. Closest book references: Ch11 #6 ("Use data gathered during the review to accumulate boilerplate checklists for future reviews") — per-review, not project-wide; and the Code-Inspection-vs-Code-Review sidebar in Ch11 acknowledging that formal code inspections gather metrics. v0.9.7 honestly extends these to project-wide aggregation.

### Multi-developer concurrency (v0.9.6+) — concurrent-touch detection at M2

Multiple developers running parallel UCs can quietly converge on the same domain class, controller, or database table — and the conflict only surfaces when their PRs collide at Implementation. The kit shifts that detection left to **M2 / PDR**, when the robustness diagrams already make class references explicit.

**What's checked**, for every pair of in-flight UCs:

| Touch type | Severity | Example |
|---|---|---|
| Both write the same domain entity (add operations or attributes) | **HIGH** | UC-017 adds `Bet.place()`; UC-019 adds `Bet.cancel()` |
| Same-named boundary controller across UCs | **HIGH** | both UCs reference a class named `BetController` |
| Both write the same DB container | **HIGH** | both UCs add columns to the same database container |
| One writes, one reads the same entity | **MEDIUM** | UC-019 reads `BetLedger.balance` while UC-017 changes its semantics |
| Both reference but neither modifies | **LOW** | informational only |

**How "in-flight" is detected** (in priority order):

1. Open `feature/UC-XXX-*` branches (requires v0.9.5 git integration)
2. Unpromoted DRAFT artifacts in `use-cases/`, `robustness/`, `sequence/`
3. UCs past M2 with no Implementation PR merged

**The flow:**

```
M2 entry
  └─► Traceability — concurrent-touch detection
        │  produces change-impact/CT-<date>.md
        │  classifies HIGH / MEDIUM / LOW
        ▼
   [HIGH conflicts present?]
        │ YES                                   │ NO
        ▼                                       ▼
   Architect — propose resolutions          M2 promotion proceeds
   (extract shared service, rename
    controllers, share migration, etc.)
        │
        ▼
   Resolved or accepted in M2 PR description
   (mark accepted ones as [CT-ACCEPT-XXX])
        │
        ▼
   Re-run M2 gate
```

**Configuration** (in `iconix.config.yaml`):

```yaml
concurrent_check:
  enabled: true
  block_on_high_conflict: false   # advisory by default; set true to fail M2 PR builds
  detect_boundaries: true
  detect_db_containers: true
```

**Default is advisory.** The check produces the report and surfaces it in the M2 PR; teams enable blocking after they trust the detector. Run it on demand with `/iconix-concurrent` mid-phase.

**Why this is a kit extension over the canonical text:** Rosenberg's process assumes a small co-located team sharing one whiteboard model. For multi-developer / multi-branch environments, the canonical text doesn't address cross-UC conflict detection. v0.9.6 fills that gap, justified by Ch11 #1 (Model Update at every gate) extended to the multi-dev reality.

### Git integration (v0.9.5+) — `iconix-git` agent

The kit ships provider-agnostic branch + commit conventions plus first-class adapters for **GitHub** and **Azure DevOps**. Other providers (GitLab, Bitbucket, plain Jenkins, etc.) are supported via a generic shell-script merge-gate; see `templates/git-integration/generic/README.md`.

**Configuration** — set in `iconix.config.yaml`:

```yaml
git:
  provider: "github"           # github | azure-devops | generic
  default_branch: "main"       # production branch; iconix-init writes the repo's current branch
  integration_branch: ""       # e.g. "RC/{release}" — UC branches start from and merge to it
  branch_strategy: "trunk"     # trunk | gitflow
  work_item_prefix: "AB#"      # "AB#" for Azure Boards, "#" for GitHub Issues, "" to disable
  pr_cli: "gh"                 # gh | az | none
```

**Integration branch and local mode (v1.0.138+).** With `integration_branch` set (e.g. `RC/{release}` → `RC/R1`), every UC, batch, `arch/` and `bugfix/` branch starts from it and merges back to it; the release merges into `default_branch` when you close it. A repo with no `origin` remote runs in local mode: no PRs and no pushes, each merge is a local `git merge --no-ff` you confirm first. Only the Git agent stages or commits, and only when you ask.

**Branch & commit convention** (provider-neutral):

```
feature/UC-017-place-bet
arch/payment-provider-abstraction
bugfix/T1-bet-controller-status-code         # Type 1 — code only
bugfix/T2-UC-017-balance-validation          # Type 2 — rejoins REQ change flow

[UC-017] M2: robustness diagram + container mapping
[BUG-T1] Fix: BetController returns 400 on negative balance
```

Full reference at `templates/git-integration/branch-conventions.md` and `commit-conventions.md`.

**What the installer drops in:**

| Provider | Files | Where |
|---|---|---|
| Always | `validate-traceability.sh` | `.ci/` |
| Always | `pre-commit` (not enabled until `git config core.hooksPath .ci/hooks`) | `.ci/hooks/` |
| Always | `branch-conventions.md`, `commit-conventions.md`, `README.md` | `docs/iconix/templates/git-integration/` |
| `github` | `iconix-validate.yml`, PR templates (default + M1/M2/M3/Impl), `setup-branch-protection.sh` | `.github/workflows/`, `.github/`, `.github/PULL_REQUEST_TEMPLATE/`, `.ci/scripts/` |
| `azure-devops` | `azure-pipelines-iconix-validate.yml`, PR templates, `setup-branch-policies.sh` | repo root, `.azuredevops/pull_request_templates/`, `.ci/scripts/` |
| `generic` | (script only — user wires the script into their CI manually) | `.ci/` |

**The merge-gate** — `.ci/validate-traceability.sh` runs in CI on every PR. It fails if any changed file under `src/` or `tests/` lacks a `Traceability:` comment, or if cited UC/RB/SD/REQ/TC/ADR IDs don't match an existing artifact, or if an approved artifact (UC, RB, a cited REQ, or a rule or NFR entry a UC applies, after M2; SD after M3; Accepted ADR) changed after its approval with no change flow (check 6, through `.claude/scripts/gate_guard.py --check`). Run locally before pushing with `/iconix-trace-check`.

**Edits outside Claude Code** — the `gate_guard` PreToolUse hook only sees Claude's edits. An approved artifact changed in an editor is caught by `.ci/hooks/pre-commit` at commit time (enable once per clone: `git config core.hooksPath .ci/hooks`; `git commit --no-verify` skips it), by check 6 in CI, and by `trace_refresh.py` check `approved_changed_without_impact` at the next gate.

**Enforcing the gate (branch protection)** — The CI workflow alone is advisory; it runs but cannot block merges. To make the gate enforced, run the one-time setup script installed to `.ci/scripts/`:

```bash
# GitHub (requires gh CLI, run after first CI workflow run):
bash .ci/scripts/setup-branch-protection.sh

# Azure DevOps (requires az CLI + azure-devops extension):
bash .ci/scripts/setup-branch-policies.sh \
  --org https://dev.azure.com/myorg --project MyProject --repo MyRepo
```

After running, PRs that fail the ICONIX traceability check will be blocked from merging. See `agents/iconix-git.md` `## 7. Branch protection setup` for full options.

**Opening PRs** — `/iconix-pr` detects the current phase from the diff, opens a draft PR using the matching template (M1/M2/M3/Impl), and (with `pr_cli` set) calls the right CLI (`gh` for GitHub, `az` for Azure DevOps). With `pr_cli: none` it prints the suggested URL and lets you create the PR manually.

**Reviewer-as-PR-bot** — when `/iconix-review` runs against a branch with an open PR, the Git agent posts the review report as a structured PR comment. If the recommendation is `BLOCK MERGE` or `REQUEST CHANGES`, the PR is set to draft (when supported) so it can't be merged accidentally.

### `/iconix-migrate` — how the code is read

```
/iconix-migrate [path]
  └─► Migration router → infra → structural → semantic
          └─► walks the source code (Glob / Grep / Read) → DRAFT artifacts
              with confidence labels EXTRACTED / INFERRED / AMBIGUOUS
```

EXTRACTED is read directly from code, schema, config or an API spec; INFERRED is
derived from naming, comments or conventions; AMBIGUOUS always becomes a `[VERIFY]`
item. (A Graphify knowledge-graph mode existed until v1.0.130 and was removed.)

### Migration → pipeline handoff

Migration is a **one-time bootstrap** for legacy codebases. It produces only DRAFTs;
the normal pipeline resumes once Traceability promotes them to permanent IDs.

```
[Legacy codebase]
  └─► Migration agent
          │
          ├─► migration/survey-<date>.md       }
          ├─► class-model/class-model.puml      }  all stamped DRAFT
          ├─► sequence/SD-DRAFT-*.puml          }  until human review
          ├─► robustness/RB-DRAFT-*.puml        }
          ├─► use-cases/UC-DRAFT-*.md           }
          ├─► migration/domain-glossary.md      }  Phase 5c Steps 1–3 (always when schema found)
          ├─► features/BDD-DRAFT-*.feature      }  Phase 5c Steps 4–6 (when stack.bdd: true)
          ├─► docs/business-rules.md            }  Phase 5d (when business_rules.enabled: true)
          └─► migration/coverage-gaps.md
                  │
                  ▼
          Traceability agent
          (human review → promotes UC/RB/SD DRAFT IDs to permanent IDs)
                  │
                  ▼
          Normal pipeline resumes
          Analyst → Architect → [M2 gate] → Developer → Tester → [M3 gate]
```

| Downstream agent | Consumes from Migration |
|---|---|
| **Traceability** | All DRAFT artifacts — re-allocates permanent IDs after review |
| **Analyst** | `UC-DRAFT-*.md`, `RB-DRAFT-*.puml` — validates and promotes through M1/M2 |
| **Architect** | `class-model.puml` — maps to containers, produces ADRs |
| **Developer** | `SD-DRAFT-*.puml`, `class-model.puml` — starting point for detailed design |
| **Tester** | `coverage-gaps.md` — identifies which use cases lack test coverage; `BDD-DRAFT-*.feature` — starting scenarios for acceptance test step definitions |

DRAFT IDs are **unstable** — downstream agents must not treat them as permanent until
Traceability has assigned real IDs.

## Plan mode

Claude Code's `/plan` toggle puts the session into read-only mode — `Write` and `Bash`
are blocked. ICONIX agents behave differently depending on whether they need to write
artifacts.

### Which agents work in plan mode

| Agent | Plan mode behaviour |
|---|---|
| **Orchestrator** | Full — reads artifact state and outputs a dispatch plan without writing |
| **Traceability** | Full — `/iconix-status` and `/iconix-impact` are read-only by nature |
| **Analyst, Architect, Developer, Tester, Reviewer, Docs, Product Owner** | Partial — can describe what they would produce but cannot write `.puml` / `.md` files to disk |
| **Migration** | Most restricted — loses both `Write` and `Bash`; can survey the codebase but cannot output any DRAFT artifacts |

### Recommended plan mode workflows

Use plan mode **before** committing to a pipeline step:

```text
/plan
/iconix-next          # Orchestrator shows what it would dispatch — review before approving
/iconix-status        # Traceability reads artifact state — works fully
/iconix-impact UC-017 # Blast-radius check — works fully
/plan                 # exit plan mode, then run the actual step
```

Avoid plan mode when you need artifacts written (robustness diagrams, sequence diagrams,
use cases, test cases). Exit plan mode first, then invoke the agent.

### Plan-mode aware agents (v1.0.50+)

The following agents emit artifact content inline as fenced code blocks when `Write` is blocked, then continue producing all remaining artifacts in the same response:

| Agent | Plan mode behaviour |
|---|---|
| **Product Owner, Analyst, Architect, Developer, Tester** | Full — emits `.md` / `.puml` artifacts inline; completes all steps without stopping |
| **Migration-structural, Migration-semantic** | Full — emits DRAFT artifacts inline |

**Remaining limitation:** `iconix-reviewer`, `iconix-docs`, and `iconix-migration-infra` are not yet plan-mode aware. Infra also loses `Bash` (cannot write the checkpoint file). Exit plan mode before invoking these agents.

## Model assignments (v1.0.53+)

Each agent is pinned to the optimal Claude model via the `model:` field in its frontmatter. The kit produces correct-quality output regardless of which model is selected in the user's session. CI (`README Model assignments sync`) fails if this table drifts from the frontmatter.

| Model | Agents | Rationale |
|---|---|---|
| **Opus** (`claude-opus-5-5`) | `iconix-migration-structural`, `iconix-migration-semantic` | Heavy reasoning: call-chain analysis, class/sequence recovery, UC and BDD drafting from code |
| **Sonnet** (`claude-sonnet-5-5`) | `iconix-orchestrator`, `iconix-product-owner`, `iconix-analyst`, `iconix-architect`, `iconix-developer`, `iconix-tester`, `iconix-reviewer`, `iconix-docs`, `iconix-upgrade`, `iconix-migration`, `iconix-migration-infra`, `iconix-git` | Structured rules + judgment (incl. domain model, robustness, ADRs); Sonnet is sufficient and substantially cheaper than Opus |
| **Haiku** (`claude-haiku-5-5`) | `iconix-traceability`, `iconix-metrics` | Pattern matching, ID validation, counting — no open-ended reasoning required |

The two Opus agents are the kit's most expensive invocations. They cover reverse-engineering work on legacy code, where model capability has a direct impact on the correctness of the recovered artifacts.

`/iconix-next` runs the Orchestrator's instructions in the main session, so they use the session's model; the `model:` in `iconix-orchestrator.md` applies only when it is started as a sub-agent.

## Updating the kit

Re-run the installer with `--force` to overwrite agent definitions. Your
`iconix.config.yaml` and generated artifacts are never touched. Then run
`/iconix-upgrade` to add any new config sections and update `kit_version`. If you skip the installer, `/iconix-upgrade` lists the agents, commands and scripts that differ from the kit and offers to run it for you; `kit_version` only moves to the new version once they match.
A fresh install stamps `kit_version` with the kit's current version, and the
installer adds `.claude/scripts/__pycache__/`, `.claude/iconix-wizard.md` (the Orchestrator's pending wizard) and `iconix-progress.html` (the `/iconix-report` page) to `.gitignore`.

## Portable across projects — what does and doesn't change

| Layer | Reusable across projects | Per-project |
|---|---|---|
| Agent system prompts | ✅ | |
| Sub-agent validators | ✅ | |
| Slash commands | ✅ | |
| ID schema | ✅ | ✅ prefix only |
| `iconix.config.yaml` | | ✅ |
| Architecture document | | ✅ |
| Glossary / domain model | | ✅ |
| Generated artifacts | | ✅ |

## Versioning

Treat this kit like any other dependency:

- Check agent files into the project repo (via `--source` at install time)
- Pin to a commit/tag when cloning from git
- When refining an agent, bump a version note in its frontmatter and
  document the change in a commit message

## Notation & abbreviations

### Traceability ID types

| Abbreviation | Full name | Description |
|---|---|---|
| `REQ` | Requirement | Functional or business requirement captured by the Product Owner |
| `UC` | Use Case | Actor–system interaction in two-column format |
| `RB` | Robustness Diagram | Boundary / Controller / Entity analysis linking UC to design |
| `SD` | Sequence Diagram | Detailed interaction diagram showing message flow between objects |
| `CLS` | Class | Class model element (used in traceability chain SD → CLS). Named after the class, `<PREFIX>-CLS-<ClassName>`; not numbered or allocated |
| `TC` | Test Case | Verifiable test derived from a UC or SD |
| `CI` | Change Impact report | Blast-radius report produced by Traceability via `/iconix-impact`; filed as `change-impact/CI-<date>.md` |

### Process & methodology terms

| Abbreviation | Full name | Description |
|---|---|---|
| ICONIX | ICONIX Process | Lightweight OO software development methodology by Rosenberg & Stephens |
| NFR | Non-Functional Requirement | Quality attribute or constraint: **performance** (i.e. API response time < 200ms at p99), **availability** (i.e. 99.9% uptime SLA), **security** (i.e. All PII encrypted at rest (AES-256)], **scalability** (i.e.  Handle 10,000 concurrent sessions), **compliance** (i.e. GDPR data retention ≤ 90 days), **observability** (i.e. All errors logged with correlation IDs) |
| ADR | Architecture Decision Record | Documented architectural decision with context and consequences |
| M1 | Milestone 1 — Requirements Review | Gate: Traceability validates all REQ → UC links before analysis begins |
| M2 | Milestone 2 — Preliminary Design Review (PDR) | Gate: Traceability validates UC → RB → container links before detailed design |
| M3 | Milestone 3 — Critical Design Review (CDR) | Gate: Traceability validates SD → CLS → TC links before implementation |

### Technical abbreviations

| Abbreviation | Full name |
|---|---|
| CLI | Command-Line Interface |
| API | Application Programming Interface |
| WSL | Windows Subsystem for Linux |
| BRD | Business Requirements Document |

## What the kit intentionally does not cover

These gaps are by design — they require human judgment, physical meetings, or tooling outside Claude Code's scope. Knowing they exist prevents teams from assuming the kit handles everything.

| Gap | Why it's out of scope | Recommended practice |
|---|---|---|
| **UI storyboards / screen mock-ups** | Full visual design needs a design tool; Claude Code cannot render or validate high-fidelity prototypes | Since v1.0.157 the opt-in UX pack (`ux.enabled`) covers low-fidelity sketches: PlantUML Salt wireframes per screen in `ui-sketches/`, checked against the RB boundaries; link the designer's Figma or Balsamiq work in `ux.design_link` |
| **Stakeholder review meetings** | Requirements Review (M1) and PDR (M2) should include customers, end users, and marketing — the kit only produces the artifacts for those meetings | Run the meeting with human participants; use the kit's milestone report as the agenda |
| **Persona analysis** | Persona creation requires primary user research; no agent currently models this | Define personas externally and reference them in `iconix.config.yaml` or a `personas/` folder |
| **Effort estimation** | ICONIX recommends estimating from UC scenarios, not functional requirements — this requires team velocity data the kit cannot access | Count controllers per RB as a proxy for complexity; map to story points manually |
| **Code header / stub generation** | Generating compilable code skeletons from class diagrams is language- and framework-specific | Use IDE code-generation features seeded from `class-model.puml` |
| **TDD red-green-refactor cycle** | The kit derives TCs from RBs before coding, which sets up test-first thinking, but it does not drive the red-green loop | Write the generated TC stubs as failing tests before implementing the corresponding SD operations |

## AI agent patterns

The kit applies four patterns from Anthropic's agent design taxonomy:

### Orchestrator → subagents

`iconix-orchestrator` inspects current artifact state and dispatches to whichever
specialist is needed. It never produces artifacts itself — it only routes and enforces
phase gates. The main session follows its instructions (via `/iconix-next`) and starts
each specialist sub-agent; run as a sub-agent itself, it can only return a dispatch plan.

```
/iconix-next → Orchestrator → [detect phase] → Product Owner | Analyst | Architect | …
```

### Prompt chaining

Each agent's output is the next agent's input. The `## Traceability` block at the end
of every artifact is the explicit handoff contract — it carries upstream IDs forward
through the full chain:

```
REQ → UC → RB → SD → CLS → TC
```

### Parallelization

Two parallel lanes are built into the pipeline. Each lane starts only once the input it reads exists, so no agent cites an artifact that is not there yet (Orchestrator gate `parallel-inputs`):

- **M1 → M2**: Analyst (robustness diagrams) → Architect (containers, ADRs, package map, integration surface). The Architect starts on a UC once the Analyst returns its RB; with several UCs, the Architect works on one UC while the Analyst draws the next.
- **M2 → M3**: Developer registers the sequence diagram first, then Developer (class model, code skeletons) ∥ Tester (test cases, coverage matrix).

### Evaluator / gate

Traceability acts as an evaluator at every milestone gate — it validates the traceability
chain before downstream work is allowed to proceed. If validation fails it freezes the
pipeline. The Reviewer plays a secondary evaluator role (code ↔ design drift detection).

**What the kit does not use:** tool-use loops, self-reflection cycles, or
retrieval-augmented generation.

## Philosophy

Faithful to ICONIX's minimalism: one agent per role, one command per action, one pipeline.
No ceremony beyond what drives the work from use case to code.
