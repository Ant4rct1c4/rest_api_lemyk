import pytest

from main import app
from models.books import books_db


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        books_db.clear()
        yield client
        books_db.clear()


def test_create_book(client):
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

    data = response.get_json()

    assert "id" in data
    assert data["title"] == "Kobzar"
    assert data["author"] == "Taras Shevchenko"
    assert data["status"] == "available"
    assert data["year"] == 1840


def test_get_all_books(client):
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
    assert len(response.get_json()) == 1


def test_get_book_by_id(client):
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

    book_id = create_response.get_json()["id"]

    response = client.get(f"/books/{book_id}")

    assert response.status_code == 200
    assert response.get_json()["id"] == book_id
    assert response.get_json()["title"] == "Book Two"


def test_get_book_by_wrong_id_returns_404(client):
    response = client.get("/books/wrong-id")

    assert response.status_code == 404


def test_delete_book_is_idempotent(client):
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

    book_id = create_response.get_json()["id"]

    first_delete_response = client.delete(f"/books/{book_id}")
    second_delete_response = client.delete(f"/books/{book_id}")

    assert first_delete_response.status_code == 204
    assert second_delete_response.status_code == 204


def test_filter_by_status(client):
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
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["status"] == "available"


def test_filter_by_author(client):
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
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["author"] == "Author Test"


def test_sort_by_year_desc(client):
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
    assert response.get_json()[0]["year"] == 2020
    assert response.get_json()[1]["year"] == 1990


def test_limit_offset_pagination(client):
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
    assert len(response.get_json()) == 2
    assert response.get_json()[0]["title"] == "Book 2"


def test_validation_error(client):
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

    assert response.status_code == 400