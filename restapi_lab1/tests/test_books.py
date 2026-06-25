import os
from typing import Optional
from uuid import UUID

os.environ["TESTING"] = "1"

from fastapi.testclient import TestClient

from main import app
from repository.book_repository import get_book_repository
from schemas.book import BookStatus


class FakeBookRepository:
    def __init__(self):
        self.books = []

    async def get_all_books(
        self,
        status: Optional[BookStatus] = None,
        author: Optional[str] = None,
        sort_by: Optional[str] = None,
        sort_order: str = "asc",
        limit: int = 10,
        offset: int = 0
    ):
        result = list(self.books)

        if status is not None:
            result = [
                book for book in result
                if book["status"] == status.value
            ]

        if author is not None:
            result = [
                book for book in result
                if book["author"].lower() == author.lower()
            ]

        reverse = sort_order == "desc"

        if sort_by == "title":
            result = sorted(
                result,
                key=lambda book: book["title"].lower(),
                reverse=reverse
            )

        if sort_by == "year":
            result = sorted(
                result,
                key=lambda book: book["year"],
                reverse=reverse
            )

        return result[offset:offset + limit]

    async def get_book_by_id(
        self,
        book_id: UUID
    ):
        for book in self.books:
            if book["id"] == str(book_id):
                return book

        return None

    async def add_book(
        self,
        book: dict
    ):
        self.books.append(book)

        return book

    async def delete_book(
        self,
        book_id: UUID
    ):
        self.books = [
            book for book in self.books
            if book["id"] != str(book_id)
        ]


fake_repository = FakeBookRepository()


def override_get_book_repository():
    return fake_repository


app.dependency_overrides[get_book_repository] = override_get_book_repository


def setup_function():
    fake_repository.books.clear()


client = TestClient(app)


def test_create_book():
    response = client.post(
        "/books",
        json={
            "title": "Kobzar",
            "author": "Taras Shevchenko",
            "description": "Collection of poems",
            "status": "available",
            "year": 1840
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert "id" in data
    assert data["title"] == "Kobzar"
    assert data["author"] == "Taras Shevchenko"
    assert data["status"] == "available"
    assert data["year"] == 1840


def test_get_all_books():
    client.post(
        "/books",
        json={
            "title": "Book One",
            "author": "Author One",
            "description": "Description One",
            "status": "available",
            "year": 2001
        }
    )

    response = client.get("/books")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_book_by_id():
    create_response = client.post(
        "/books",
        json={
            "title": "Book Two",
            "author": "Author Two",
            "description": "Description Two",
            "status": "issued",
            "year": 2002
        }
    )

    book_id = create_response.json()["id"]

    response = client.get(f"/books/{book_id}")

    assert response.status_code == 200
    assert response.json()["id"] == book_id
    assert response.json()["title"] == "Book Two"


def test_get_book_by_wrong_id_returns_404():
    response = client.get("/books/550e8400-e29b-41d4-a716-446655440000")

    assert response.status_code == 404


def test_delete_book_is_idempotent():
    create_response = client.post(
        "/books",
        json={
            "title": "Book To Delete",
            "author": "Some Author",
            "description": "Some Description",
            "status": "available",
            "year": 2020
        }
    )

    book_id = create_response.json()["id"]

    first_delete_response = client.delete(f"/books/{book_id}")
    second_delete_response = client.delete(f"/books/{book_id}")

    assert first_delete_response.status_code == 204
    assert second_delete_response.status_code == 204


def test_filter_by_status():
    client.post(
        "/books",
        json={
            "title": "Available Book",
            "author": "Author A",
            "description": "Description",
            "status": "available",
            "year": 2020
        }
    )

    client.post(
        "/books",
        json={
            "title": "Issued Book",
            "author": "Author B",
            "description": "Description",
            "status": "issued",
            "year": 2021
        }
    )

    response = client.get("/books?status=available")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "available"


def test_filter_by_author():
    client.post(
        "/books",
        json={
            "title": "Book A",
            "author": "Author Test",
            "description": "Description",
            "status": "available",
            "year": 2020
        }
    )

    client.post(
        "/books",
        json={
            "title": "Book B",
            "author": "Another Author",
            "description": "Description",
            "status": "available",
            "year": 2021
        }
    )

    response = client.get("/books?author=Author Test")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["author"] == "Author Test"


def test_sort_by_year_desc():
    client.post(
        "/books",
        json={
            "title": "Old Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "year": 1990
        }
    )

    client.post(
        "/books",
        json={
            "title": "New Book",
            "author": "Author",
            "description": "Description",
            "status": "available",
            "year": 2020
        }
    )

    response = client.get("/books?sort_by=year&sort_order=desc")

    assert response.status_code == 200
    assert response.json()[0]["year"] == 2020
    assert response.json()[1]["year"] == 1990


def test_limit_offset_pagination():
    for i in range(5):
        client.post(
            "/books",
            json={
                "title": f"Book {i}",
                "author": "Pagination Author",
                "description": "Description",
                "status": "available",
                "year": 2000 + i
            }
        )

    response = client.get("/books?limit=2&offset=2")

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["title"] == "Book 2"


def test_validation_error():
    response = client.post(
        "/books",
        json={
            "title": "",
            "author": "",
            "description": "",
            "status": "wrong_status",
            "year": 50
        }
    )

    assert response.status_code == 422