from typing import Optional
from uuid import UUID

from sqlalchemy import select, delete, asc, desc, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.books import Book
from schemas.book import BookStatus


async def get_all_books(
    session: AsyncSession,
    status: Optional[BookStatus] = None,
    author: Optional[str] = None,
    sort_by: Optional[str] = None,
    sort_order: str = "asc",
    limit: int = 10,
    cursor: Optional[UUID] = None
):
    query = select(Book)

    if status is not None:
        query = query.where(Book.status == status.value)

    if author is not None:
        query = query.where(func.lower(Book.author) == author.lower())

    if cursor is not None:
        query = query.where(Book.id > str(cursor))

    if sort_by == "title":
        query = query.order_by(
            desc(Book.title) if sort_order == "desc" else asc(Book.title),
            asc(Book.id)
        )
    elif sort_by == "year":
        query = query.order_by(
            desc(Book.year) if sort_order == "desc" else asc(Book.year),
            asc(Book.id)
        )
    else:
        query = query.order_by(asc(Book.id))

    query = query.limit(limit)

    result = await session.execute(query)

    return result.scalars().all()


async def get_book_by_id(
    session: AsyncSession,
    book_id: UUID
):
    query = select(Book).where(Book.id == str(book_id))

    result = await session.execute(query)

    return result.scalar_one_or_none()


async def add_book(
    session: AsyncSession,
    book: Book
):
    session.add(book)

    await session.commit()
    await session.refresh(book)

    return book


async def delete_book(
    session: AsyncSession,
    book_id: UUID
):
    query = delete(Book).where(Book.id == str(book_id))

    await session.execute(query)
    await session.commit()