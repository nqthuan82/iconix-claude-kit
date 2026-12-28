"""Catalog of books. BS-UC-001, BS-SD-001, class model Catalog."""
from dataclasses import dataclass, field


@dataclass
class Book:
    title: str
    author: str
    price: float


@dataclass
class Catalog:
    books: list = field(default_factory=list)

    def find_books(self, text):
        """BS-SD-001: find_books(text) — title or author name contains the text."""
        needle = text.lower()
        return [b for b in self.books if needle in b.title.lower() or needle in b.author.lower()]
