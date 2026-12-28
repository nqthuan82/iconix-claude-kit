# Data evolution — <release>

> Kept by the Architect from M2 of the first UC in the release that changes data
> (`data_migrations.enabled: true`; method in `docs/iconix/templates/data-migration-reference.md`).
> Save as `data-evolution/<release>.md`. Handed to the person who runs production
> releases, with the deploy checklist.

- **Release:** <release>
- **Tool:** <data_migrations.tool>
- **Rollback mode:** forward-fix | down
- **Backup / restore point before the run:** <how, who>

## Run order

| # | Migration file or job | UC | ADR | Step (expand / backfill / switch / contract) | Locks and expected time | Verification |
|---|---|---|---|---|---|---|
| 1 | `db/migrations/<timestamp>_<PREFIX>-UC-XXX_<slug>` | <PREFIX>-UC-XXX | <PREFIX>-ADR-XXX | expand | <none / metadata-only / N min> | <query or check> |

## Backfill jobs

| Job | Table and rows | Batch size | Checkpoint | Throttle | Estimated time (from rehearsal TC) | Runbook |
|---|---|---|---|---|---|---|

## Contract steps left for a later release

- <what is dropped or tightened, in which release, after which verification>

## Traceability
- ADRs: <PREFIX>-ADR-XXX
- TCs: <PREFIX>-TC-XXX (migration, rehearsal)
