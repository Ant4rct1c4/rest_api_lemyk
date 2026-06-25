import os
import asyncio

os.environ["TESTING"] = "1"

from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from database import Base, get_session


TEST_DATABASE_URL = "sqlite+aiosqlite://"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = async_sessionmaker(
    test_engine,
    expire_on_commit=False
)


async def override_get_session():
    async with TestingSessionLocal() as session:
        yield session


app.dependency_overrides[get_session] = override_get_session


def reset_database():
    async def _reset():
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)

    asyncio.run(_reset())


def setup_function():
    reset_database()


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

    data = response.json()

    assert "items" in data
    assert "next_cursor" in data
    assert len(data["items"]) == 1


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

    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["status"] == "available"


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

    data = response.json()

    assert len(data["items"]) == 1
    assert data["items"][0]["author"] == "Author Test"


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

    data = response.json()

    assert data["items"][0]["year"] == 2020
    assert data["items"][1]["year"] == 1990


def test_cursor_pagination():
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

    first_response = client.get("/books?limit=2")

    assert first_response.status_code == 200

    first_data = first_response.json()

    assert len(first_data["items"]) == 2
    assert first_data["next_cursor"] is not None

    cursor = first_data["next_cursor"]

    second_response = client.get(f"/books?limit=2&cursor={cursor}")

    assert second_response.status_code == 200

    second_data = second_response.json()

    assert len(second_data["items"]) == 2

    first_page_ids = [book["id"] for book in first_data["items"]]
    second_page_ids = [book["id"] for book in second_data["items"]]

    assert first_page_ids != second_page_ids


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