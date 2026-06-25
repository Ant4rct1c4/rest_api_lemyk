from typing import List, Optional
from uuid import UUID, uuid4

from schemas.book import BookCreate, BookResponse, BookStatus
from repository import book_repository


async def get_books(
    status: Optional[BookStatus] = None,
    author: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: str = "asc"
) -> List[BookResponse]:

    books = await book_repository.get_all_books()

    if status is not None:
        books = [book for book in books if book["status"] == status]

    if author is not None:
        books = [
            book for book in books
            if book["author"].lower() == author.lower()
        ]

    if sort_by == "title":
        books = sorted(
            books,
            key=lambda book: book["title"].lower(),
            reverse=sort_order == "desc"
        )

    if sort_by == "year":
        books = sorted(
            books,
            key=lambda book: book["year"],
            reverse=sort_order == "desc"
        )

    return [BookResponse(**book) for book in books]


async def get_book(book_id: UUID) -> Optional[BookResponse]:
    book = await book_repository.get_book_by_id(book_id)

    if book is None:
        return None

    return BookResponse(**book)


async def create_book(book_data: BookCreate) -> BookResponse:
    new_book = {
        "id": uuid4(),
        "title": book_data.title,
        "author": book_data.author,
        "description": book_data.description,
        "status": book_data.status,
        "year": book_data.year
    }

    created_book = await book_repository.add_book(new_book)

    return BookResponse(**created_book)


async def delete_book(book_id: UUID) -> None:
    await book_repository.delete_book(book_id)