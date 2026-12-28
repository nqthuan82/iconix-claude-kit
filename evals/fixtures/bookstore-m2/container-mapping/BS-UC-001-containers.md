# Container Mapping — `BS-UC-001`

## Use case
- **ID:** `BS-UC-001`
- **Title:** Search Books
- **Robustness diagram:** `BS-RB-001`

## Containers traversed

| Container | Effective stack | Role in this UC | What this UC does here | Source RB nodes | Testability seam |
|---|---|---|---|---|---|
| `Backend` | python / pytest | Application service and domain | Validates the search text, finds books in the catalog, shapes the results | `Validate Search Text`, `Find Books`, `Show Results`, `Show Book Details` (Controllers); `Catalog`, `Book` (Entities); Search Page, Search Results Page, Book Details Page (Boundaries) | **Unit seam:** `SearchService` with an in-memory catalog |

## Traceability
- **UC:** BS-UC-001
- **RB:** BS-RB-001
