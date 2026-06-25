import re
from typing import Optional
from uuid import UUID

from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from database import get_database
from schemas.book import BookStatus


class MongoBookRepository:
    def __init__(self, database: AsyncIOMotorDatabase):
        self.collection = database["books"]

    @staticmethod
    def _prepare_book(document: dict | None):
        if document is None:
            return None

        document.pop("_id", None)

        return document

    async def get_all_books(
        self,
        status: Optional[BookStatus] = None,
        author: Optional[str] = None,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
        limit: int = 10,
        offset: int = 0
    ):
        query = {}

        if status is not None:
            query["status"] = status.value

        if author is not None:
            query["author"] = {
                "$regex": f"^{re.escape(author)}$",
                "$options": "i"
            }

        sort_field = "id"

        if sort_by == "title":
            sort_field = "title"

        if sort_by == "year":
            sort_field = "year"

        sort_direction = -1 if sort_order == "desc" else 1

        cursor = (
            self.collection
            .find(query)
            .sort(sort_field, sort_direction)
            .skip(offset)
            .limit(limit)
        )

        documents = await cursor.to_list(length=limit)

        return [self._prepare_book(document) for document in documents]

    async def get_book_by_id(
        self,
        book_id: UUID
    ):
        document = await self.collection.find_one(
            {"id": str(book_id)}
        )

        return self._prepare_book(document)

    async def add_book(
        self,
        book: dict
    ):
        await self.collection.insert_one(book)

        return book

    async def delete_book(
        self,
        book_id: UUID
    ):
        await self.collection.delete_one(
            {"id": str(book_id)}
        )


def get_book_repository(
    database: AsyncIOMotorDatabase = Depends(get_database)
) -> MongoBookRepository:
    return MongoBookRepository(database)