import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.main import app

BOOK = {"title": "Dune", "author": "Frank Herbert", "year": 1965, "genre": "Sci-Fi"}


@pytest.fixture(name="client")
def client_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    def override_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_create_book(client):
    response = client.post("/books", json=BOOK)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Dune"
    assert data["author"] == "Frank Herbert"
    assert data["year"] == 1965
    assert data["genre"] == "Sci-Fi"


def test_create_book_validation_error(client):
    response = client.post("/books", json={**BOOK, "title": ""})
    assert response.status_code == 422


def test_read_all_books(client):
    client.post("/books", json=BOOK)
    client.post("/books", json={**BOOK, "title": "Emma", "author": "Jane Austen", "year": 1815})
    response = client.get("/books")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert [b["title"] for b in data] == ["Dune", "Emma"]
    assert data[1]["author"] == "Jane Austen"


def test_read_one_book(client):
    book_id = client.post("/books", json=BOOK).json()["id"]
    response = client.get(f"/books/{book_id}")
    assert response.status_code == 200
    assert response.json() == {"id": book_id, **BOOK}


def test_read_one_book_not_found(client):
    response = client.get("/books/999")
    assert response.status_code == 404


def test_update_book(client):
    book_id = client.post("/books", json=BOOK).json()["id"]
    response = client.put(f"/books/{book_id}", json={"title": "Dune Messiah", "year": 1969})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Dune Messiah"
    assert data["year"] == 1969
    assert data["author"] == "Frank Herbert"
    assert client.get(f"/books/{book_id}").json()["title"] == "Dune Messiah"


def test_update_book_not_found(client):
    response = client.put("/books/999", json={"title": "Nope"})
    assert response.status_code == 404


def test_delete_book(client):
    book_id = client.post("/books", json=BOOK).json()["id"]
    response = client.delete(f"/books/{book_id}")
    assert response.status_code == 204
    assert client.get(f"/books/{book_id}").status_code == 404
    assert client.get("/books").json() == []


def test_delete_book_not_found(client):
    response = client.delete("/books/999")
    assert response.status_code == 404
