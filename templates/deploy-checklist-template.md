# Deploy checklist — <release>

> Written by the Docs agent at release (`operations.enabled: true`; `operations-reference.md` §5).
> Save as `release-reports/<release>-deploy-checklist.md`. The person who runs the
> production release ticks it; the kit never runs a production deploy.

- **Release:** <release> | **Strategy:** rolling | blue-green | canary
- **Runbooks:** <links, one per container>
- **Data evolution plan:** `data-evolution/<release>.md` | none

## Before

- [ ] CI green on the merge commit; gate reports approved
- [ ] Restore point / backup taken (when data changes)
- [ ] OTel Collector and dashboards configured for every new signal
- [ ] Alerts in place for every SLO in the runbooks

## Deploy

- [ ] Data migrations in run order (`data-evolution/<release>.md`), each verified
- [ ] Containers deployed per strategy; health endpoints green
- [ ] Smoke: <UCs and checks>; one trace end to end per smoke UC

## After

- [ ] Backfill jobs started and watched (when any)
- [ ] Golden signals within SLO for <period>
- [ ] Rollback or forward-fix ready: <how>

## Handover

- **Handed over to:** <operations.handover_role> | **When:** <date> | **Recorded by:** wizard
