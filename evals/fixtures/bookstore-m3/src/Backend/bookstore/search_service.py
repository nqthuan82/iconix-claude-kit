"""Search service. BS-UC-001, BS-RB-001 controllers Validate Search Text, Find Books, Show Results; BS-SD-001."""

MIN_LENGTH = 2  # BR-001


class SearchService:
    def __init__(self, catalog):
        self.catalog = catalog

    def validate_search_text(self, text):
        return len((text or "").strip()) >= MIN_LENGTH

    def search(self, text):
        if not self.validate_search_text(text):
            return {"message": "Enter at least two characters", "books": [], "text": text}
        books = self.catalog.find_books(text.strip())
        if not books:
            return {"message": "No books found", "books": [], "text": text}
        return {"message": "", "books": books, "text": text}
