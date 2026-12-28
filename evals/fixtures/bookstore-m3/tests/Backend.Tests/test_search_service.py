"""BS-TC-004, BS-TC-005 (unit) for BS-UC-001."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src", "Backend"))
from bookstore.catalog import Book, Catalog
from bookstore.search_service import SearchService

SVC = SearchService(Catalog([Book("The Hobbit", "J. R. R. Tolkien", 10.0), Book("Dune", "Frank Herbert", 12.0)]))


def test_bs_tc_004_short_text_rejected():
    for text, ok in [("", False), ("a", False), (" a ", False), ("du", True)]:
        assert SVC.validate_search_text(text) is ok


def test_bs_tc_005_find_by_title_or_author():
    assert [b.title for b in SVC.search("hobb")["books"]] == ["The Hobbit"]
    assert [b.title for b in SVC.search("herbert")["books"]] == ["Dune"]
    assert SVC.search("zzz")["message"] == "No books found"
