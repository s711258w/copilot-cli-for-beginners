import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import books
from books import BookCollection


@pytest.fixture(autouse=True)
def use_temp_data_file(tmp_path, monkeypatch):
    """Use a temporary data file for each test."""
    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))


def test_add_book_increases_count():
    col = BookCollection()
    before = len(col.books)
    col.add_book("New Book", "Author", 2020)
    assert len(col.books) == before + 1
    b = col.find_book_by_title("New Book")
    assert b is not None
    assert b.author == "Author"


def test_add_duplicate_titles_allowed():
    col = BookCollection()
    col.add_book("Dup", "A", 2000)
    col.add_book("Dup", "B", 2001)
    titles = [b.title for b in col.list_books()]
    assert titles.count("Dup") == 2


def test_remove_book_success():
    col = BookCollection()
    col.add_book("To Remove", "Author", 1999)
    assert col.remove_book("To Remove") is True
    assert col.find_book_by_title("To Remove") is None


def test_remove_nonexistent_returns_false():
    col = BookCollection()
    assert col.remove_book("Does Not Exist") is False


def test_find_by_title_case_insensitive():
    col = BookCollection()
    col.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    assert col.find_book_by_title("the hobbit") is not None
    assert col.find_book_by_title("THE HOBBIT") is not None


def test_find_by_author_exact_match():
    col = BookCollection()
    col.add_book("Book1", "Jane Doe", 2000)
    col.add_book("Book2", "John Smith", 2010)
    result = col.find_by_author("Jane Doe")
    assert len(result) == 1
    assert result[0].title == "Book1"


def test_find_by_author_no_match():
    col = BookCollection()
    col.add_book("Book", "Some Author", 2005)
    result = col.find_by_author("Other")
    assert result == []


def test_mark_as_read_success_and_persistence():
    col = BookCollection()
    col.add_book("Readable", "Author", 2001)
    assert col.mark_as_read("Readable") is True
    b = col.find_book_by_title("Readable")
    assert b.read is True
    # reload from disk to ensure persisted
    new_col = BookCollection()
    b2 = new_col.find_book_by_title("Readable")
    assert b2 is not None and b2.read is True


def test_mark_as_read_nonexistent_returns_false():
    col = BookCollection()
    assert col.mark_as_read("Nope") is False


def test_list_books_empty_data():
    col = BookCollection()
    assert col.list_books() == []


def test_persistence_round_trip(tmp_path, monkeypatch):
    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))
    col = BookCollection()
    col.add_book("Persist", "Author", 2022)
    # create a fresh instance to reload from disk
    new_col = BookCollection()
    b = new_col.find_book_by_title("Persist")
    assert b is not None
    assert b.author == "Author"
