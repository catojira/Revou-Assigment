# RevoShop — Checkpoint 1 dan 2

Repository ini melanjutkan database Checkpoint 1 dengan aplikasi Flask dan SQLAlchemy untuk Checkpoint 2.

Jika baru mulai, ikuti panduan pemula [`MULAI-DARI-SINI.md`](MULAI-DARI-SINI.md) dari pembuatan database di pgAdmin sampai demo Postman.

## Isi proyek

- `schema.sql`, `seed.sql`, `queries.sql`: schema, data contoh, dan query Checkpoint 1.
- `app/__init__.py`: konfigurasi dan pembuatan aplikasi Flask.
- `app/models.py`: model `User`, `Product`, `Category`, `Order`, dan tabel asosiasi `order_items`.
- `app/routes/`: route produk contoh dan route register/retrieve user.
- `migrations/`: riwayat perubahan database dari Checkpoint 1 sampai Checkpoint 2.
- `.env.example`: contoh format koneksi. Password sungguhan hanya boleh disimpan di `.env` lokal.

## A. Siapkan database Checkpoint 1

Tugas meminta database bernama `revoshop_db`. Buka pgAdmin dan pastikan server PostgreSQL berjalan.

Jika kamu sudah memiliki database Checkpoint 1 bernama `revoshop` berisi data yang ingin dipertahankan, buat salinannya:

1. Tutup Query Tool yang masih tersambung ke `revoshop`.
2. Buka Query Tool pada database `postgres`.
3. Jalankan perintah berikut satu kali:

   ```sql
   CREATE DATABASE revoshop_db WITH TEMPLATE revoshop OWNER postgres;
   ```

   PostgreSQL memerlukan tidak ada koneksi aktif ke `revoshop` saat menyalinnya. Perintah ini membuat salinan; database `revoshop` tetap dipertahankan.

Jika kamu belum memiliki database Checkpoint 1, buat database `revoshop_db` dari pgAdmin, lalu jalankan `schema.sql` dan `seed.sql` di Query Tool database tersebut.

## B. Siapkan Flask

Buka folder repository ini di VS Code. Di **Terminal → New Terminal**, jalankan:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Buka `.env` dan isi password PostgreSQL lokalmu. Untuk database tugas gunakan:

```text
DATABASE_URL=postgresql+psycopg://postgres:PASSWORD_KAMU@localhost:5432/revoshop_db
```

Jangan mengirim `.env` ke siapa pun atau mengunggahnya ke GitHub. Jika password mengandung `@`, `#`, `/`, `:` atau `%`, karakter tersebut harus di-URL-encode.

## C. Terapkan migration

Periksa status migration terlebih dahulu:

```bash
flask --app app:create_app db current
```

Jika database berasal dari schema Checkpoint 1 dan belum memiliki tabel `alembic_version`, tandai schema lama lalu terapkan perubahan:

```bash
flask --app app:create_app db stamp 0001_checkpoint1
flask --app app:create_app db upgrade
```

`stamp` hanya mencatat bahwa tabel Checkpoint 1 sudah ada; perintah ini tidak membuat tabel. `upgrade` menerapkan migration berikut secara berurutan:

1. `0002_add_username`: menambah `username` dan mengisinya untuk user lama.
2. `0003_add_role`: menambah `role` bernilai awal `customer`.
3. `0004_password_to_hash`: jika schema lama memakai kolom `password`, migration mengubahnya menjadi `password_hash` dan meng-hash nilai lama. Jika database sudah memakai `password_hash`, kolom tersebut dibiarkan.

Jika `db current` sudah menampilkan `0004_password_to_hash`, jangan jalankan `stamp` lagi. Cukup jalankan `flask --app app:create_app db upgrade`.

## D. Jalankan aplikasi

```bash
flask --app app:create_app run --debug
```

Biarkan terminal tetap terbuka. Buka `http://127.0.0.1:5000/health/db`. Respons `{"database":"connected"}` menandakan koneksi Flask ke PostgreSQL berhasil.

## E. Coba route di Postman

Gunakan base URL `http://127.0.0.1:5000`.

| Method | Path | Tujuan |
|---|---|---|
| GET | `/products` | Daftar produk hardcoded dalam JSON |
| GET | `/products/1` | Satu produk berdasarkan ID |
| GET | `/products/999` | Memastikan produk yang tidak ada memberi 404 |
| POST | `/users/register` | Membuat user baru di PostgreSQL |
| GET | `/users/ID` | Mengambil user berdasarkan ID |
| GET | `/users/999999` | Memastikan user yang tidak ada memberi 404 |

Body JSON untuk `POST /users/register`:

```json
{
  "first_name": "Nadia",
  "last_name": "Putri",
  "username": "nadia_demo",
  "email": "nadia.demo@example.test",
  "password": "contoh-password-lokal",
  "phone": "+62-812-0000-0099"
}
```

Password di-hash dengan PBKDF2-SHA256 sebelum disimpan. Jangan tampilkan `password_hash` pada screenshot.

## F. Periksa hasil di pgAdmin

Pastikan user lama masih ada dan role-nya terisi:

```sql
SELECT user_id, username, email, role, created_at
FROM users
ORDER BY user_id;
```

Pastikan satu order terkait dengan beberapa produk:

```sql
SELECT o.order_number, p.sku, p.name, oi.quantity, oi.unit_price
FROM order_items AS oi
JOIN orders AS o ON o.order_id = oi.order_id
JOIN products AS p ON p.product_id = oi.product_id
ORDER BY o.order_number, p.sku;
```

`order_items` dibuat pada Checkpoint 1. Pada Checkpoint 2, `db.Table()` di `app/models.py` memetakan tabel itu ke SQLAlchemy. Data seed sudah menautkan beberapa produk ke order.

## Fungsi utama

- `create_app()`: menyiapkan Flask, konfigurasi database, Flask-Migrate, dan route.
- `db = SQLAlchemy()`: penghubung objek Python dengan tabel PostgreSQL.
- Model: mendeskripsikan kolom dan relasi tabel melalui class Python.
- `jsonify()`: mengubah data route produk menjadi respons JSON.
- `db.session.add()` dan `db.session.commit()`: menambahkan dan menyimpan user baru.
- `set_password()`: meng-hash password dengan PBKDF2-SHA256 agar password asli tidak disimpan.
- `db.Table()` dan `secondary=order_items`: menyatakan relasi many-to-many antara order dan product.
- Flask-Migrate: mencatat perubahan schema agar bisa diterapkan tanpa menghapus tabel/data lama.

## CRUD tambahan untuk latihan Postman

Route checkpoint tetap tersedia: `GET /products` dan `GET /products/<id>` memakai data hardcoded. Untuk CRUD yang benar-benar membaca/menulis PostgreSQL, gunakan prefix `/api` berikut setelah koneksi database berhasil:

| Data | Create | Read | Update | Delete |
|---|---|---|---|---|
| Users | `POST /api/users` | `GET /api/users`, `GET /api/users/<id>` | `PATCH /api/users/<id>` | `DELETE /api/users/<id>` |
| Categories | `POST /api/categories` | `GET /api/categories`, `GET /api/categories/<id>` | `PATCH /api/categories/<id>` | `DELETE /api/categories/<id>` |
| Products | `POST /api/products` | `GET /api/products`, `GET /api/products/<id>` | `PATCH /api/products/<id>` | `DELETE /api/products/<id>` |
| Orders | `POST /api/orders` | `GET /api/orders`, `GET /api/orders/<id>` | `PATCH /api/orders/<id>` | `DELETE /api/orders/<id>` |

Untuk request POST/PATCH di Postman, pilih **Body → raw → JSON**. Contoh membuat produk (gunakan `category_id` yang benar dari database):

```json
{
  "category_id": 1,
  "sku": "DEMO-001",
  "name": "Produk Demo",
  "description": "Contoh produk untuk latihan API",
  "price": 25000,
  "stock_quantity": 10
}
```

Contoh membuat order (gunakan `user_id` dan `product_id` yang sudah ada):

```json
{
  "order_number": "DEMO-ORDER-001",
  "user_id": 1,
  "shipping_address": "Jakarta",
  "items": [
    {"product_id": 1, "quantity": 2},
    {"product_id": 2, "quantity": 1}
  ]
}
```

API menolak penghapusan kategori/produk/user yang masih direferensikan data lain agar foreign key tetap aman. Order dapat dihapus bersama baris `order_items`-nya.
