# RevoShop Checkpoint 1 + Checkpoint 2

Project SQL PostgreSQL Checkpoint 1 dan lapisan aplikasi Flask + SQLAlchemy Checkpoint 2.

## Isi proyek

- `schema.sql` dan `seed.sql`: tabel dan contoh data Checkpoint 1.
- `app/models.py`: model `User`, `Category`, `Product`, `Order`, serta tabel penghubung `order_items`.
- `app/routes/products.py`: dua endpoint produk latihan dengan JSON hardcoded sesuai rubrik.
- `app/routes/users.py`: endpoint register dan mengambil user dari PostgreSQL.
- `migrations/`: baseline CP1, lalu perubahan `username` dan `role` bertahap.
- `.env.example`: contoh alamat koneksi database. Jangan unggah file `.env` karena berisi password.

## Jalankan di Mac

Panduan langkah demi langkah dengan bahasa sederhana, termasuk query pembuktian di pgAdmin dan daftar screenshot, ada di [`docs/panduan-checkpoint-2.md`](docs/panduan-checkpoint-2.md).

### 1. Siapkan database di pgAdmin

Pastikan database bernama `revoshop_db` ada. Buka Query Tool pada database itu, lalu jalankan `schema.sql`, kemudian `seed.sql`. Jalankan satu file setiap kali. Bila database CP1 yang sudah berisi data bernama `revoshop`, kamu bisa membuat database `revoshop_db` dahulu dan mengimpor kedua file tersebut ke database baru.

### 2. Siapkan VS Code

Buka folder proyek ini di VS Code. Pilih **Terminal → New Terminal**, lalu jalankan:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Buka file `.env` di VS Code. Ganti `YOUR_POSTGRES_PASSWORD` dengan password user PostgreSQL-mu. Jangan tambahkan tanda kutip. Simpan file.

### 3. Tandai database CP1 dan jalankan migration

Di terminal VS Code yang masih berada di folder proyek dan `.venv` aktif, periksa dahulu status migration:

```bash
flask --app app:create_app db current
```

Jika database dibuat dari `schema.sql` dan `seed.sql` dan belum memiliki riwayat migration, jalankan:

```bash
flask --app app:create_app db stamp 0001_checkpoint1
flask --app app:create_app db upgrade
```

`stamp` memberi tahu Flask-Migrate bahwa tabel CP1 sudah ada. `upgrade` lalu menambahkan `username`, mengisi nilainya dari email untuk akun lama, dan menambahkan `role` dengan nilai awal `customer`. Migration ini tidak menghapus baris lama.

Jika `db current` sudah menunjukkan `0003_add_role`, jangan jalankan `stamp` lagi; cukup `flask --app app:create_app db upgrade`.

Untuk database yang benar-benar kosong, jalankan `schema.sql` dan `seed.sql` dari pgAdmin dahulu. Jangan jalankan `stamp` pada database kosong.

### 4. Jalankan Flask

```bash
flask --app app:create_app run --debug
```

Biarkan terminal itu tetap terbuka. Coba buka `http://127.0.0.1:5000/health/db`; hasil `{"database":"connected"}` menunjukkan Flask berhasil tersambung ke PostgreSQL.

### 5. Coba endpoint di Postman

- `GET http://127.0.0.1:5000/products` — daftar 8 produk contoh.
- `GET http://127.0.0.1:5000/products/1` — satu produk.
- `GET http://127.0.0.1:5000/products/999` — respons 404.
- `POST http://127.0.0.1:5000/users/register` dengan Body → raw → JSON:

```json
{
  "first_name": "Nadia",
  "last_name": "Putri",
  "username": "nadia_demo",
  "email": "nadia.demo@example.test",
  "password": "revou-demo01",
  "phone": "+62-812-0000-0099"
}
```

Respons sukses 201 memberi `id` pengguna. Jangan kirim atau tampilkan `password_hash`.
- `GET http://127.0.0.1:5000/users/ID_DARI_RESPONS` — mengambil pengguna tadi.
- `GET http://127.0.0.1:5000/users/999999` — respons 404.

### 6. Periksa di pgAdmin

Refresh `revoshop_db → Schemas → public → Tables`. Buka `users` dan lihat kolom `username` serta `role`. Jalankan:

```sql
SELECT user_id, username, email, role, created_at
FROM users
ORDER BY user_id;

SELECT o.order_number, p.sku, oi.quantity, oi.unit_price
FROM order_items AS oi
JOIN orders AS o ON o.order_id = oi.order_id
JOIN products AS p ON p.product_id = oi.product_id
ORDER BY o.order_number, p.sku;
```

Data seed CP1 sudah menautkan beberapa produk ke satu order melalui `order_items`.

## Fungsi utama

- `create_app()`: membuat aplikasi, membaca `.env`, menghubungkan SQLAlchemy dan migration, lalu memasang route.
- `db = SQLAlchemy()`: penghubung antara Python dan tabel PostgreSQL.
- Model-model di `app/models.py`: memberi Python bentuk kolom dan relasi tabel yang sudah ada.
- `order_items`: tabel asosiasi many-to-many; satu order dapat berisi beberapa produk dan satu produk dapat muncul di banyak order. Kolom jumlah dan harga ikut tersimpan.
- `get_products()` dan `get_product()`: mengirim daftar produk atau satu produk sebagai JSON; daftar ini sengaja hardcoded untuk rubrik.
- `register_user()`: memeriksa input, membuat hash password, lalu menyimpan user dengan `db.session.add()` dan `db.session.commit()`.
- `get_user()`: mengambil user dari PostgreSQL; mengirim status 404 jika ID tidak ada.
- `0001_checkpoint1`, `0002_add_username`, `0003_add_role`: catatan perubahan schema bertahap. Migration baseline tidak membuat ulang tabel CP1.
