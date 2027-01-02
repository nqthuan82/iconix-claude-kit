# E2E and performance test reference

> Loaded on demand by the Tester when `testing.e2e.enabled` or `testing.performance.enabled` is true (`agents/iconix-tester.md` `# E2E and performance tests`), and by the Orchestrator for the release gate. Ch12, Table 12-1 runs system testing "in an environment that is as close as possible to the production environment"; the container run and the load tests are the kit's way of doing that.

## 0. What "done" means with E2E on

`testing.e2e.enabled: true` is the default for new projects. A UC is not done on in-process tests: its system and acceptance TCs pass against the release build running in containers before the Reviewer sees it (9.1 → 9.2) and on the commit that is merged (9.4). The release smoke (§3) only re-checks the deployment environment; it is not where a UC is first proven. Switch E2E off only when the project has no deployable build (e.g. a library), and say why in a comment beside `enabled: false`.

`trace_refresh.py` check `e2e_evidence_missing`: a UC in Phase 9 with no passing row in `## E2E evidence` whose commit matches its current code (no tracked code file differs; `.md`, `.puml`, `.html`, `.txt` do not count), or a merged UC with no passing row at all. It blocks 9.2 and 9.4 under `on_fail: block`.

## 1. Environment

`environment: container` is the default for both e2e and performance runs.

| Setting | Meaning |
|---|---|
| `container_engine: auto` | `podman` when `podman --version` succeeds, else `docker`; neither present → stop and report it (never fall back to running on the host silently) |
| `container_engine: podman` / `docker` | Use that engine; if it is missing, stop and report |
| `environment: local` | Run `start_command` on the host; use only when the user chose it |

**Starting the system under test (SUT).**
1. `compose_file` set → `<engine> compose -f <compose_file> up -d --build` (podman: `podman compose` or `podman-compose`).
2. Else build and run one image per container in `container-mapping/<PREFIX>-UC-XXX-containers.md` that has a Dockerfile (path in the mapping, else `<container>/Dockerfile`).
3. Else `start_command` on the host and say so in the result (`environment: local (no container files)`).
4. Wait until the SUT answers (its address: `base_url` when set, else from the container files), at most 120 s; a timeout is a failed run, not a skipped one.

**Container files.** The Architect names, in the container mapping's `## Runtime (E2E)` section, for each container that runs as a process: the Dockerfile (or image), the port, the health URL, and the compose file when there is one. The Developer writes those files in 9.1 with the code, as part of the UC. Their values are for throwaway test containers only; real staging and production values never go into git. The compose file names each variable as `${VAR:-<test value>}`, and real values come from the environment. Agents write no dotenv file of any kind: the kit's deny rules hide `.env.*` from them. A container with no file to run it from is a gap the Tester reports, never a reason to fall back to the host.
5. Seed the data the TC or the NFR names (e.g. "300,000 books"); record the row counts. Each system and acceptance TC states its data in `## Preconditions`; the Tester writes it as seed in `data_migrations.seed_dir` (used even when that pack is off), and each test sets up its own data. The Developer owns the schema, the migrations and the reference data the app needs to start. A TC whose data has no seed is a gap to fill, never a TC to skip.
6. Tear down after the run (`compose down`, `rm -f`), also on failure.

The build is the **release build** (e.g. `dotnet publish -c Release`, `npm run build`), never a debug or watch server.

## 2. E2E runs (system and acceptance TCs)

- Runner from `testing.e2e.runner` (Playwright, Cypress, Selenium, or plain HTTP tests in the project's test framework). The test code drives and observes the SUT only through its public surface, in its protocol (UI, HTTP, gRPC, messages through a broker). No direct calls into classes, no test doubles inside the SUT.
- Every system, acceptance and acceptance-bdd TC of the UC runs against the SUT; a TC that cannot run e2e (e.g. needs a clock jump) says why in its file and runs at integration level instead.
- **One implementation per TC.** With E2E on, a system or acceptance TC is implemented once, as an e2e test. An in-process version worth keeping (e.g. a fast check of a failure only a test double can cause) becomes a new integration TC with its own ID; it never counts as the system TC passing.
- **When.** The UC's e2e TCs at the end of 9.1, before the Tester signals ready, and again after each 9.3 fix that changes code, so the run matches the commit the Reviewer sees (`Scope: UC`). At 9.4 Step 3, the whole e2e suite (every merged UC plus this one) on the commit being merged (`Scope: all`): a failure in another UC's test is a regression, handled as in the Tester's 9.1 step 6.
- Evidence goes into the cycle log `## E2E evidence`: date, commit SHA, engine and version, image tags, runner and version, command, passed / failed / skipped counts, the failing TC IDs.

## 3. Release smoke (before the release merge)

On the integration branch (`git.integration_branch` with `{release}` filled in), with every UC of the release merged: run the whole e2e suite once (all UCs of the release). It re-checks the deployment, not the UCs: against `testing.e2e.release_base_url` (the deployed test or staging environment, normally from the CI pipeline) when set, else in containers by the §1 rules. Result into `release-reports/<release>-smoke-<date>.md`. A failure blocks the release merge under `on_fail: block`.

## 3a. UCs merged before E2E was on

When E2E is switched on in a project with merged UCs, `e2e_evidence_missing` lists them as "merged before E2E: backfill". The Orchestrator dispatches the Tester for them on a branch `test/e2e-backfill-<release>`: their system and acceptance TCs become e2e tests (one implementation per TC), the run goes into each UC's cycle log `## E2E evidence`, and the branch merges like a UC (9.2 review of the test code, 9.4). The release smoke waits until the list is empty. A failure found there is a bug (`/iconix-bug`), not a test to skip.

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
