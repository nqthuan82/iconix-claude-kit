# Data migration reference (database schema and data changes)

Loaded on demand when `data_migrations.enabled: true` in `iconix.config.yaml`, by the Architect (M2), Developer and Tester (M3 and Phase 9), Reviewer (Phase 9) and Traceability (gates). "Data migration" here means changing a database schema and its data. It has nothing to do with the `iconix-migration*` agents, which reverse-engineer existing code.

## 1. Roles

| Who | Does | Never |
|---|---|---|
| Architect (M2) | Chooses the strategy in the ADR's `## Data evolution` (and a Volume block for large tables); keeps `data-evolution/<release>.md` (template `data-evolution-template.md`) listing every migration and backfill of the release in run order | Leaves an entity change without a strategy |
| Developer (Phase 9) | Writes one migration per change in the module's folder matching `data_migrations.dir`, UC ID in the file name (`<timestamp>_<PREFIX>-UC-XXX_<slug>`, or `<timestamp>_<PREFIX>_UC_XXX_<Name>` when the tool needs an identifier, e.g. EF Core); a backfill is a separate, resumable job | Drops or recreates the database instead of migrating; edits a migration that was already released |
| Tester (M3, Phase 9) | Writes `Type: migration` TCs (and a `rehearsal` TC for large tables), run on a database in a container | Uses production data |
| Reviewer (9.2) | `[DRIFT]`: an entity or column change without a migration, an edited released migration, a migration that does not follow its ADR | — |
| Production run | Not the kit's. At SYNOT the Production Release Manager runs it (OPS-DIR-005, DEL-DIR-007). The kit hands over the plan, scripts, tests and the deploy checklist | — |

## 2. Baseline strategy: expand → migrate → contract

A schema change must work with the previous and the new code version at the same time, so a deploy or a rollback of the code never breaks on the schema.

1. **Expand** (release N): add, never rename or drop. New column nullable or with a default; new table beside the old one.
2. **Write both** (release N): the new code writes the new shape for new and changed rows and reads the old shape as a fallback.
3. **Backfill** (after the deploy of N): fill old rows, as a separate job (§3).
4. **Switch reads** (N or N+1, behind a flag when risky): read the new shape only; verify (§3).
5. **Contract** (a later release): drop the old column or table, add NOT NULL, remove the fallback.

`rollback: forward-fix` (default): a failed migration is fixed by the next migration; take a backup or point-in-time restore point before the run. `rollback: down`: every migration has a tested down script.

## 3. Large tables (above `large_table_rows`)

The ADR adds a **Volume** block: estimated rows, which statements lock and for how long, online DDL or not, backfill plan, rehearsal plan, verification.

- **No backfill needed when possible.** A constant default is metadata-only on current engines (SQL Server `ADD ... NOT NULL DEFAULT <const>`, PostgreSQL 11+, MySQL 8 `ALGORITHM=INSTANT`). A value derived from the same row can be a computed column.
- **Online DDL.** SQL Server `ONLINE = ON, RESUMABLE = ON` for indexes; PostgreSQL `CREATE INDEX CONCURRENTLY`; MySQL gh-ost or pt-online-schema-change.
- **Backfill job**, never inside the deploy-time migration (tools such as EF Core run migrations in one transaction at deploy): key-range batches small enough to avoid lock escalation (SQL Server: under 5,000 rows per transaction), `WHERE new_col IS NULL` so a re-run is idempotent, a checkpoint table so it resumes, throttling on log growth, replica lag and CPU, off-peak runs, parallel workers on disjoint ranges or partitions. Estimate the run time from the rehearsal throughput and write it in the ADR.
- **Restructuring** (split or merge tables, type changes): a shadow table filled by dual-write or CDC, then a switch.
- **Verify before contract:** `COUNT(*) WHERE new_col IS NULL = 0`, row counts and sample checksums against the source.
- Its own runbook entry (operations pack 6d when enabled).

## 4. Tests (Tester)

- `Type: migration`: start from the previous release's schema with seed data (`data_migrations.seed_dir`), run the release's migrations, check that the data is kept and correct, that the old code version still works on the expanded schema, and that the rollback (down script or forward-fix) works. Run on a database in a container (podman, else docker), never against shared or production databases. The seed data in `data_migrations.seed_dir` may be files (SQL, JSON) or test-code builders (common in .NET and Java), kept with the tests.
- `Type: rehearsal` (large tables): generate production-sized data (or the largest practical sample and extrapolate), run migration and backfill, measure the time and compare with the ADR's estimate; a run over the estimate is a finding for the Architect.

## 5. Checks (`trace_refresh.py`, when enabled)

- `migration_without_uc`: a file in `data_migrations.dir` with no UC ID (`UC-003` or `UC_003`) in its name. `dir` takes folders or globs, comma-separated (`src/Backend/*/Infrastructure/Migrations` for one migrations folder per module). Files listed in `.traceignore` are skipped: tool-generated files (EF Core `*.Designer.cs`, `*ModelSnapshot.cs`) and migrations written before the pack was enabled.
- `migration_without_tc`: a UC with migrations and no `migration` or `rehearsal` TC (blocks M3 and the 9.4 merge; owner Tester).
- `migration_without_adr`: a UC with migrations and no ADR citing it with a `## Data evolution` section (blocks M3 and the 9.4 merge; owner Architect).
