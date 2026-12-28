# Security reference (kit baseline + organization policy)

Loaded on demand when `security.enabled: true` in `iconix.config.yaml`, by the Product Owner (M1), Architect (M2), Tester (M3 and Phase 9), Reviewer (Phase 9) and Traceability (gates). The kit baseline uses public standards only. Organization policy is never written into the kit: a project lists it in `security.policy_sources`, and the agents consult it.

## 1. Layers and precedence

| Layer | Where | What |
|---|---|---|
| Kit baseline | this file | STRIDE threat model; OWASP ASVS chapters as the requirement checklist at `security.asvs_level` (1 by default); OWASP Top 10 and CWE Top 25 for code review; optional `security.extra_standards` (e.g. `pci-dss` for card data, `gdpr` for personal data) |
| Organization policy | `security.policy_sources` in the project config | Policies, directives and processes of the organization, read from a file, a URL or an MCP connector |
| Project | `iconix.config.yaml` `security:` | Switches, relevance rule, sign-off role, tool commands |

Where the baseline and a policy differ, apply the stricter one and say which. Where a policy contradicts itself or the project, do not resolve it: write the conflict in the gate report under `## Policy conflicts` with the source's code and owner, and the user takes it to that owner. Policy sources are read-only.

## 2. Consulting policy sources

Each entry of `security.policy_sources`:
```yaml
- kind: file | url | mcp
  path: docs/policies/secure-development.md   # kind: file
  url: https://...                             # kind: url
  server: "<MCP server name>"                  # kind: mcp
  refs: [<document codes or ids>]              # what to read
  use_for: [requirements, threat_model, review, testing, release]
```
- Read only the sources whose `use_for` matches your step. For `mcp`, search the server for each ref and read it; if the connector is not available in the session, say so in your report and continue on the baseline (never invent policy text).
- Cite each source you used as `<code> <title> v<version> §<section>` in the artifact (threat model `Policies consulted`, REQ `Source`, review finding). Quote at most one sentence; do not copy policy text into the repo.
- The gate report lists the sources consulted and their versions under `## Policies consulted`.

## 3. When a UC is security relevant (M1)

Use `security.relevance_rule` when set. Kit default: the UC adds or changes a security control (authentication, authorization, session, cryptography, audit logging, input handling at a trust boundary) or changes who may do what (the access model). Personal data alone does not make a UC security relevant: it brings in `security.privacy_role` when set. Every UC in the current release carries `- **Security relevant:** yes|no — <reason>` in its Metadata.

## 4. Security requirements (M1, Product Owner)

For a relevant UC, write REQs that cover what applies of:
1. Confidentiality, integrity and availability of the data it touches (by classification)
2. Authentication and access control (who may do each step)
3. Audit logging and monitoring
4. Data protection and privacy
5. Regulatory and compliance obligations
6. Integration security (each external call or inbound interface)

ASVS level 1 chapters to check them against: V1 Architecture (threat model exists), V2 Authentication, V3 Session, V4 Access control, V5 Validation and encoding, V7 Error handling and logging, V8 Data protection, V9 Communications, V10 Malicious code, V12 Files, V13 API, V14 Configuration. Level 2 adds stronger controls in each chapter; level 3 is for the highest-assurance systems.

## 5. Threat model (M2, Architect)

One file per relevant UC: `threat-models/<PREFIX>-UC-XXX-threats.md` from `templates/threat-model-template.md`.
- Assets: data and functions the UC exposes. Trust boundaries: each place data crosses between actors, containers or third parties (from the RB boundaries and the container mapping).
- Threats: walk STRIDE over each boundary crossing:

| STRIDE | Ask | Typical control |
|---|---|---|
| Spoofing | Can someone act as another user or system? | Authentication, mutual TLS, signed tokens |
| Tampering | Can data be changed in transit or at rest? | Integrity checks, TLS, server-side validation |
| Repudiation | Can a user deny an action? | Audit log with who, what, when |
| Information disclosure | Can data leak (errors, logs, responses)? | Authorization on read, minimal responses, encryption, generic errors |
| Denial of service | Can the function be exhausted? | Rate limits, timeouts, quotas, input size limits |
| Elevation of privilege | Can a user do more than allowed? | Server-side authorization on every request, least privilege |

- Each threat row names a control (`C1`, `C2` …) or is `accepted` with who accepted it and why. A control row names where it lives (class or container) and the TC that verifies it.
- A new or changed security pattern (a way of doing authentication, authorization, cryptography or secret handling) needs an ADR, `Significant because: security pattern`.
- With `security.signoff_role` set, the Orchestrator asks the user in the M2 wizard who signed the threat model and when (a `[Decision][security]` item); the answer goes into the file's `Sign-off` line. The kit records the sign-off; it never signs.

## 6. Security tests (M3 and Phase 9, Tester)

- One TC with `## Type: security` per control in the threat model, citing `- **Security controls:** <PREFIX>-UC-XXX C1`; write its ID into the control's `Verified by TC` cell. Data-driven TCs for many inputs to one control (see `# Test types`).
- Typical cases: access without login, access to another user's data (IDOR), role escalation, input at each boundary (injection, oversized input), error responses that reveal internals, missing audit entry.
- Test data never comes from production. Seed data is synthetic.

## 7. Code review (Phase 9.2, Reviewer check 9)

For each changed file in a relevant UC: every control of the threat model is present where the control row says; no hard-coded secret, password or key; no endpoint without authentication unless the threat model says it is public; input validated at the boundary and output encoded; errors do not reveal stack traces or internals; OWASP Top 10 and CWE Top 25 patterns (injection, broken access control, weak crypto, SSRF, deserialization). A missing control or a secret is `[SECURITY]` and blocks the merge; a weaker pattern is `[SECURITY]` advice.

## 8. Tool evidence (9.4 and release)

`security.tools` holds the commands or names: `sast`, `secrets_scan`, `dependency_scan` (every merge) and `dast` (before the release merge, against the release build; containers per `e2e-performance-reference.md` §1). The Tester records each run in the cycle log `## Security evidence` (tool, commit, result, findings) and, before the release merge, in `release-reports/<release>-security-<date>.md`. A tool left empty is not run and the report says so. With `security.on_fail: block`, a failed scan or a missing run blocks the merge; with `warn` the user decides.

With `security.signoff_role` set and a relevant UC in the release, the release merge also needs the sign-off of that role, asked in the wizard like the threat-model sign-off.
