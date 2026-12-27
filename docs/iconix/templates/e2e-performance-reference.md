# E2E and performance test reference

> Loaded on demand by the Tester when `testing.e2e.enabled` or `testing.performance.enabled` is true (`agents/iconix-tester.md` `# E2E and performance tests`), and by the Orchestrator for the release gate. Kit extension beyond the ICONIX book: Ch12 places system and acceptance testing after CDR but says nothing about running them against a deployed build or about load tests.

## 1. Environment

`environment: container` is the default for both e2e and performance runs.

| Setting | Meaning |
|---|---|
| `container_engine: auto` | `podman` when `podman --version` succeeds, else `docker`; neither present → stop and report it (never fall back to running on the host silently) |
| `container_engine: podman` / `docker` | Use that engine; if it is missing, stop and report |
| `environment: local` | Run `start_command` on the host; use only when the user chose it |

**Starting the system under test (SUT).**
1. `compose_file` set → `<engine> compose -f <compose_file> up -d --build` (podman: `podman compose` or `podman-compose`).
2. Else build and run one image per container in `container-mapping/<PREFIX>-UC-XXX-containers.md` that has a Dockerfile (path in the mapping, else `<container>/Dockerfile`); publish the port in `base_url`.
3. Else `start_command` on the host and say so in the result (`environment: local (no container files)`).
4. Wait for `base_url` (or the health URL in the container mapping) to answer, at most 120 s; a timeout is a failed run, not a skipped one.
5. Seed the data the TC or the NFR names (e.g. "300,000 books") with the project's seed script; record the row counts.
6. Tear down after the run (`compose down`, `rm -f`), also on failure.

The build is the **release build** (e.g. `dotnet publish -c Release`, `npm run build`), never a debug or watch server.

## 2. E2E runs (system and acceptance TCs)

- Runner from `testing.e2e.runner` (Playwright, Cypress, Selenium, or plain HTTP tests in the project's test framework). The test code drives the SUT only through its public surface: the UI or the published API at `base_url`. No direct calls into classes, no test doubles inside the SUT.
- Every system, acceptance and acceptance-bdd TC of the UC runs against the SUT; a TC that cannot run e2e (e.g. needs a clock jump) says why in its file and runs at integration level instead.
- Evidence goes into the cycle log `## E2E evidence`: date, commit SHA, engine and version, image tags, runner and version, command, passed / failed / skipped counts, the failing TC IDs.

## 3. Release smoke (before the release merge)

On the integration branch (`git.integration_branch` with `{release}` filled in), with every UC of the release merged: run the whole e2e suite once (all UCs of the release), same environment rules. Result into `release-reports/<release>-smoke-<date>.md`. A failure blocks the release merge under `on_fail: block`.

## 4. Performance runs

**Which TCs.** A TC of `## Type: performance` is derived from an NFR fitness function whose check is a load or latency test (`docs/nfr-catalog.md` `Fitness function` column). It names the NFR, the load model (users, arrival rate or burst, think time, duration), the data volume and the pass criterion (e.g. p95 < 1.5 s at 300 concurrent users, error rate < 1 %).

**Load client in its own container.** Never run the load client in the SUT's container or process. Use the tool's official image:

| Tool | Image (pin a version) | Script |
|---|---|---|
| k6 | `grafana/k6:<version>` | `perf/<TC-ID>.js` |
| Locust | `locustio/locust:<version>` | `perf/<TC-ID>.py` |
| JMeter | `justb4/jmeter:<version>` or a project image | `perf/<TC-ID>.jmx` |
| NBomber | project test image (.NET) | `perf/<TC-ID>/` project |

Run it on the same network as the SUT (`--network <compose network>` or `host.containers.internal` / `host.docker.internal`). Give the SUT and the client explicit CPU and memory limits and record them; results without limits are not comparable.

**When.** `when: before_release` (default) runs every performance TC in the release smoke; `nightly` leaves scheduling to CI and the release gate reads the latest result; `every_merge` also runs the UC's performance TCs at 9.2.

**Result file** `perf-reports/<TC-ID>-<date>.md`: TC and NFR IDs, commit SHA, engine, image tags and versions, CPU / memory limits, data volume, load model, duration, p50 / p95 / p99, throughput, error rate, pass or fail against the criterion. One line per run also goes into the cycle log `## Performance results`.

**No tool configured.** When `testing.performance.tool` is empty, the Tester does not leave the TC unrunnable: it reports a Decision for the Orchestrator's wizard ("tool for <NFR-ID>: k6 (proposed) | Locust | NBomber | JMeter") and writes the script once the user answers.

## 5. Release gate

With `testing.e2e` or `testing.performance` enabled, the release merge needs:
- a passing release smoke report for the release (e2e), and
- for every NFR with a load or latency fitness function: a performance TC whose latest result passed on a commit of the release.

Under `on_fail: warn` a failure is recorded in the release report and the user decides; under `block` the Orchestrator does not offer the release merge.
