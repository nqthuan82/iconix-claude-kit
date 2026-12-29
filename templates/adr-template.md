# ADR-XXX: <Decision Title>

## Status
Proposed | Accepted | Deprecated | Superseded by ADR-YYY

> The Architect never sets `Accepted` on an ADR that adds cost (licence, paid
> service, hardware), touches security, or changes what another team or system
> must do. It stays `Proposed` with `Approval needed:` filled in below until a
> person accepts it.

- **Approval needed:** <none | role or person who must accept — e.g., Security Officer, owning team of <system>>
- **Decided by / date:** <name or role, YYYY-MM-DD — filled when Accepted>
- **Policies:** <`<code> <title> v<version> §<section>` for each organization policy consulted (`policies.sources`, `use_for: design`), or "none"; a contradiction goes on its own `- **Policy conflict:**` line (`policy-reference.md` §3)>

## Context
<What problem or constraint forces this decision? Reference upstream IDs.
Include relevant NFRs, regulatory constraints, or architectural boundaries.>

- Driven by: REQ-XXX, NFR-XXX
- Affected use cases: UC-XXX, UC-YYY
- Affected containers: <container names from architecture doc>
- Significant because: <one or more of: structure | NFR | dependencies | interfaces | construction techniques>

## Decision drivers
> The characteristics this decision must protect: the project's top NFRs that
> apply here (at most three), plus any constraint such as budget or deadline.

1. NFR-XXX — <name, e.g., p95 checkout latency < 300 ms>
2. NFR-YYY — <name>
3. <constraint, e.g., team of 4, no Kubernetes experience>

## Options considered
> At least two options. One of them is always the status quo (keep what exists
> or the team's usual approach), so a new technology or style has to beat it.
> Every option lists at least one con.

### Option A: <name> (status quo)
<Description>
- **Pros:** ...
- **Cons:** ...

### Option B: <name>
<Description>
- **Pros:** ...
- **Cons:** ...

### Option C: <name> (if applicable)
<Description>
- **Pros:** ...
- **Cons:** ...

**Trade-off table** — one row per decision driver, one column per option:
`+` helps, `0` neutral, `−` hurts.

| Driver | Option A | Option B | Option C |
|---|---|---|---|
| NFR-XXX | 0 | + | + |
| NFR-YYY | + | − | 0 |
| <constraint> | + | − | − |

## Evidence and cost
| | Option A | Option B | Option C |
|---|---|---|---|
| **Evidence** (team experience, POC/spike, benchmark, reference system) | <...> | <...> | <...> |
| **Cost** (licences, paid services, hardware/hosting, effort) | <...> | <...> | <...> |

> An option the team has no experience with and no POC/spike for cannot be
> chosen in an `Accepted` ADR: keep the ADR `Proposed` and add the spike as a
> follow-up.

### Spike (only while a spike is planned or running)
- **Question:** <the one question the spike answers, with the measure that settles it>
- **Pass criteria:** <one line per criterion, each with its number>
- **Folder:** `spikes/<ADR-ID>-<slug>/`
- **Time box:** <in agent terms, e.g. 45 minutes of run time and 150 tool calls>
- **Cost cap:** <e.g. USD 5 of model usage; stop and report at the cap>
- **Result:** <answer, numbers, date; or "stopped at the cap: <what is known>">

## Decision
We will <chosen option, affirmative voice>.

Chose **Option X** because <rationale — name the drivers it favours and what
it gives up, e.g., "latency (NFR-004) over simplicity (NFR-009) because …">.

## Consequences

| | Detail |
|---|---|
| **Positive** | <what improves> |
| **Negative** | <what gets harder or costs more> |
| **Risks** | <what could go wrong and mitigation> |
| **Follow-ups** | <ADRs, tasks, or spikes this decision creates> |
| **Revisit when** | <the context assumption that, if it changes, reopens this decision> |

## Compliance
> How the code is kept faithful to this decision (a fitness function).
> Prefer an automated check; use manual review only when no check is practical.

| Check | Mechanism | Owner | Runs |
|---|---|---|---|
| <e.g., Domain never references Infrastructure> | <architecture test (ArchUnit / NetArchTest / dependency-cruiser) \| performance test \| contract test \| monitor \| manual — Reviewer> | <Developer \| Tester \| Reviewer> | <CI on every PR \| nightly \| production \| at review> |

## Data evolution
> Only when the decision changes database schema or data
> (`data_migrations.enabled: true`; `data-migration-reference.md`). Delete otherwise.
- **Change:** <tables and columns added, changed, removed>
- **Compatibility:** <how the previous and the new code version both work on the schema>
- **Steps:** expand → backfill → switch reads → contract (<which release each>)
- **Backfill:** <none (constant default or computed column) | separate resumable job, batch size, checkpoint>
- **Rollback:** <forward-fix | down script>; restore point before the run
- **Downtime:** <none | expected>
- **Volume** (above `large_table_rows`): <estimated rows, locks, online DDL, rehearsal plan and measured time, verification>

## Traceability
- **Drives:** UC-XXX, UC-YYY
- **Related ADRs:** ADR-ZZZ
- **Supersedes:** ADR-NNN (if applicable)
