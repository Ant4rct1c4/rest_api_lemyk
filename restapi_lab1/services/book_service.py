from typing import Optional
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from models.books import Book
from schemas.book import BookCreate, BookResponse, BookStatus, BookPage
from repository import book_repository


async def get_books(
    session: AsyncSession,
    status: Optional[BookStatus] = None,
    author: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: str = "asc",
    limit: int = 10,
    cursor: Optional[UUID] = None
) -> BookPage:

    books = await book_repository.get_all_books(
        session=session,
        status=status,
        author=author,
        sort_by=sort_by,
        sort_order=sort_order,
        limit=limit,
        cursor=cursor
    )

    items = [BookResponse.model_validate(book) for book in books]

    next_cursor = None

    if len(items) == limit and len(items) > 0:
        next_cursor = items[-1].id

    return BookPage(
        items=items,
        next_cursor=next_cursor
    )


async def get_book(
    session: AsyncSession,
    book_id: UUID
) -> Optional[BookResponse]:

    book = await book_repository.get_book_by_id(
        session=session,
        book_id=book_id
    )

    if book is None:
        return None

    return BookResponse.model_validate(book)


async def create_book(
    session: AsyncSession,
    book_data: BookCreate
) -> BookResponse:

    new_book = Book(
        id=str(uuid4()),
        title=book_data.title,
        author=book_data.author,
        description=book_data.description,
        status=book_data.status.value,
        year=book_data.year
    )

    created_book = await book_repository.add_book(
        session=session,
        book=new_book
    )

    return BookResponse.model_validate(created_book)


async def delete_book(
    session: AsyncSession,
    book_id: UUID
) -> None:

    await book_repository.delete_book(
        session=session,
        book_id=book_id
    )