-- RevoShop Checkpoint 1: example queries
-- Query 1: cari maksimal 5 produk aktif yang tersedia dengan harga di bawah Rp500.000.
-- Urutan klausa penting: WHERE, lalu ORDER BY, lalu LIMIT.
SELECT product_id, sku, name, price, stock_quantity
FROM products
WHERE is_active = TRUE
  AND stock_quantity > 0
  AND price < 500000
ORDER BY price ASC, name ASC
LIMIT 5;

-- Query 2: tampilkan total belanja setiap pesanan.
-- Harga transaksi berasal dari order_items.unit_price (harga saat pesanan dibuat).
SELECT
    o.order_number,
    o.status,
    o.ordered_at,
    u.first_name || ' ' || u.last_name AS customer_name,
    SUM(oi.quantity * oi.unit_price) AS order_total
FROM orders AS o
JOIN users AS u ON u.user_id = o.user_id
JOIN order_items AS oi ON oi.order_id = o.order_id
GROUP BY o.order_id, o.order_number, o.status, o.ordered_at, u.first_name, u.last_name
ORDER BY o.ordered_at DESC;
