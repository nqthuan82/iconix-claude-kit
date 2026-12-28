# NFR Annotations — `BS-UC-001`

## Use case
- **ID:** `BS-UC-001`
- **Title:** Search Books
- **Container mapping:** `BS-UC-001-containers.md`

## Applied NFRs

| NFR ID | Category | Target | Where enforced (container + class) | Reviewer-checkable signal |
|---|---|---|---|---|
| `BS-NFR-001` | Performance | Search answers in under 1 s p95 with 100 000 books | `Backend.SearchService` | Response time logged per search; assertion in the system test |

## Traceability
- **UC:** BS-UC-001
