from typing import List, Optional, Literal
from uuid import UUID

from fastapi import APIRouter, HTTPException, status, Response, Query

from schemas.book import BookCreate, BookResponse, BookStatus
from services import book_service


router = APIRouter(
    prefix="/books",
    tags=["Books"]
)


@router.get(
    "",
    response_model=List[BookResponse],
    status_code=status.HTTP_200_OK
)
async def get_books(
    status_filter: Optional[BookStatus] = Query(default=None, alias="status"),
    author: Optional[str] = None,
    sort_by: Optional[Literal["title", "year"]] = None,
    sort_order: Literal["asc", "desc"] = "asc"
):
    return await book_service.get_books(
        status=status_filter,
        author=author,
        sort_by=sort_by,
        sort_order=sort_order
    )


@router.get(
    "/{book_id}",
    response_model=BookResponse,
    status_code=status.HTTP_200_OK
)
async def get_book_by_id(book_id: UUID):
    book = await book_service.get_book(book_id)

    if book is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    return book


@router.post(
    "",
    response_model=BookResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_book(book: BookCreate):
    return await book_service.create_book(book)


@router.delete(
    "/{book_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
async def delete_book(book_id: UUID):
    await book_service.delete_book(book_id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)