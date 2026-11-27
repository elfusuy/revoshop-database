CREATE TABLE users (
	user_id        SERIAL PRIMARY KEY,                    -- ID unik, naik otomatis
	full_name      VARCHAR(100) NOT NULL,                 -- nama lengkap, wajib diisi
	email          VARCHAR(150) NOT NULL UNIQUE,          -- wajib diisi dan tidak boleh kembar
	password_hash  VARCHAR(255) NOT NULL,                 -- password yang sudah diacak, wajib diisi
	phone_number   VARCHAR(20),                           -- boleh kosong
	created_at     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP  -- waktu otomatis saat akun dibuat
);


CREATE TABLE categories (
	category_id    SERIAL PRIMARY KEY,           -- ID unik kategori, naik otomatis (pola <nama>_id)
	category_name  VARCHAR(100) NOT NULL UNIQUE, -- nama kategori: wajib diisi, tidak boleh kembar
	description    TEXT                          -- keterangan, teks bebas, boleh kosong
);

CREATE TABLE products (
	product_id      SERIAL PRIMARY KEY,                                  -- ID unik produk, naik otomatis
	category_id     INT NOT NULL REFERENCES categories (category_id),    -- FK: menunjuk ke kategori
	product_name    VARCHAR(150) NOT NULL,                               -- nama produk, wajib diisi
	description     TEXT,                                                -- deskripsi, boleh kosong
	price           NUMERIC(12, 2) NOT NULL CHECK (price >= 0),          -- harga, tidak boleh negatif
	stock_quantity  INT NOT NULL DEFAULT 0 CHECK (stock_quantity >= 0),  -- stok, default 0, tidak boleh minus
	created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP         -- waktu produk dibuat
);


CREATE TABLE orders (
	order_id          SERIAL PRIMARY KEY,                        -- ID unik pesanan, naik otomatis
	user_id           INT NOT NULL REFERENCES users (user_id),   -- FK: pesanan ini milik user siapa
	order_date        TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,  -- waktu pesanan dibuat
	status            VARCHAR(20) NOT NULL DEFAULT 'pending'
	                  CHECK (status IN ('pending', 'paid', 'shipped', 'completed', 'cancelled')),  -- hanya boleh salah satu dari 5 pilihan ini
	shipping_address  TEXT NOT NULL,                             -- alamat kirim, wajib diisi
	total_amount      NUMERIC(12, 2) NOT NULL DEFAULT 0 CHECK (total_amount >= 0)  -- total harga, tidak boleh negatif
);

CREATE TABLE order_items (
	order_item_id  SERIAL PRIMARY KEY,                                         -- ID unik tiap baris item
	order_id       INT NOT NULL REFERENCES orders (order_id) ON DELETE CASCADE, -- FK: item ini milik order mana
	product_id     INT NOT NULL REFERENCES products (product_id),               -- FK: produk apa yang dibeli
	quantity       INT NOT NULL CHECK (quantity > 0),                           -- jumlah dibeli, minimal 1
	unit_price     NUMERIC(12, 2) NOT NULL CHECK (unit_price >= 0),             -- harga satuan saat dibeli
	UNIQUE (order_id, product_id)                                               -- satu produk cuma boleh sekali per order
);