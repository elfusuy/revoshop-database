-- 1) 3 produk Elektronik termahal yang stoknya lebih dari 30
SELECT product_id, product_name, price, stock_quantity
FROM products
WHERE category_id = 1
  AND stock_quantity > 30
ORDER BY price DESC
LIMIT 3;

-- 2) 3 order terbaru yang statusnya sudah selesai (completed)
SELECT order_id, user_id, order_date, total_amount
FROM orders
WHERE status = 'completed'
ORDER BY order_date DESC
LIMIT 3;

-- 3) Isi tiap order beserta nama pembeli dan nama produk (pakai JOIN)
SELECT o.order_id,
       u.full_name,
       p.product_name,
       oi.quantity,
       oi.unit_price
FROM orders o
JOIN users u        ON u.user_id = o.user_id
JOIN order_items oi ON oi.order_id = o.order_id
JOIN products p     ON p.product_id = oi.product_id
WHERE o.status <> 'cancelled'
ORDER BY o.order_id, p.product_name
LIMIT 10;