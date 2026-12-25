# RevoShop Database

Database design for RevoShop, a small online store. Built with PostgreSQL.
Project 1 - Module 1 (Backend) - Checkpoint 1.

## Tables

| Table | What it stores |
|-------|----------------|
| `users` | customer accounts |
| `categories` | product categories |
| `products` | items for sale, each linked to one category |
| `orders` | orders placed by a user |
| `order_items` | junction table between `orders` and `products` (many-to-many) |

ERD: see [`docs/erd.png`](docs/erd.png)

![ERD](docs/erd.png)

## Folder structure

```
revoshop-database/
├── sql/
│   ├── schema.sql    # create tables
│   ├── seed.sql      # sample data
│   └── queries.sql   # example queries
├── docs/
│   ├── erd.png
│   └── erd.dot
├── .gitignore
└── README.md
```

## How to set up locally

You need PostgreSQL and pgAdmin installed.

1. Install PostgreSQL and set a password for the `postgres` user during installation.
2. Open pgAdmin, connect to your server, then right-click **Databases** > **Create** > **Database...**
   and name it `revoshop_db`.
3. Right-click `revoshop_db` > **Query Tool**, then open and run the files in this order:
   1. `sql/schema.sql`
   2. `sql/seed.sql`
   3. `sql/queries.sql`

Or using the terminal:

```bash
psql -U postgres -c "CREATE DATABASE revoshop_db;"
psql -U postgres -d revoshop_db -f sql/schema.sql
psql -U postgres -d revoshop_db -f sql/seed.sql
psql -U postgres -d revoshop_db -f sql/queries.sql
```

Check that it worked:

```sql
SELECT COUNT(*) FROM users;        -- 8
SELECT COUNT(*) FROM products;     -- 15
SELECT COUNT(*) FROM order_items;  -- 21
```

## Notes

- Run `schema.sql` before `seed.sql`, because of the foreign keys.
- No `role` column in `users` yet. It will be added in Checkpoint 2 as a migration.
- `order_items.unit_price` keeps the price at the time of purchase, so old orders stay correct even if the product price changes later.

---

# Checkpoint 2 - Flask & SQLAlchemy layer

The Flask app is built on top of the Checkpoint 1 database. Tables are now created by
**Flask-Migrate** instead of `sql/schema.sql` (the models mirror that schema).

## Project structure

```
app/
├── __init__.py        # create_app()
├── extensions.py      # db (SQLAlchemy) and migrate (Flask-Migrate)
├── models/            # User, Category, Product, Order (+ order_items table)
└── routes/            # products.py (hardcoded), users.py (register, get user)
config.py              # SQLALCHEMY_DATABASE_URI (read from .env)
migrations/            # Flask-Migrate history
scripts/               # show_many_to_many.py
run.py                 # entry point
```

## Run it locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                # then put your PostgreSQL password in .env

# start from an empty database (tables now come from migrations)
psql -U postgres -h localhost -c "CREATE DATABASE revoshop_db;"

flask --app run db upgrade                                       # creates the tables
psql -U postgres -h localhost -d revoshop_db -f sql/seed.sql     # same seed data as Checkpoint 1
python run.py                                                    # http://127.0.0.1:5001
```

## Endpoints

| Method | Path | What it does |
|--------|------|--------------|
| GET | `/products` | hardcoded product list (`jsonify`) |
| GET | `/products/<id>` | one hardcoded product, 404 if missing |
| POST | `/register` | create a user (JSON: `username`, `email`, `password`, optional `phone_number`) |
| GET | `/users/<id>` | get a user, 404 if missing |

`username` is stored in the `full_name` column (kept from Checkpoint 1). `password_hash` is never returned.

## Migrations

1. `create initial tables` - users, categories, products, orders, order_items
2. `add role column to users` - default `customer`, so existing rows are kept

## Many-to-many

`order_items` is defined with `db.Table()` and links `orders` and `products`
(`UNIQUE (order_id, product_id)`, extra columns `quantity` and `unit_price`).
`python -m scripts.show_many_to_many` prints the result; the output is saved in
`docs/many_to_many_evidence.txt`.

## Evidence

Screenshots are in `docs/screenshots/`.

Postman:

| File | Request | Result |
|------|---------|--------|
| `01-get-products-200.png` | `GET /products` | 200, 3 products |
| `02-get-product-2-200.png` | `GET /products/2` | 200, one product |
| `03-get-product-99-404.png` | `GET /products/99` | 404, `Product not found` |
| `04-post-register-201.png` | `POST /register` | 201, user created, no password in response |
| `05-post-register-409.png` | `POST /register` (same email) | 409, `Email sudah terdaftar` |
| `06-get-user-1-200.png` | `GET /users/1` | 200, includes `role: customer` |

pgAdmin:

| File | What it shows |
|------|---------------|
| `07-pgadmin-tables.png` | 6 tables in `revoshop_db` (public schema) |
| `08-pgadmin-users-columns.png` | `users` columns, including `role` |

---

# Checkpoint 3 - Full CRUD, validation and tests

RevoShop now has a complete REST API on top of the Checkpoint 2 models: CRUD for products,
categories and orders, register and login, input validation, error handling, automated tests
and a load test.

## What's new

- CRUD for products, categories and orders.
- Orders use `order_items` (many-to-many). Stock goes down when an order is created and comes back if the order is cancelled or deleted.
- Input is validated. Database writes use try/except with a rollback, and errors come back as JSON with a clear status code (400, 401, 403, 404, 409).
- Delete guard: a product in an active order (pending, paid, shipped) cannot be deleted, and a category that still has products cannot be deleted. Both return 409.
- Register and login (`POST /auth/login`). Passwords are hashed.
- `DATABASE_URL`, `SECRET_KEY` and `DEBUG` live in `.env`, which is not committed. `.env.example` shows the keys.
- 17 pytest tests for all Category endpoints, and a Locust load test (50 to 200 users).

Built with Flask, Flask-SQLAlchemy, Flask-Migrate, PostgreSQL, pytest and Locust. I used Postman and pgAdmin to check the results.

## Endpoints

| Method | Path | What it does |
|--------|------|--------------|
| GET | `/products` | list products |
| GET | `/products/<id>` | one product, 404 if missing |
| POST | `/products` | create a product (validated) |
| PUT | `/products/<id>` | update a product |
| DELETE | `/products/<id>` | delete a product, 409 if it is in an active order |
| GET | `/categories` | list categories |
| GET | `/categories/<id>` | one category, includes its products |
| POST | `/categories` | create a category, 409 if the name exists |
| PUT | `/categories/<id>` | update a category |
| DELETE | `/categories/<id>` | delete a category, 409 if it still has products |
| POST | `/register` or `/users` | create a user |
| GET | `/users/<id>` | get a user |
| POST | `/auth/login` | log in with email and password |
| POST | `/orders` | create an order (`user_id`, `shipping_address`, `items`) |
| GET | `/orders?user_id=` | list the orders of a user |
| GET | `/orders/<id>?user_id=` | one order with its items |
| PUT | `/orders/<id>` | change `status` and/or `shipping_address` |
| DELETE | `/orders/<id>?user_id=` | delete a pending or cancelled order |

For this project the "logged-in user" is simplified: the client sends `user_id`
(in the JSON body, or as `?user_id=` for GET and DELETE). There are no tokens yet.

## Run it locally

```bash
git clone https://github.com/elfusuy/revoshop-database.git
cd revoshop-database
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env     # then edit .env: set your PostgreSQL password and a random SECRET_KEY

psql -U postgres -h localhost -c "CREATE DATABASE revoshop_db;"
flask --app run db upgrade                                       # create the tables
psql -U postgres -h localhost -d revoshop_db -f sql/seed.sql     # sample data
python run.py                                                    # http://127.0.0.1:5001
```

## Run the tests

```bash
pytest -v
```

The tests use an in-memory SQLite database, so they do not need PostgreSQL.

## Load test (50 to 200 users)

Start the app (`python run.py`), then in another terminal:

```bash
locust -f loadtest/locustfile.py --headless --host http://127.0.0.1:5001 --csv loadtest/hasil
```

The script only reads data (GET). It runs 50 users for 30 seconds, ramps up to 200 users,
and holds 200 users until 120 seconds. Result of my run: 13,835 requests, 0 failures,
about 115 requests per second, average response time about 5 ms. Raw numbers are in
`loadtest/hasil_stats.csv`.

## What changed since Checkpoint 2

- Products, categories and orders are now stored in PostgreSQL (before: hardcoded products).
- Full CRUD with validation, error handling and the delete guard.
- New: categories CRUD, orders CRUD with `order_items`, `POST /auth/login`.
- `SECRET_KEY` and `DEBUG` moved to `.env`.
- New: pytest suite for categories and a Locust load test.

## Evidence (Checkpoint 3)

Postman:

| File | Request | Result |
|------|---------|--------|
| `09-post-products-201.png` | `POST /products` | 201, product created |
| `10-put-products-200.png` | `PUT /products/16` | 200, product updated |
| `11-delete-products-409.png` | `DELETE /products/1` | 409, product is in an active order |
| `12-delete-products-200.png` | `DELETE /products/16` | 200, product deleted |
| `13-post-auth-login-200.png` | `POST /auth/login` | 200, login ok |
| `14-post-auth-login-401.png` | `POST /auth/login` (wrong password) | 401 |
| `15-post-orders-201.png` | `POST /orders` | 201, order created |
| `16-post-orders-201-total.png` | `POST /orders` | 201, `total_amount` calculated |
| `17-get-orders-200.png` | `GET /orders/11?user_id=1` | 200, order with items |
| `18-put-orders-200.png` | `PUT /orders/11` | 200, status `cancelled`, stock restored |
| `19-delete-orders-200.png` | `DELETE /orders/11?user_id=1` | 200, order deleted |

Tests:

| File | What it shows |
|------|---------------|
| `20-pytest-categories-passed.png` | `pytest -v`: 17 category tests passed |
| `21-locust-load-test.png` | Locust: 13,835 requests, 0 failures, 200 users at peak |

pgAdmin:

| File | What it shows |
|------|---------------|
| `22-pgadmin-orders-join.png` | `orders` JOIN `users` JOIN `order_items` JOIN `products`: rows 1 to 11 of 21, the many-to-many link in action |
| `23-pgadmin-orders-join-2.png` | same query, rows 11 to 21 of 21 (`Total rows: 21`) |

## What I learned

- **Keep secrets out of the code.** At first I pasted the real `SECRET_KEY` into the wrong file. I fixed it, made a new key, and now `config.py` only reads the name from `.env`.
- **Protect data that is still in use.** A product that is inside an active order must not disappear, so the API answers 409 instead of deleting it.
- **Test without touching real data.** The pytest tests use an in-memory SQLite database, so PostgreSQL is never changed.
- **Let the test finish.** My first Locust run was stopped early and only reached 50 users. I ran it again for the full 120 seconds to reach 200.
- **Order matters for stock.** Creating, cancelling and deleting an order all change the stock, so I tested each one in Postman.
