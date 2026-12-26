import pytest

from app import db
from app.models import Category, Product


def test_get_categories_empty(client):
    response = client.get("/categories")
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_all_categories(client, app):
    with app.app_context():
        db.session.add_all([Category(name="Books"), Category(name="Home")])
        db.session.commit()
    response = client.get("/categories")
    assert response.status_code == 200
    assert [row["name"] for row in response.get_json()] == ["Books", "Home"]


def test_get_category_by_id_includes_products(client, app):
    with app.app_context():
        row = Category(name="Books")
        db.session.add(row)
        db.session.commit()
        category_id = row.category_id
    response = client.get(f"/categories/{category_id}")
    assert response.status_code == 200
    assert response.get_json()["name"] == "Books"
    assert response.get_json()["products"] == []


def test_get_missing_category_returns_404(client):
    response = client.get("/categories/98765")
    assert response.status_code == 404
    assert "error" in response.get_json()


def test_create_category(client):
    response = client.post("/categories", json={"name": "Sports", "description": "Gear"})
    assert response.status_code == 201
    assert response.get_json()["name"] == "Sports"
    assert response.get_json()["id"] is not None


@pytest.mark.parametrize("payload", [{}, {"name": "  "}, {"name": 9}, None])
def test_create_category_rejects_invalid_payload(client, payload):
    response = client.post("/categories", json=payload)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_duplicate_category_returns_409(client):
    client.post("/categories", json={"name": "Books"})
    response = client.post("/categories", json={"name": "Books"})
    assert response.status_code == 409
    assert "error" in response.get_json()


def test_update_category(client):
    created = client.post("/categories", json={"name": "Old"}).get_json()
    response = client.put(f"/categories/{created['id']}", json={"name": "New", "description": "Updated"})
    assert response.status_code == 200
    assert response.get_json()["name"] == "New"
    assert response.get_json()["description"] == "Updated"


def test_update_category_errors(client):
    missing = client.put("/categories/98765", json={"name": "X"})
    created = client.post("/categories", json={"name": "Old"}).get_json()
    invalid = client.put(f"/categories/{created['id']}", json={"name": " "})
    empty = client.put(f"/categories/{created['id']}", json={})
    assert missing.status_code == 404
    assert invalid.status_code == 400
    assert empty.status_code == 400


def test_update_category_rejects_empty_name(client):
    created = client.post("/categories", json={"name": "Old"}).get_json()
    response = client.put(f"/categories/{created['id']}", json={"name": " "})
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_delete_category(client):
    created = client.post("/categories", json={"name": "Temporary"}).get_json()
    response = client.delete(f"/categories/{created['id']}")
    assert response.status_code == 204
    assert client.get(f"/categories/{created['id']}").status_code == 404


def test_delete_category_errors(client, app):
    missing = client.delete("/categories/98765")
    category = client.post("/categories", json={"name": "In use"}).get_json()
    with app.app_context():
        db.session.add(Product(category_id=category["id"], sku="TEST-1", name="Test", price=1))
        db.session.add(Category(name="Other"))
        db.session.commit()
    duplicate = client.post("/categories", json={"name": "Other"})
    in_use = client.delete(f"/categories/{category['id']}")
    assert missing.status_code == 404
    assert duplicate.status_code == 409
    assert in_use.status_code == 409

