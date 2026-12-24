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
