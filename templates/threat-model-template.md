# <PREFIX>-UC-XXX Threat model — <use case title>

<!-- One file per security-relevant UC: threat-models/<PREFIX>-UC-XXX-threats.md.
     Written by the Architect at M2 (docs/iconix/templates/security-reference.md §5). -->

- **Use case:** <PREFIX>-UC-XXX
- **Security relevant because:** <the UC's reason, from its Metadata>
- **Policies consulted:** <code title vX §section, from policies.sources (use_for: security)> | baseline only
- **Sign-off:** <role> <name> <YYYY-MM-DD> | pending | not required

## Assets
| Asset | Classification | Why it matters |
|---|---|---|
| | | |

## Trust boundaries
| Boundary | From → to | Data crossing |
|---|---|---|
| | | |

## Threats
| ID | STRIDE | Threat | Control | Status |
|---|---|---|---|---|
| T1 | Spoofing | | C1 | mitigated |
| T2 | Denial of service | | | accepted by <who> <date>: <reason> |

## Controls
| ID | Control | Where (class / container) | Verified by TC |
|---|---|---|---|
| C1 | | | <PREFIX>-TC-XXX |

## Accepted risks
- <threat ID>: <who accepted, when, why, review date>

## Traceability
- **REQs:** <PREFIX>-REQ-XXX
- **ADRs:** <PREFIX>-ADR-XXX (security pattern)
