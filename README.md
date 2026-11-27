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
