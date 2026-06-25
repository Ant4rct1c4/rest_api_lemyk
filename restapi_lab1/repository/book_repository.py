from typing import List, Dict, Any, Optional
from uuid import UUID

from models.books import books_db


async def get_all_books() -> List[Dict[str, Any]]:
    return books_db


async def get_book_by_id(book_id: UUID) -> Optional[Dict[str, Any]]:
    for book in books_db:
        if book["id"] == book_id:
            return book
    return None


async def add_book(book: Dict[str, Any]) -> Dict[str, Any]:
    books_db.append(book)
    return book


async def delete_book(book_id: UUID) -> None:
    global books_db

    books_db[:] = [book for book in books_db if book["id"] != book_id]