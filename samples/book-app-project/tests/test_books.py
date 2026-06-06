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


def test_add_book():
    collection = BookCollection()
    initial_count = len(collection.books)
    collection.add_book("1984", "George Orwell", 1949)
    assert len(collection.books) == initial_count + 1
    book = collection.find_book_by_title("1984")
    assert book is not None
    assert book.author == "George Orwell"
    assert book.year == 1949
    assert book.read is False

def test_mark_book_as_read():
    collection = BookCollection()
    collection.add_book("Dune", "Frank Herbert", 1965)
    result = collection.mark_as_read("Dune")
    assert result is True
    book = collection.find_book_by_title("Dune")
    assert book.read is True

def test_mark_book_as_read_invalid():
    collection = BookCollection()
    result = collection.mark_as_read("Nonexistent Book")
    assert result is False

def test_remove_book():
    collection = BookCollection()
    collection.add_book("The Hobbit", "J.R.R. Tolkien", 1937)
    result = collection.remove_book("The Hobbit")
    assert result is True
    book = collection.find_book_by_title("The Hobbit")
    assert book is None

def test_remove_book_invalid():
    collection = BookCollection()
    result = collection.remove_book("Nonexistent Book")
    assert result is False


def test_list_by_year_single_year():
    collection = BookCollection()
    collection.add_book("Book A", "Author", 2000)
    collection.add_book("Book B", "Author", 2001)
    result = collection.list_by_year(2000)
    assert len(result) == 1
    assert result[0].title == "Book A"


def test_list_by_year_range_inclusive():
    collection = BookCollection()
    collection.add_book("Old Book", "Author", 1990)
    collection.add_book("Middle Book", "Author", 2000)
    collection.add_book("New Book", "Author", 2010)
    result = collection.list_by_year(1990, 2000)
    assert len(result) == 2
    titles = [b.title for b in result]
    assert "Old Book" in titles and "Middle Book" in titles


def test_list_by_year_no_matches():
    collection = BookCollection()
    collection.add_book("Book", "Author", 1980)
    result = collection.list_by_year(1990, 1995)
    assert result == []


def test_list_by_year_start_greater_than_end():
    collection = BookCollection()
    collection.add_book("A", "Author", 2005)
    collection.add_book("B", "Author", 2010)
    result = collection.list_by_year(2010, 2005)
    titles = [b.title for b in result]
    assert "A" in titles and "B" in titles


def test_add_book_empty_title():
    collection = BookCollection()
    with pytest.raises(ValueError):
        collection.add_book("", "Author", 2020)


def test_add_book_whitespace_title():
    collection = BookCollection()
    with pytest.raises(ValueError):
        collection.add_book("   ", "Author", 2020)


# Tests for current behavior before refactoring

def test_list_books_returns_live_list():
    collection = BookCollection()
    collection.add_book("Live", "Author", 2000)
    books = collection.list_books()
    # Mutate returned list; current implementation returns the live list
    books.clear()
    assert len(collection.list_books()) == 0


def test_load_with_malformed_entry_raises(tmp_path, monkeypatch):
    temp_file = tmp_path / "data.json"
    # Missing 'title' field will cause Book(**b) to raise TypeError
    temp_file.write_text('[{"author":"NoTitle","year":2000,"read":false}]')
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))
    with pytest.raises(TypeError):
        BookCollection()


def test_save_raises_on_io_error(tmp_path, monkeypatch):
    import builtins

    temp_file = tmp_path / "data.json"
    temp_file.write_text("[]")
    monkeypatch.setattr(books, "DATA_FILE", str(temp_file))
    collection = BookCollection()

    def fake_replace(src, dst):
        raise OSError("simulated disk error")

    import os
    monkeypatch.setattr(os, "replace", fake_replace)
    with pytest.raises(OSError):
        collection.add_book("X", "Author", 2001)
