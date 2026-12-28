# Runbook — <container>

> Written by the Docs agent at release (`operations.enabled: true`; `docs/iconix/templates/operations-reference.md` §5).
> Save as `<operations.runbook_dir>/runbook-<container>.md`. Handed over to Operations.

- **Container:** <name> | **Owner after handover:** <operations.handover_role>
- **Health endpoints:** liveness <path>, readiness <path>
- **Telemetry:** OTLP to <collector>; backend <backend>; dashboards <links>

## Signals and alerts

| Signal (OTel name) | Type | NFR | Threshold / SLO | Alert | First action |
|---|---|---|---|---|---|

## Trace queries

- <UC>: <query that finds one request end to end>

## Failure modes and recovery

| Failure (from UC alternate course or ADR risk) | How it shows | Recovery steps | Escalate to |
|---|---|---|---|

## Data jobs (data migrations pack)

- <backfill job, how to start, watch, pause, resume>

## Traceability
- UCs: <PREFIX>-UC-XXX | NFRs: <PREFIX>-NFR-XXX | ADRs: <PREFIX>-ADR-XXX
