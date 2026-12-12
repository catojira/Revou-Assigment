# Panduan Checkpoint 2 — RevoShop

Panduan ini untuk menjalankan proyek Checkpoint 2 di laptop menggunakan PostgreSQL, pgAdmin, Flask, dan Postman. Jalankan langkahnya berurutan. Jangan pernah mengunggah file `.env` karena file itu berisi password database.

## 1. Kenali yang akan dibuat

- Flask adalah aplikasi web/API yang menerima request.
- SQLAlchemy menghubungkan kode Python ke tabel PostgreSQL dan memetakan tabel menjadi model Python.
- Migration adalah catatan perubahan struktur database. Di proyek ini, migration menambahkan `username`, lalu `role`, tanpa membuat ulang tabel Checkpoint 1.
- `order_items` adalah tabel penghubung. Satu order bisa berisi banyak produk; satu produk juga bisa muncul pada banyak order.

Route `/products` sengaja memakai data hardcoded sebagai latihan. Route `/users` benar-benar membaca dan menyimpan data di PostgreSQL.

## 2. Siapkan database di pgAdmin

1. Buka pgAdmin dan pastikan server PostgreSQL lokal berjalan.
2. Gunakan database bernama `revoshop_db`.
3. Bila database Checkpoint 1 kamu sudah bernama `revoshop`, gunakan database itu bila mentor mengizinkan nama tersebut. Kalau harus persis `revoshop_db`, buat database dengan nama itu dahulu.
4. Klik database yang akan dipakai → **Tools → Query Tool**.
5. Buka `schema.sql`, salin seluruh isinya ke Query Tool, lalu tekan **Execute** (ikon ▶). Setelah selesai, buka `seed.sql`, jalankan dengan cara yang sama.
6. Pastikan pada `Schemas → public → Tables` ada `users`, `categories`, `products`, `orders`, dan `order_items`.

`schema.sql` membuat struktur Checkpoint 1. `seed.sql` mengisi contoh kategori, produk, user, order, dan baris order_items. Data password seed hanya placeholder untuk latihan, bukan password yang bisa dipakai untuk login.

## 3. Siapkan Python dan koneksi

Buka folder `revoshop-checkpoint-1` di VS Code. Pilih **Terminal → New Terminal**, lalu jalankan:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Buka `.env` di VS Code. Ganti `YOUR_POSTGRES_PASSWORD` dengan password lokal PostgreSQL kamu. Contoh format:

```text
DATABASE_URL=postgresql+psycopg://postgres:PASSWORD_KAMU@localhost:5432/revoshop_db
```

Jangan pakai tanda kutip, dan jangan kirim password ke chat atau commit `.env` ke GitHub. Pastikan `.gitignore` mengabaikan `.env`.

## 4. Jalankan migration dengan aman

Di terminal yang masih berada di folder proyek dan virtual environment masih aktif, lihat status migration:

```bash
flask --app app:create_app db current
```

Jika database baru dibuat dari `schema.sql` dan `seed.sql`, dan belum punya riwayat Alembic, tandai schema Checkpoint 1 sebagai baseline lalu jalankan perubahan Checkpoint 2:

```bash
flask --app app:create_app db stamp 0001_checkpoint1
flask --app app:create_app db upgrade
```

`stamp` hanya mencatat bahwa tabel dasar sudah ada; perintah itu tidak membuat tabel. `upgrade` menjalankan migration `0002_add_username` dan `0003_add_role`. Migration mengisi username untuk user lama berdasarkan email dan memberi role awal `customer`.

**Penting:** bila `db current` sudah menampilkan `0003_add_role`, jangan jalankan `stamp` lagi. Cukup jalankan `flask --app app:create_app db upgrade`. Jangan menjalankan `stamp` pada database kosong; baseline tidak membuat tabel sehingga migration berikutnya akan gagal.

## 5. Buktikan hasil di pgAdmin

Di Query Tool pada database yang sama, jalankan query berikut untuk melihat kolom user dan memastikan nilai `role` terisi:

```sql
SELECT user_id, username, email, role, created_at
FROM users
ORDER BY user_id;
```

Untuk screenshot struktur, buka `Schemas → public → Tables → users → Columns`, lalu tunjukkan `username` dan `role`. Ambil juga screenshot Query Tool yang menunjukkan baris lama masih ada setelah migration. `role` untuk baris lama harus bernilai `customer`.

Untuk bukti satu order memiliki beberapa produk, jalankan:

```sql
SELECT o.order_number, p.sku, p.name, oi.quantity, oi.unit_price
FROM order_items AS oi
JOIN orders AS o ON o.order_id = oi.order_id
JOIN products AS p ON p.product_id = oi.product_id
ORDER BY o.order_number, p.sku;
```

Di hasil query, cari order yang muncul dengan dua atau lebih produk berbeda. `seed.sql` menyiapkan contoh seperti itu. Ambil screenshot hasil query dan tabel `order_items` di pgAdmin.

`order_items` memang sudah dibuat di schema Checkpoint 1. Pada Checkpoint 2, model `db.Table()` di `app/models.py` memetakan tabel itu ke SQLAlchemy; migration role tidak perlu membuatnya lagi.

## 6. Jalankan Flask dan periksa koneksi

```bash
flask --app app:create_app run --debug
```

Biarkan terminal tetap berjalan. Buka `http://127.0.0.1:5000/health/db` di browser. Jika tampil `{"database":"connected"}`, koneksi Flask ke PostgreSQL berhasil.

## 7. Demo endpoint di Postman

Buat request berikut ke `http://127.0.0.1:5000`:

| Method | Path | Hasil yang diharapkan |
|---|---|---|
| GET | `/products` | Daftar 8 produk dalam JSON |
| GET | `/products/1` | JSON satu produk |
| GET | `/products/999` | Status 404, produk tidak ditemukan |
| POST | `/users/register` | Status 201 dan data user baru |
| GET | `/users/ID_DARI_RESPONS` | Data user yang baru dibuat |
| GET | `/users/999999` | Status 404, user tidak ditemukan |

Untuk `POST /users/register`, pilih **Body → raw → JSON**, lalu kirim:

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

Gunakan username dan email berbeda jika request diulang. Aplikasi mengubah password menjadi hash sebelum menyimpannya; response tidak menampilkan password maupun hash.

## 8. Screenshot yang dikumpulkan

Simpan bukti yang jelas terbaca, misalnya:

1. Postman `GET /products`.
2. Postman `GET /products/1`.
3. Postman `POST /users/register` dengan status 201 dan `GET /users/<id>` berhasil.
4. Postman `GET /users/999999` dengan status 404.
5. pgAdmin memperlihatkan kolom `username` dan `role` di tabel `users`, serta hasil query user lama masih ada dan role bernilai `customer`.
6. pgAdmin memperlihatkan tabel `order_items` dan hasil join yang menunjukkan satu order dengan beberapa produk.

Jangan sertakan `.env`, password database, atau nilai `password_hash` di screenshot.

## 9. Repository GitHub

Riwayat commit lokal sudah menunjukkan tahapan Flask → model → migration → route. Pastikan commit terbaru mencakup perubahan Checkpoint 2 dan README/panduan. Sebelum push, periksa `git status` dan pilih file proyek yang memang ingin diikutkan; jangan memasukkan `.env` atau file duplikat seperti `schema (1).sql`.

Perintah untuk meninjau:

```bash
git status --short
git log --oneline
```

Kirim tautan repository publik dan screenshot bukti melalui halaman assignment LearningHub.
