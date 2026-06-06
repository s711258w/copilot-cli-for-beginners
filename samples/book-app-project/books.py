import json
import os
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass, asdict
from typing import List, Optional

DATA_FILE = "data.json"


@dataclass
class Book:
    """A single book record.

    Attributes:
        title: Title of the book.
        author: Author's name.
        year: Publication year as integer (0 if unknown).
        read: Whether the book has been marked as read.

    Example:
        >>> Book(title='Dune', author='Frank Herbert', year=1965)
    """
    title: str
    author: str
    year: int
    read: bool = False


@contextmanager
def _atomic_write(file_path: str, mode: str = "w", encoding: str = "utf-8"):
    """Context manager to write to a temporary file then atomically replace.

    Yields a writable file object opened to a temporary file in the same
    directory as `file_path`. On successful exit, the temporary file is
    atomically moved to `file_path`. On error the temporary file is removed
    and the original file (if any) is left intact.
    """
    dir_name = os.path.dirname(file_path) or "."
    fd, temp_name = tempfile.mkstemp(dir=dir_name)
    # mkstemp returns an OS-level fd; wrap it with open for text I/O
    try:
        with os.fdopen(fd, mode, encoding=encoding) as f:
            yield f
        # On success, atomically replace the destination
        os.replace(temp_name, file_path)
    except Exception:
        # Clean up temp file if something went wrong
        try:
            os.remove(temp_name)
        except Exception:
            pass
        raise


class BookCollection:
    """Manage an in-memory collection of Book objects and persist to JSON.

    The collection reads from DATA_FILE on initialization and writes changes
    back to DATA_FILE when books are added, removed, or updated.
    """

    def __init__(self) -> None:
        """Create a BookCollection and load existing books.

        On construction, attempts to load existing books from DATA_FILE. If
        the data file is missing or invalid, the collection initializes as
        empty. This method does not raise; errors are handled internally for
        this simple educational sample.

        Example:
            >>> col = BookCollection()
        """
        self.books: List[Book] = []
        self.load_books()

    def load_books(self) -> None:
        """Load books from DATA_FILE if it exists.

        Behavior:
        - If DATA_FILE is missing, initializes an empty collection.
        - If DATA_FILE is not valid JSON, prints a warning and initializes
          an empty collection.
        - If JSON content is a list of objects, attempts to instantiate
          Book objects with each entry.

        Returns:
            None

        Raises:
            None — this educational implementation handles errors by
            initializing an empty collection and printing a warning.

        Example:
            >>> col.load_books()
        """
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.books = [Book(**b) for b in data]
        except FileNotFoundError:
            self.books = []
        except json.JSONDecodeError:
            print("Warning: data.json is corrupted. Starting with empty collection.")
            self.books = []

    def save_books(self) -> None:
        """Persist the current collection to DATA_FILE as JSON using atomic write.

        This method writes to a temporary file in the same directory and then
        atomically replaces DATA_FILE. This reduces the risk of leaving a
        truncated or corrupted file on disk if the process is interrupted
        during write.

        Returns:
            None

        Raises:
            OSError: If the underlying file system raises an error while
            creating or moving the temporary file. Callers may choose to
            catch this exception if they need to surface friendly messages.

        Example:
            >>> col.save_books()
        """
        data = [asdict(b) for b in self.books]
        with _atomic_write(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def add_book(self, title: str, author: str, year: int) -> Book:
        """Add a new book to the collection and persist it.

        Parameters:
            title: Non-empty title for the new book. Leading/trailing
                whitespace is stripped.
            author: Author name (may be empty).
            year: Publication year as an integer (use 0 if unknown).

        Returns:
            The Book instance that was created and added.

        Raises:
            ValueError: If `title` is empty or contains only whitespace.

        Example:
            >>> col.add_book("1984", "George Orwell", 1949)
            Book(title='1984', author='George Orwell', year=1949, read=False)
        """
        if not title or not title.strip():
            raise ValueError("Title cannot be empty")
        title = title.strip()
        book = Book(title=title, author=author, year=year)
        self.books.append(book)
        self.save_books()
        return book

    def list_books(self) -> List[Book]:
        """Return the list of books in the collection.

        Returns:
            A list of Book instances currently stored in the collection.

        Note:
            This returns the live list; callers should not mutate the returned
            list directly if they expect persistence to remain consistent.

        Example:
            >>> col.list_books()
            [Book(...), ...]
        """
        return self.books

    def find_book_by_title(self, title: str) -> Optional[Book]:
        """Find a book by title (case-insensitive).

        Parameters:
            title: The title to search for.

        Returns:
            The matching Book if found, otherwise None.

        Example:
            >>> col.find_book_by_title("Dune")
            Book(...)
        """
        for book in self.books:
            if book.title.lower() == title.lower():
                return book
        return None

    def mark_as_read(self, title: str) -> bool:
        """Mark a book identified by title as read and persist the change.

        Parameters:
            title: Title of the book to mark as read (case-insensitive).

        Returns:
            True if a matching book was found and updated; False otherwise.

        Example:
            >>> col.mark_as_read("Dune")
            True
        """
        book = self.find_book_by_title(title)
        if book:
            book.read = True
            self.save_books()
            return True
        return False

    def remove_book(self, title: str) -> bool:
        """Remove a book by title and persist the change.

        Parameters:
            title: Title of the book to remove (case-insensitive).

        Returns:
            True if a matching book was found and removed; False otherwise.

        Example:
            >>> col.remove_book("Dune")
            True
        """
        book = self.find_book_by_title(title)
        if book:
            self.books.remove(book)
            self.save_books()
            return True
        return False

    def find_by_author(self, author: str) -> List[Book]:
        """Find all books by a given author (case-insensitive).

        Parameters:
            author: Author name to search for.

        Returns:
            List of Book instances whose author matches the provided name.

        Example:
            >>> col.find_by_author("Frank Herbert")
            [Book(...), ...]
        """
        return [b for b in self.books if b.author.lower() == author.lower()]

    def list_by_year(self, start: int, end: Optional[int] = None) -> List[Book]:
        """Return books published between start and end years (inclusive).

        Backward-compatible: if end is None, treat start as a single year.
        If start > end, the values are swapped so the function always returns
        books where year is between min(start,end) and max(start,end) inclusive.

        Parameters:
            start: Start year or single year when end is None.
            end: Optional end year (inclusive). If None, the function
                considers only the `start` year.

        Returns:
            A list of Book objects whose year is between start and end.

        Example:
            >>> col.list_by_year(1990, 2000)
            [Book(...), ...]
        """
        if end is None:
            end = start
        if start > end:
            start, end = end, start
        return [b for b in self.books if start <= b.year <= end]