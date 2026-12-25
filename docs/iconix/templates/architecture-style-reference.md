# Architecture style reference

> Read by the Architect (decision rule 9) before writing or changing the
> architecture style ADR. Not loaded otherwise.
>
> Written for this kit, after Richards & Ford, *Fundamentals of Software
> Architecture* (O'Reilly, 2020), chapters 7–18. The book rates each style
> against about twelve characteristics; consult it for the ratings. This file
> gives the method and a qualitative summary only.

## 1. Method

1. **Decision drivers.** Pick at most three NFRs from the catalog that matter
   most for this system (for example scalability, time to market, cost). More
   than three and every style looks equally good or bad.
2. **Count the architecture quanta.** A quantum is a part of the system that is
   deployed on its own and has its own operational characteristics
   (scalability, availability, elasticity, performance). Parts that share a
   database or call each other synchronously belong to the same quantum.
   - One set of characteristics for the whole system → one quantum → a
     monolithic style. The default is a **modular monolith**.
   - Use cases whose NFR annotations diverge (decision rule 4: real-time vs.
     batch, very different load or availability) → more than one quantum →
     consider a distributed style.
3. **Check the other factors** before choosing:
   - **Data:** where data lives today, and whether it can be split by domain.
   - **Team and operations maturity:** distributed styles need automated
     build, deploy, monitoring and testing. Without them, prefer a monolith.
   - **Budget and time:** distributed styles cost more to build and run.
   - **Organisation:** systems tend to mirror the team structure (Conway's
     law). Partitioning by domain suits teams organised by business area.
   - **Synchronous or asynchronous:** use synchronous calls by default and
     asynchronous ones where an NFR needs them (throughput, decoupling,
     different load profiles).
4. **Compare at least two styles** in the ADR's trade-off table: the status quo
   (or the modular monolith default) and the best candidate for the drivers.
5. **Name the fitness functions** that keep the style in place (Compliance
   section), e.g., an architecture test that layers or modules only depend on
   what the package map allows.

## 2. Partitioning

| Partitioning | Packages are | Suits | Watch for |
|---|---|---|---|
| **Technical** | layers: presentation, application, domain, infrastructure | small systems, teams organised by skill | one use case touches every layer; a domain change spreads across packages |
| **Domain** | business areas (often the use-case packages or bounded contexts) | teams organised by business area, later split into services | shared technical code must be kept in common libraries |

ICONIX fit: the use-case packages the Product Owner keeps are natural domain
partitions; Boundary, Controller and Entity objects map to layers inside each.

## 3. Styles

| Style | Deployment | Partitioning | Choose when | Watch for |
|---|---|---|---|---|
| **Layered** | monolith | technical | small, simple systems; tight budget; starting point | deploys and tests the whole system at once; poor elasticity; "sinkhole" layers that only pass calls through |
| **Modular monolith** | monolith | domain | one quantum, domain-shaped team, a possible later split | module boundaries need fitness functions to stay intact |
| **Pipeline** (pipes and filters) | monolith | technical | one-way processing: ETL, document or media workflows | poor fit for interactive use cases |
| **Microkernel** (core + plug-ins) | monolith (plug-ins may be remote) | domain or technical | products customised per customer or jurisdiction; rule engines | the plug-in contract and registry must be designed and versioned |
| **Service-based** | distributed, few coarse services, often one shared database | domain | a pragmatic first step to distribution; moderate scale | a shared database limits independent change |
| **Event-driven** (broker or mediator) | distributed | technical | high throughput, reactive or asynchronous workflows | hard to test, debug and keep consistent; error handling and data loss need explicit design |
| **Space-based** (in-memory data grid) | distributed | domain or technical | very high, spiky concurrent load (ticketing, auctions) | complex and costly; data in memory needs careful synchronisation |
| **Orchestration-driven SOA** (enterprise bus) | distributed | technical | integrating many legacy systems under one bus | high coupling through the bus; the book treats it as a legacy style |
| **Microservices** | distributed, one service per bounded context, each with its own data | domain | many quanta, independent teams, high scalability and deployability needs | high cost and operational complexity; network latency; distributed transactions (sagas) |

## 4. Costs of going distributed

Each item becomes a design concern, an NFR or an alternate course:
- The network fails and is slow: every remote call needs a timeout and a
  failure path, and the failure becomes an alternate course of the use case.
- Latency adds up: a use case that chains synchronous remote calls must stay
  inside its latency NFR.
- Bandwidth, security and transport cost are not free: payloads, encryption
  and network charges are designed, not assumed.
- Transactions across services lose ACID guarantees: a use case that writes to
  more than one quantum needs an ADR on consistency (merge, saga, or eventual).
- Contracts between services must be versioned (see `testing.contract`).
