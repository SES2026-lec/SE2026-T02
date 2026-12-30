import csv
import os


_CSV_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "books.csv"
)
_FIELDNAMES = [
    "book_id",
    "title",
    "author",
    "publisher",
    "year",
    "isbn",
    "shelf",
    "available",
]


def _book_from_row(row):
    book = dict(row)
    try:
        book["book_id"] = int(book["book_id"])
    except (KeyError, TypeError, ValueError):
        return None
    book["available"] = str(book.get("available", "0")).strip() == "1"
    return book


def _read_books():
    if not os.path.exists(_CSV_PATH):
        return []
    with open(_CSV_PATH, newline="", encoding="utf-8") as csvfile:
        return [
            book
            for row in csv.DictReader(csvfile)
            if (book := _book_from_row(row)) is not None
        ]


def search_books(keyword):
    normalized_keyword = (keyword or "").strip().casefold()
    if not normalized_keyword:
        return []

    matching_books = []
    for book in _read_books():
        if any(
            normalized_keyword in (book.get(field) or "").strip().casefold()
            for field in ("title", "author", "publisher")
        ):
            matching_books.append(
                {
                    "book_id": book["book_id"],
                    "title": book["title"],
                    "author": book["author"],
                    "shelf": book["shelf"],
                    "available": book["available"],
                }
            )
    return matching_books


def get_book(book_id):
    try:
        requested_id = int(book_id)
    except (TypeError, ValueError):
        return None
    return next(
        (book for book in _read_books() if book["book_id"] == requested_id), None
    )


def add_book(title, author, publisher, year, isbn, shelf):
    books = _read_books()
    new_book_id = max((book["book_id"] for book in books), default=0) + 1
    file_exists = os.path.exists(_CSV_PATH)
    with open(_CSV_PATH, "a", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=_FIELDNAMES)
        if not file_exists or os.path.getsize(_CSV_PATH) == 0:
            writer.writeheader()
        writer.writerow(
            {
                "book_id": new_book_id,
                "title": title,
                "author": author,
                "publisher": publisher,
                "year": year,
                "isbn": isbn,
                "shelf": shelf,
                "available": 1,
            }
        )
    return new_book_id