# BS-UC-001: Search Books

## Metadata
- **ID:** `BS-UC-001`
- **Release:** R1
- **Actor(s):** Customer
- **Preconditions:** The catalog contains books.

## Basic Course
1. The Customer types part of a title or an author name into the search field on the Search Page and presses Search.
2. The system finds the Books whose title or Author name contains the text.
3. The system shows the Search Results Page with the title, Author and price of each Book.
4. The Customer selects a Book and the system shows its Book Details Page.

## Alternate Course A: No match
2a. No Book matches: the system shows the Search Page again with the message "No books found" and keeps the text in the search field.

## Alternate Course B: Search text too short
1a. The Customer presses Search with fewer than two characters in the field (BR-001): the system asks for at least two characters and does not search.

## Traceability
- **Requirements:** BS-REQ-001
- **Robustness diagram:** BS-RB-001
- **Sequence diagram:** (Developer)
- **Test cases:** (Tester)
