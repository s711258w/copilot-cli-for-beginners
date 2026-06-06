import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import builtins
import pytest
import utils


def make_input(inputs):
    it = iter(inputs)
    def _input(prompt=''):
        try:
            return next(it)
        except StopIteration:
            raise RuntimeError("No more input values")
    return _input


def test_get_book_details_valid(monkeypatch):
    inputs = ["Valid Title", "Author Name", "1999"]
    monkeypatch.setattr(builtins, 'input', make_input(inputs))
    title, author, year = utils.get_book_details()
    assert title == "Valid Title"
    assert author == "Author Name"
    assert year == 1999


def test_get_book_details_reprompts_on_empty_title(monkeypatch, capsys):
    # First input is empty, then a valid title
    inputs = ["", "  ", "Real Title", "Auth", "2000"]
    monkeypatch.setattr(builtins, 'input', make_input(inputs))
    title, author, year = utils.get_book_details()
    assert title == "Real Title"
    assert author == "Auth"
    assert year == 2000


def test_get_book_details_invalid_year_defaults_to_zero(monkeypatch, capsys):
    inputs = ["Title", "Author", "notayear"]
    monkeypatch.setattr(builtins, 'input', make_input(inputs))
    title, author, year = utils.get_book_details()
    assert title == "Title"
    assert author == "Author"
    assert year == 0


def test_get_book_details_very_long_title(monkeypatch):
    long_title = "T" * 1000
    inputs = [long_title, "Author", "2021"]
    monkeypatch.setattr(builtins, 'input', make_input(inputs))
    title, author, year = utils.get_book_details()
    assert title == long_title
    assert len(title) == 1000
    assert year == 2021


def test_get_book_details_special_characters_in_author(monkeypatch):
    special_author = "José Łukasz O'Connor"
    inputs = ["Title", special_author, "1984"]
    monkeypatch.setattr(builtins, 'input', make_input(inputs))
    title, author, year = utils.get_book_details()
    assert author == special_author
    assert title == "Title"
    assert year == 1984
