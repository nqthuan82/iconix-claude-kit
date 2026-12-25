# NFR Catalog — `<Project name>`

> Project-wide non-functional-requirements catalog. Single source of truth.
>
> Each NFR has a stable ID (`<PREFIX>-NFR-NNN`), a category, an observable
> measurable target, and a list of UCs it applies to. New NFRs are added
> here first; UCs reference them by ID via
> `nfr-annotations/<PREFIX>-UC-XXX-nfr.md`.
>
> Save at the path configured in `iconix.config.yaml` `nfr_catalog`
> (default: `docs/nfr-catalog.md`).

## Categories used in this project

> Categorise each NFR using one of the labels below. Add a new category
> only if a stakeholder, a regulation, or an implicit characteristic the
> Architect proposes (`Origin: implicit`, confirmed at M2) needs it.

- **Performance** — latency, throughput, response time
- **Scalability** — concurrent users, transaction rate, growth ceilings
- **Availability** — uptime, recovery time, SLO targets
- **Security** — authentication, authorization, encryption, secrets
- **Compliance** — regulatory, data-residency, retention, audit-trail
- **Maintainability** — testability, observability, code-quality targets
- **Usability** — accessibility, localisation, response-feedback (UI-side)

## Decision drivers (top 3)

> The at most three NFRs that matter most for this system. The Architect
> proposes them at M2; the user confirms them at the M2 gate. The
> architecture style ADR and every other ADR's `Decision drivers` start here.
> More than three and every option looks equally good or bad.

1. `<PREFIX>-NFR-XXX` — `<why it matters most, one line>`
2. `<PREFIX>-NFR-YYY` — `<...>`
3. `<PREFIX>-NFR-ZZZ` — `<...>`

## NFRs

> Each statement names the statistic and the load ("p95 at 500 concurrent
> users", "monthly uptime"), never an average alone. A composite goal
> ("maintainable", "agile", "scalable") is split into measurable parts
> first — see `docs/iconix/templates/nfr-characteristics-reference.md`.

### `<PREFIX>-NFR-001` — `<one-line title>`
- **Category:** `<one of the categories above>`
- **Statement:** `<observable, measurable target. NO implementation specifics. Example: "Customer Review submissions return a Confirmation page within 2 seconds at the 95th percentile">`
- **Source:** `<stakeholder name + date | regulation reference | business need>`
- **Defined by:** `<role that owns the target — typically Product Owner for compliance / business NFRs, Architect for technical NFRs>`
- **Enforced by:** `<role that owns the architectural enforcement — typically Architect; same as "Defined by" when there's no split>`
- **Applies to UCs:** `<comma-separated UC-IDs, or "all" for cross-cutting>`
- **Covering ADR:** `<ADR-XXX when an architectural decision exists for this NFR, or "(none)">`
- **Origin:** `<explicit (REQ-XXX / stakeholder) | implicit (proposed by the Architect) [VERIFY → user at M2]>`
- **Structural impact:** `<yes — shapes containers, style or an ADR | no — design hygiene, checked by the Reviewer only>`
- **Fitness function:** `<mechanism (architecture test, load test, monitor, scan, …) | where it runs (CI, nightly, production) | threshold | owner (Developer | Tester | Reviewer)>` — or `(none — manual: Reviewer check #5)` with a reason

### `<PREFIX>-NFR-002` — `<one-line title>`
- **Category:** `<...>`
- **Statement:** `<...>`
- **Source:** `<...>`
- **Defined by:** `<...>`
- **Enforced by:** `<...>`
- **Applies to UCs:** `<...>`
- **Covering ADR:** `<...>`
- **Origin:** `<...>`
- **Structural impact:** `<...>`
- **Fitness function:** `<...>`

<!-- Add as many NFR sections as needed, one per requirement. -->

## Quality checks (for the Architect at M2)

- [ ] Every NFR has a measurable target (no "fast", "secure", "always available" without numbers / assertions), naming its statistic and load
- [ ] Composite goals are split into measurable parts (see `nfr-characteristics-reference.md`)
- [ ] `## Decision drivers (top 3)` is filled, with at most three NFRs
- [ ] Every NFR with `Structural impact: yes` has a fitness function, or `(none — manual …)` with a reason
- [ ] Every `Origin: implicit` NFR is confirmed by the user at M2 or still marked `[VERIFY]` and listed in the M2 report
- [ ] Every NFR is cited by ≥1 ADR or container-mapping annotation, or marked `(none — out of scope at M2)`. Traceability check #9 enforces this at the M2 gate.
- [ ] Every UC's `nfr-annotations/<PREFIX>-UC-XXX-nfr.md` references only NFR IDs that exist here

## Traceability
- **Read by:** Architect agent (input), Traceability agent (M2 gate check #9), Reviewer (NFR compliance check #5)
- **Configured path:** `iconix.config.yaml` `nfr_catalog`
