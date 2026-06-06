from typing import List, Tuple, Any


def format_menu() -> str:
    """Return the main menu string (pure formatter)."""
    return (
        "\n📚 Book Collection App\n"
        "1. Add a book\n"
        "2. List books\n"
        "3. Mark book as read\n"
        "4. Remove a book\n"
        "5. Exit\n"
    )


def print_menu() -> None:
    """Print the main menu (thin wrapper around formatter)."""
    print(format_menu())


def get_user_choice() -> str:
    while True:
        choice = input("Choose an option (1-5): ").strip()
        if not choice:
            print("Please enter a choice.")
            continue
        if not choice.isdigit():
            print("Please enter a number (1-5).")
            continue
        num = int(choice)
        if num < 1 or num > 5:
            print("Choice must be between 1 and 5.")
            continue
        return choice


def get_book_details() -> Tuple[str, str, int]:
    """
    Prompt the user for book details and return them.

    Prompts:
    - "Enter book title: " (re-prompts until a non-empty title is provided)
    - "Enter author: " (may be empty)
    - "Enter publication year: " (attempts to parse an integer; defaults to 0 on invalid input)

    Returns:
    - tuple[str, str, int]: (title, author, year)
        title: non-empty string entered by the user
        author: string (may be empty)
        year: integer publication year (0 if parsing failed)

    Side effects:
    - Prints error messages for empty title or invalid year.
    """
    while True:
        title = input("Enter book title: ").strip()
        if not title:
            print("Title cannot be empty. Please enter a title.")
            continue
        break
    author = input("Enter author: ").strip()

    year_input = input("Enter publication year: ").strip()
    try:
        year = int(year_input)
    except ValueError:
        print("Invalid year. Defaulting to 0.")
        year = 0

    return title, author, year


def format_books(books: List[Any]) -> str:
    """Return a formatted string representing the list of books."""
    if not books:
        return "No books in your collection."

    lines: List[str] = ["\nYour Books:"]
    for index, book in enumerate(books, start=1):
        # Be defensive: support dict-like or object-like book
        title = getattr(book, "title", None) or book.get("title") if isinstance(book, dict) else getattr(book, "title", "<unknown>")
        author = getattr(book, "author", None) or book.get("author") if isinstance(book, dict) else getattr(book, "author", "<unknown>")
        year = getattr(book, "year", None) or book.get("year") if isinstance(book, dict) else getattr(book, "year", 0)
        read = getattr(book, "read", None) if not isinstance(book, dict) else book.get("read", False)
        status = "✅ Read" if read else "📖 Unread"
        lines.append(f"{index}. {title} by {author} ({year}) - {status}")
    return "\n".join(lines)


def print_books(books: List[Any]) -> None:
    """Print formatted books (thin wrapper)."""
    print(format_books(books))
