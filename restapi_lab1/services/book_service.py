from typing import List, Dict, Any, Optional
from uuid import uuid4

from repository import book_repository


def get_books(
    status: Optional[str] = None,
    author: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: str = "asc",
    limit: int = 10,
    offset: int = 0
) -> List[Dict[str, Any]]:

    books = book_repository.get_all_books()

    if status is not None:
        books = [
            book for book in books
            if book["status"] == status
        ]

    if author is not None:
        books = [
            book for book in books
            if book["author"].lower() == author.lower()
        ]

    reverse = sort_order == "desc"

    if sort_by == "title":
        books = sorted(
            books,
            key=lambda book: book["title"].lower(),
            reverse=reverse
        )

    if sort_by == "year":
        books = sorted(
            books,
            key=lambda book: book["year"],
            reverse=reverse
        )

    return books[offset:offset + limit]


def get_book(book_id: str) -> Optional[Dict[str, Any]]:
    return book_repository.get_book_by_id(book_id)


def create_book(book_data: Dict[str, Any]) -> Dict[str, Any]:
    new_book = {
        "id": str(uuid4()),
        "title": book_data["title"],
        "author": book_data["author"],
        "description": book_data["description"],
        "status": book_data["status"],
        "year": book_data["year"]
    }

    return book_repository.add_book(new_book)


def delete_book(book_id: str) -> None:
    book_repository.delete_book(book_id)