# Operations reference (observability, runbooks, deploy, Maintain loop)

Loaded on demand when `operations.enabled: true` in `iconix.config.yaml`, by the Architect (M2), Developer and Tester (M3 and Phase 9), Reviewer (Phase 9), Docs and the Orchestrator (release), Traceability (gates) and the Product Owner (signal intakes). The kit writes the delivery-side records; after handover, running the service belongs to Operations (at SYNOT the COO line). Organization policy comes from `policies.sources` with `use_for: operations` (`policy-reference.md`).

## 1. Baseline: OpenTelemetry and golden signals

- **Standard:** OpenTelemetry (`operations.observability.standard`). Export over OTLP to a collector (`operations.observability.collector`); the backend (`operations.observability.backend`, e.g. Grafana Tempo/Loki/Prometheus, Elastic, Datadog) is the project's choice in an ADR. The kit never installs either.
- **Golden signals** per container: latency, traffic, errors, saturation. SLOs come from the NFRs.
- **Names:** OTel semantic conventions (`http.server.request.duration`, `db.client.operation.duration`, `messaging.*`); a business metric is `<service>.<noun>.<unit>`, e.g. `bookstore.orders.placed`.
- **Traces:** one span per controller of the UC's robustness diagram, named after the controller; W3C trace context (`traceparent`) propagated across every process boundary of the container mapping; sampling decided in the ADR.
- **Logs:** structured (JSON), carrying `trace_id` and `span_id`; levels per the ADR.
- **Never** put personal data, secrets or tokens in span, metric or log attributes.
- **Health:** each container exposes a health endpoint (liveness, readiness) named in its container mapping.

## 2. Signals per NFR (Architect, M2)

In `nfr-annotations/<PREFIX>-UC-XXX-nfr.md` `## Operational signals`: one row per applied NFR with the signal name, type (metric, trace, log), threshold or SLO, alert and dashboard. An NFR that cannot be observed in production says so with a reason. `trace_refresh.py` reports `nfr_without_signal`.

## 3. Instrumentation (Developer, M3 and Phase 9)

At M3 the SD names the spans: on each controller's first message `note right of <Ctrl> : span <ControllerName>`, and a message that crosses a container is labelled `[traceparent]`. In Phase 9 the code uses exactly those names.

OTel SDK or auto-instrumentation for the stack; the declared signal names exactly; span per controller; context propagated on every outgoing call; health endpoints. A declared signal not emitted is a Reviewer `[NFR]` finding.

## 4. Observability TCs (Tester)

`Type: observability`: run the system in containers (package C environment) with an OTel Collector that exports to a file, drive the UC's basic course, then check that each declared signal appears with its name and attributes, that one trace spans every container the UC crosses, that logs carry the trace ID, and that no attribute holds personal data. Each UC with test cases needs at least one: `trace_refresh.py` reports `uc_without_observability_tc`, which blocks M3.

## 5. Release records (Docs, Orchestrator)

- `<operations.runbook_dir>/runbook-<container>.md` (template `runbook-template.md`) for every container in the release: signals, dashboards, alerts, trace queries, failure modes from the UCs' alternate courses, recovery steps, data migration and backfill jobs (6c).
- `release-reports/<release>-deploy-checklist.md` (template `deploy-checklist-template.md`): strategy (`operations.deploy.strategy`), pre-checks, collector configured, data migration run order, smoke, rollback or forward-fix, handover.
- The release merge needs both. With `operations.handover_role` set, the wizard records who took the handover and when (the kit never signs).
- `trace_refresh.py` reports `container_without_runbook` (configured containers without a runbook).

## 6. Maintain loop (F6)

Detection is deterministic and lives in the repo: `python3 .claude/scripts/maintain_detect.py --samples <file.json> --bands operations/bands.json [--write-intake]`.
- **Samples:** JSON `{"<signal>": [[<iso time>, <value>], ...]}` exported from the backend (a scheduled job or a person exports them; the script never calls the backend).
- **Bands:** `operations/bands.json`, `{"<signal>": {"window": 30, "rules": [1, 2, 3, 4], "min": null, "max": null, "owner_uc": "<PREFIX>-UC-XXX"}}`. Rolling baseline (mean and standard deviation over the previous `window` points) and Western Electric rules: 1 one point beyond 3σ; 2 two of three beyond 2σ on one side; 3 four of five beyond 1σ on one side; 4 eight in a row on one side. `min`/`max` are hard limits.
- **Output:** findings JSON; with `--write-intake`, one `intake/<date>-signal-<signal>.md` per signal in the kit's intake format (what fired, values, baseline, rule, owner UC).
- **Triage:** the Product Owner reads a `signal` intake like any other: fix now (`/iconix-bug` flow), schedule (backlog), or dismiss (the dismissal tunes the band in `bands.json`, in the same change). Every shipped fix adds a regression TC.
- Diagnosis by an agent is read-only; a proposed fix is a PR, never a direct change in production.
