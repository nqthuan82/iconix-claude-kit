# NFR characteristics reference

> Read by the Architect (`# Architecture characteristics`) when building or
> reviewing the NFR catalog at M2. Not loaded otherwise.
>
> Written for this kit, after Richards & Ford, *Fundamentals of Software
> Architecture* (O'Reilly, 2020), chapters 4–6. Wording and tables are the
> kit's own.

## 1. What counts as an architecture characteristic

An NFR shapes the architecture (`Structural impact: yes`) when all three hold:
1. It is not a business function (it says *how well*, not *what*).
2. Meeting it needs a structural choice: a container split, a style, a
   cache, a queue, a replica, an ADR.
3. The system fails its purpose if it is missed.

Everything else is design hygiene (`Structural impact: no`): good coding
practice the Reviewer checks, with no ADR. Keep the list short; every
structural characteristic makes the design more complex.

## 2. From business goals to characteristics

Stakeholders state goals in business words. Translate them before writing
NFRs, and ask which part they mean.

| Business goal | Characteristics to discuss |
|---|---|
| Faster time to market, frequent releases | deployability, testability, modularity (often called "agility") |
| Happy users | performance, availability, fault tolerance, usability |
| Growth, campaigns, seasonal peaks | scalability, elasticity, performance under load |
| Acquisitions, partners, new markets | interoperability, extensibility, configurability, localisation |
| Regulation, licences, audits | auditability, security, data retention and residency, legal traceability |
| Tight budget or deadline | simplicity, feasibility, cost of operation |
| Long product life | maintainability, evolvability, observability |

## 3. Split composite goals

A composite goal cannot be measured as such. Replace it with its parts, each
with its own NFR and target.

| Composite goal | Measurable parts (examples) |
|---|---|
| Agility | deployment frequency, lead time for a change, automated test coverage of changed code |
| Maintainability | cyclomatic complexity ceiling, module dependency rules, time to fix a defect |
| Scalability | throughput at N concurrent users with stable p95 latency |
| Elasticity | time to absorb a burst of X× normal load without errors |
| Reliability | error rate, mean time between failures, mean time to recovery |
| Security | authentication on every entry point, no known high CVEs in dependencies, secrets never in the repo |

## 4. Look for implicit characteristics

Requirements rarely state characteristics everyone takes for granted. Before
annotating NFRs, check these cues and propose an NFR with `Origin: implicit`
and `[VERIFY]` when a cue applies:

| Cue in the use cases or domain | Characteristic to propose |
|---|---|
| Money, bets, wallets, payments, prizes | auditability, data integrity, availability of the payment path |
| Personal data | security, data protection, retention and deletion |
| Regulated market or certified product | auditability, configurability per jurisdiction, change traceability |
| Peaks: launches, tournaments, mealtimes, campaigns | elasticity, scalability |
| Actors in many countries | localisation, latency by region, data residency |
| Integrations with partners or operators | interoperability, contract stability, fault tolerance |
| Long-lived product, many teams | modularity, testability, deployability |
| 24/7 operation | availability, observability, recoverability |

The Architect proposes; the user confirms the target at the M2 gate. An
implicit NFR is never treated as confirmed until then.

## 5. Measure the right statistic

- Name the statistic and the load: p95 or p99 at a stated number of users or
  requests, not an average. Averages hide the slow tail.
- State scalability and performance together: a latency target without a load
  is not a scalability target.
- For availability, state the window (monthly), what counts as down, and the
  recovery time objective.

## 6. Fitness functions by category

A fitness function is an objective, preferably automated check that an NFR
still holds. Examples per category:

| Category | Fitness function examples | Usually runs |
|---|---|---|
| Performance | load test asserting p95 under target at stated load | nightly or before release |
| Scalability, elasticity | load ramp test; autoscaling test | before release |
| Availability | synthetic monitor; failover drill | production |
| Security | dependency CVE scan; secret scan; authorization test per endpoint | every PR |
| Compliance | audit-log assertion test; retention job test | every PR / nightly |
| Maintainability | architecture test of package rules; no dependency cycles; complexity ceiling | every PR |
| Usability | accessibility checker on key pages | every PR |

Give each fitness function an owner: Developer for architecture tests that run
with the unit tests, Tester for load, contract, monitoring and other
system-level checks, Reviewer when only a manual check is practical.
