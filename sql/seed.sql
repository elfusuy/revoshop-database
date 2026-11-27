-- 1) users
INSERT INTO users (full_name, email, password_hash, phone_number, created_at) VALUES
('Rina Wulandari',  'rina.wulandari@example.com',  '$2b$12$k3Jx0QnYh1aU9sT4eVxQ7uF2mZpL8dR1cW6yB5nHqA0oXtGvIeSjK', '081234567801', '2026-09-12 09:15:00'),
('Budi Santoso',    'budi.santoso@example.com',    '$2b$12$p8LmQ2wZx7cV5bN1aS4dFeH9jK3tYuI6oR0gTqWzXeCvBnMaLkPoU', '081298765402', '2026-09-14 14:30:00'),
('Siti Nurhaliza',  'siti.nurhaliza@example.com',  '$2b$12$q1WeR4tYu7iO0pAs3dFgHjK6lZxCvB9nM2qWeRtYuIoPaSdFgHjKl', '085711223303', '2026-09-20 11:05:00'),
('Agus Pratama',    'agus.pratama@example.com',    '$2b$12$z9XcV6bNm3aSd0fGhJ5kLqWe8rTyUiO2pAs7dFgHjK1lZxCvBnMqW', '082133445504', '2026-09-25 16:45:00'),
('Dewi Anggraini',  'dewi.anggraini@example.com',  '$2b$12$a5SdF8gHj2kLqW1eRtY4uIoP7zXcVbN0mAs3dFgHjK9lQwErTyUiO', '087855667705', '2026-10-01 08:20:00'),
('Fajar Nugroho',   'fajar.nugroho@example.com',   '$2b$12$m2NbV5cXz8aSd1fGhJ4kLqWe7rTyUiO0pAs9dFgHjK3lZxCvBnMqR', '081377889906', '2026-10-05 19:10:00'),
('Maya Putri',      'maya.putri@example.com',      '$2b$12$t7YuI0oPa3sDfGhJ6kLzXcVbN9mQwErT2yUiOpAs5dFgHjK1lZxCv', '089600112207', '2026-10-10 13:40:00'),
('Rizky Ramadhan',  'rizky.ramadhan@example.com',  '$2b$12$h4JkL7zXc0vBnM3qWeRtY6uIoP9aSdFg2HjKlZxCvBnMqWeRtYuI1', NULL,           '2026-10-18 21:00:00');

-- 2) categories
INSERT INTO categories (category_name, description) VALUES
('Elektronik',         'Gadget dan aksesoris elektronik sehari-hari'),
('Fashion Pria',       'Pakaian dan aksesoris untuk pria'),
('Fashion Wanita',     'Pakaian dan aksesoris untuk wanita'),
('Peralatan Rumah',    'Perlengkapan dapur dan kebutuhan rumah'),
('Olahraga',           'Perlengkapan olahraga dan hidup sehat'),
('Buku & Alat Tulis',  'Buku catatan, alat tulis, dan perlengkapan kantor');

-- 3) products (category_id: 1 Elektronik, 2 Fashion Pria, 3 Fashion Wanita, 4 Rumah, 5 Olahraga, 6 Buku)
INSERT INTO products (category_id, product_name, description, price, stock_quantity) VALUES
(1, 'Earbuds Bluetooth TWS',        'Earbuds nirkabel dengan charging case, baterai hingga 20 jam', 185000, 120),
(1, 'Power Bank 10000mAh',          'Power bank slim dengan dua port USB',                           165000,  80),
(1, 'Keyboard Mechanical 87 Key',   'Keyboard mechanical switch blue dengan lampu RGB',              450000,  35),
(2, 'Kaos Polos Cotton Combed 30s', 'Kaos polos bahan adem, tersedia banyak warna',                   75000, 200),
(2, 'Kemeja Flanel Kotak',          'Kemeja flanel lengan panjang motif kotak',                      189000,  60),
(2, 'Hoodie Fleece Unisex',         'Hoodie tebal dengan kantong depan',                             225000,  45),
(3, 'Blouse Linen Lengan Panjang',  'Blouse santai bahan linen, nyaman dipakai harian',              159000,  50),
(3, 'Rok Plisket Panjang',          'Rok plisket model panjang, karet di pinggang',                  129000,  70),
(3, 'Tote Bag Kanvas',              'Tas kanvas tebal dengan resleting',                              89000, 100),
(4, 'Panci Set Anti Lengket 5 pcs', 'Satu set panci dan wajan anti lengket',                         275000,  25),
(4, 'Lampu Meja LED',               'Lampu belajar LED dengan 3 tingkat cahaya',                      95000,  90),
(5, 'Botol Minum Stainless 750ml',  'Botol minum tahan panas dan dingin',                            110000, 150),
(5, 'Matras Yoga 6mm',              'Matras yoga anti slip dengan tas',                              135000,  40),
(6, 'Buku Catatan Hardcover A5',    'Buku catatan 200 halaman, kertas 80 gsm',                        55000, 180),
(6, 'Pulpen Gel Set 12 pcs',        'Pulpen gel tinta hitam 0.5mm isi 12',                            38000, 250);

-- 4) orders
INSERT INTO orders (user_id, order_date, status, shipping_address, total_amount) VALUES
(1, '2026-10-03 10:20:00', 'completed', 'Jl. Dipatiukur No. 45, Bandung, Jawa Barat',        335000),
(2, '2026-10-05 15:45:00', 'completed', 'Jl. Kebon Jeruk Raya No. 12, Jakarta Barat',         545000),
(3, '2026-10-09 09:10:00', 'completed', 'Jl. Malioboro No. 88, Yogyakarta',                   377000),
(1, '2026-10-15 20:30:00', 'shipped',   'Jl. Dipatiukur No. 45, Bandung, Jawa Barat',         355000),
(4, '2026-10-20 13:05:00', 'paid',      'Jl. Darmo Permai III No. 7, Surabaya, Jawa Timur',   350000),
(5, '2026-10-22 18:15:00', 'pending',   'Jl. Gatot Subroto No. 101, Medan, Sumatera Utara',   275000),
(6, '2026-11-01 11:00:00', 'completed', 'Jl. Pemuda No. 23, Semarang, Jawa Tengah',           639000),
(7, '2026-11-04 08:50:00', 'cancelled', 'Jl. Raya Kuta No. 5, Badung, Bali',                  450000),
(2, '2026-11-08 16:25:00', 'shipped',   'Jl. Kebon Jeruk Raya No. 12, Jakarta Barat',         334000),
(3, '2026-11-12 12:40:00', 'paid',      'Jl. Malioboro No. 88, Yogyakarta',                   233000);

-- 5) order_items (unit_price = harga produk saat dibeli)
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1,  1, 1, 185000),
(1,  4, 2,  75000),
(2,  3, 1, 450000),
(2, 11, 1,  95000),
(3,  7, 1, 159000),
(3,  9, 1,  89000),
(3,  8, 1, 129000),
(4, 12, 2, 110000),
(4, 13, 1, 135000),
(5,  2, 1, 165000),
(5,  1, 1, 185000),
(6, 10, 1, 275000),
(7,  5, 1, 189000),
(7,  6, 1, 225000),
(7,  4, 3,  75000),
(8,  3, 1, 450000),
(9, 14, 2,  55000),
(9, 15, 3,  38000),
(9, 12, 1, 110000),
(10, 9, 2,  89000),
(10, 14, 1, 55000);