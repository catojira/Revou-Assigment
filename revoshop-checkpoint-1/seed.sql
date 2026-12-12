-- RevoShop Checkpoint 1: sample data
-- Every email uses the reserved .test domain; all people and addresses are fictional.
-- Password values are dummy placeholders, not usable password hashes.

BEGIN;

-- Dummy placeholders for schema/demo data only; never use as real credentials.
INSERT INTO users (first_name, last_name, email, password_hash, phone)
VALUES
    ('Alya', 'Pratama', 'alya.pratama@example.test', 'demo-hash-placeholder-01', '+62-812-0000-0101'),
    ('Bima', 'Santoso', 'bima.santoso@example.test', 'demo-hash-placeholder-02', '+62-812-0000-0102'),
    ('Citra', 'Wijaya', 'citra.wijaya@example.test', 'demo-hash-placeholder-03', '+62-812-0000-0103'),
    ('Dimas', 'Saputra', 'dimas.saputra@example.test', 'demo-hash-placeholder-04', '+62-812-0000-0104')
ON CONFLICT (email) DO UPDATE SET
    first_name = EXCLUDED.first_name,
    last_name = EXCLUDED.last_name,
    phone = EXCLUDED.phone;

INSERT INTO categories (name, description)
VALUES
    ('Electronics', 'Gadget dan aksesori elektronik'),
    ('Home & Living', 'Perlengkapan rumah dan gaya hidup'),
    ('Books', 'Buku untuk belajar dan hiburan'),
    ('Sports', 'Peralatan untuk aktivitas olahraga')
ON CONFLICT (name) DO UPDATE SET description = EXCLUDED.description;

INSERT INTO products (category_id, sku, name, description, price, stock_quantity)
SELECT c.category_id, v.sku, v.name, v.description, v.price, v.stock_quantity
FROM (VALUES
    ('Electronics', 'ELEC-001', 'Wireless Mouse', 'Mouse nirkabel untuk kerja sehari-hari', 185000.00::NUMERIC, 24),
    ('Electronics', 'ELEC-002', 'USB-C Hub 6-in-1', 'Hub USB-C dengan HDMI dan port USB', 425000.00::NUMERIC, 12),
    ('Electronics', 'ELEC-003', 'Bluetooth Headphones', 'Headphone nirkabel dengan mikrofon', 579000.00::NUMERIC, 8),
    ('Home & Living', 'HOME-001', 'Stainless Water Bottle', 'Botol minum 600 ml', 99000.00::NUMERIC, 40),
    ('Home & Living', 'HOME-002', 'Desk Lamp', 'Lampu meja LED dengan tiga tingkat cahaya', 215000.00::NUMERIC, 15),
    ('Books', 'BOOK-001', 'Belajar SQL dari Dasar', 'Buku pengantar SQL untuk pemula', 125000.00::NUMERIC, 18),
    ('Books', 'BOOK-002', 'Cerita dari Nusantara', 'Kumpulan cerita pendek Indonesia', 89000.00::NUMERIC, 22),
    ('Sports', 'SPORT-001', 'Yoga Mat', 'Matras yoga antiselip', 249000.00::NUMERIC, 10)
) AS v(category_name, sku, name, description, price, stock_quantity)
JOIN categories AS c ON c.name = v.category_name
ON CONFLICT (sku) DO UPDATE SET
    category_id = EXCLUDED.category_id,
    name = EXCLUDED.name,
    description = EXCLUDED.description,
    price = EXCLUDED.price,
    stock_quantity = EXCLUDED.stock_quantity,
    updated_at = CURRENT_TIMESTAMP;

INSERT INTO orders (order_number, user_id, status, shipping_address, ordered_at)
SELECT v.order_number, u.user_id, v.status, v.shipping_address, v.ordered_at::TIMESTAMPTZ
FROM (VALUES
    ('RS-2026-0001', 'alya.pratama@example.test', 'delivered', 'Jakarta Selatan, DKI Jakarta', '2026-11-20 09:15:00+07'),
    ('RS-2026-0002', 'bima.santoso@example.test', 'shipped', 'Bandung, Jawa Barat', '2026-11-21 13:40:00+07'),
    ('RS-2026-0003', 'citra.wijaya@example.test', 'processing', 'Surabaya, Jawa Timur', '2026-11-22 10:05:00+07'),
    ('RS-2026-0004', 'alya.pratama@example.test', 'paid', 'Jakarta Selatan, DKI Jakarta', '2026-11-23 16:25:00+07'),
    ('RS-2026-0005', 'dimas.saputra@example.test', 'pending', 'Yogyakarta, DI Yogyakarta', '2026-11-24 08:30:00+07')
) AS v(order_number, email, status, shipping_address, ordered_at)
JOIN users AS u ON u.email = v.email
ON CONFLICT (order_number) DO UPDATE SET
    user_id = EXCLUDED.user_id,
    status = EXCLUDED.status,
    shipping_address = EXCLUDED.shipping_address,
    ordered_at = EXCLUDED.ordered_at;

INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT o.order_id, p.product_id, v.quantity, v.unit_price
FROM (VALUES
    ('RS-2026-0001', 'ELEC-001', 1, 185000.00::NUMERIC),
    ('RS-2026-0001', 'BOOK-001', 2, 125000.00::NUMERIC),
    ('RS-2026-0002', 'HOME-001', 2, 99000.00::NUMERIC),
    ('RS-2026-0002', 'SPORT-001', 1, 249000.00::NUMERIC),
    ('RS-2026-0003', 'ELEC-003', 1, 579000.00::NUMERIC),
    ('RS-2026-0003', 'HOME-002', 1, 215000.00::NUMERIC),
    ('RS-2026-0004', 'ELEC-002', 1, 425000.00::NUMERIC),
    ('RS-2026-0004', 'BOOK-002', 1, 89000.00::NUMERIC),
    ('RS-2026-0005', 'BOOK-001', 1, 125000.00::NUMERIC),
    ('RS-2026-0005', 'HOME-001', 1, 99000.00::NUMERIC)
) AS v(order_number, sku, quantity, unit_price)
JOIN orders AS o ON o.order_number = v.order_number
JOIN products AS p ON p.sku = v.sku
ON CONFLICT (order_id, product_id) DO UPDATE SET
    quantity = EXCLUDED.quantity,
    unit_price = EXCLUDED.unit_price;

COMMIT;
