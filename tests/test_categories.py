from app.extensions import db
from app.models import Category, Product


def make_category(name="Elektronik", description="Barang elektronik"):
    category = Category(category_name=name, description=description)
    db.session.add(category)
    db.session.commit()
    return category


def make_product(category_id, name="Mouse"):
    product = Product(
        product_name=name,
        description="tes",
        price=10000,
        stock_quantity=5,
        category_id=category_id,
    )
    db.session.add(product)
    db.session.commit()
    return product


# ---------- READ (daftar) ----------
def test_list_categories_empty(client):
    res = client.get("/categories")
    assert res.status_code == 200
    assert res.get_json() == []


def test_list_categories_returns_all(client):
    make_category("Elektronik")
    make_category("Buku")
    res = client.get("/categories")
    assert res.status_code == 200
    names = {c["category_name"] for c in res.get_json()}
    assert names == {"Elektronik", "Buku"}


# ---------- READ (satu) ----------
def test_get_category_includes_products(client):
    category = make_category()
    make_product(category.category_id, "Mouse")
    res = client.get(f"/categories/{category.category_id}")
    assert res.status_code == 200
    data = res.get_json()
    assert data["category_name"] == "Elektronik"
    assert [p["product_name"] for p in data["products"]] == ["Mouse"]


def test_get_category_not_found(client):
    res = client.get("/categories/999")
    assert res.status_code == 404
    assert res.get_json()["error"] == "Category not found"


# ---------- CREATE ----------
def test_create_category_success(client):
    res = client.post(
        "/categories", json={"category_name": "Alat Tulis", "description": "ATK"}
    )
    assert res.status_code == 201
    assert res.get_json()["category"]["category_name"] == "Alat Tulis"


def test_create_category_missing_name(client):
    res = client.post("/categories", json={"description": "tanpa nama"})
    assert res.status_code == 400


def test_create_category_blank_name(client):
    res = client.post("/categories", json={"category_name": "   "})
    assert res.status_code == 400


def test_create_category_name_too_long(client):
    res = client.post("/categories", json={"category_name": "x" * 101})
    assert res.status_code == 400


def test_create_category_duplicate_name(client):
    make_category("Elektronik")
    res = client.post("/categories", json={"category_name": "Elektronik"})
    assert res.status_code == 409


def test_create_category_not_json(client):
    res = client.post("/categories", data="bukan json")
    assert res.status_code == 400


# ---------- UPDATE ----------
def test_update_category_success(client):
    category = make_category()
    res = client.put(
        f"/categories/{category.category_id}",
        json={"category_name": "Gadget"},
    )
    assert res.status_code == 200
    body = res.get_json()["category"]
    assert body["category_name"] == "Gadget"
    assert body["description"] == "Barang elektronik"  # tidak dikirim, tetap


def test_update_category_not_found(client):
    res = client.put("/categories/999", json={"category_name": "Apa"})
    assert res.status_code == 404


def test_update_category_duplicate_name(client):
    make_category("Elektronik")
    other = make_category("Buku")
    res = client.put(
        f"/categories/{other.category_id}", json={"category_name": "Elektronik"}
    )
    assert res.status_code == 409


def test_update_category_invalid_name(client):
    category = make_category()
    res = client.put(f"/categories/{category.category_id}", json={"category_name": ""})
    assert res.status_code == 400


# ---------- DELETE ----------
def test_delete_category_success(client):
    category = make_category()
    res = client.delete(f"/categories/{category.category_id}")
    assert res.status_code == 200
    assert client.get(f"/categories/{category.category_id}").status_code == 404


def test_delete_category_not_found(client):
    res = client.delete("/categories/999")
    assert res.status_code == 404


def test_delete_category_with_products_blocked(client):
    category = make_category()
    make_product(category.category_id)
    res = client.delete(f"/categories/{category.category_id}")
    assert res.status_code == 409
    assert "masih memiliki produk" in res.get_json()["error"]
    assert client.get(f"/categories/{category.category_id}").status_code == 200
