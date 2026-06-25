from typing import Optional, List
from uuid import UUID, uuid4

from repository.book_repository import MongoBookRepository
from schemas.book import BookCreate, BookResponse, BookStatus


async def get_books(
    repository: MongoBookRepository,
    status: Optional[BookStatus] = None,
    author: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: str = "asc",
    limit: int = 10,
    offset: int = 0
) -> List[BookResponse]:

    books = await repository.get_all_books(
        status=status,
        author=author,
        sort_by=sort_by,
        sort_order=sort_order,
        limit=limit,
        offset=offset
    )

    return [BookResponse(**book) for book in books]


async def get_book(
    repository: MongoBookRepository,
    book_id: UUID
) -> Optional[BookResponse]:

    book = await repository.get_book_by_id(book_id)

    if book is None:
        return None

    return BookResponse(**book)


async def create_book(
    repository: MongoBookRepository,
    book_data: BookCreate
) -> BookResponse:

    new_book = {
        "id": str(uuid4()),
        "title": book_data.title,
        "author": book_data.author,
        "description": book_data.description,
        "status": book_data.status.value,
        "year": book_data.year
    }

    created_book = await repository.add_book(new_book)

    return BookResponse(**created_book)


async def delete_book(
    repository: MongoBookRepository,
    book_id: UUID
) -> None:

    await repository.delete_book(book_id)