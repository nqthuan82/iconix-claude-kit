# Policy reference (organization policies as inputs)

Loaded on demand when `iconix.config.yaml` lists policy sources in `policies.sources`, the only place for them. Read by the Product Owner (REQs, M1), the Architect (ADRs, M2), the agents of an enabled extension pack (security, and later data, operations, UX) and Traceability (gate reports). The kit never contains an organization's policy text: a project lists where its policies live, and the agents consult them, read-only.

## 1. Sources

Each entry of `policies.sources`:
```yaml
- kind: file | url | mcp
  path: docs/policies/secure-development.md   # kind: file
  url: https://...                             # kind: url
  server: "<MCP server name>"                  # kind: mcp
  refs: [<document codes or ids>]              # what to read
  owner: "<role that answers conflicts>"       # optional; else the owner named in the document
  use_for: [requirements, design, security, data, operations, ux, testing, review, release]
```

| `use_for` | Who reads it | When | Cited in |
|---|---|---|---|
| `requirements` | Product Owner | writing REQs, before M1 | REQ `## Traceability` → `Policies:` |
| `design` | Architect | writing ADRs and container mappings, before M2 | ADR `## Status` → `Policies:` |
| `security` | security pack agents | see `security-reference.md` | threat model `Policies consulted`, REQ, review finding |
| `data`, `operations`, `ux` | the agents of those packs, when shipped | their steps | their artifacts |
| `testing`, `review`, `release` | Tester, Reviewer, Orchestrator release gate | Phase 9 and release | TC, review finding, cycle log |

## 2. How to consult

- Read only the sources whose `use_for` matches your step. For `mcp`, search the server for each ref and read it. If a source cannot be read (connector not in the session, file missing, URL down), say so in your report and continue without it; never invent policy text.
- Cite each source you used as `<code> <title> v<version> §<section>`. Quote at most one sentence; never copy policy text into the repo.
- Where the kit's own rule and a policy differ, apply the stricter one and say which.

## 3. Conflicts

A conflict is a policy that contradicts a stakeholder ask, another policy, the project config or the chosen design. Never resolve it yourself. Write it in the artifact where you found it:

`- **Policy conflict:** <code> §<section> (owner: <role>) — <what conflicts with what>`

The user takes it to the owner. Traceability lists every conflict in the gate report under `## Policy conflicts`. An open conflict (no row in `## Dispositions` with the owner's answer or the user's decision) is a blocker at M2 and every later gate; at M1 it is listed, not blocking, so the owner can answer before design starts.

## 4. Gate report

Traceability fills, from `trace_refresh.py` `policy` and the artifacts in scope:
- `## Policies consulted`: each citation, with the artifact that cites it; `none configured` when there are no sources.
- `## Policy conflicts`: one row per conflict line, with its status (open, or the Disposition that closed it).
