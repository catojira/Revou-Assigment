# Mulai dari sini: Checkpoint 1 → Checkpoint 2

Ikuti satu langkah, pastikan hasilnya cocok, baru lanjut. Jangan hapus database lama `revoshop`; kita siapkan `revoshop_db` terpisah untuk tugas.

## Langkah 1 — buka folder proyek yang benar

Di VS Code pilih **File → Open Folder**, lalu buka:

```text
/Users/soko/Documents/Revou/Revou-Assigment
```

Folder ini berisi repository Checkpoint 1 dari GitHub yang sudah ditambah kode Checkpoint 2.

## Langkah 2 — buat database tugas di pgAdmin

1. Buka pgAdmin dan hubungkan ke server **PostgreSQL 19**.
2. Di panel kiri klik kanan **Databases** → **Create** → **Database…**.
3. Isi **Database** dengan `revoshop_db`, lalu klik **Save**.
4. Klik kanan database `revoshop_db` → **Query Tool**.

Jangan buat ulang atau hapus database `revoshop` yang lama.

## Langkah 3 — jalankan schema Checkpoint 1

1. Di VS Code buka file [`schema.sql`](schema.sql).
2. Tekan **Cmd+A**, lalu **Cmd+C** untuk menyalin seluruh isi file.
3. Pindah ke Query Tool pgAdmin yang tersambung ke `revoshop_db`.
4. Tekan **Cmd+V**, lalu klik tombol ▶ (**Execute**).
5. Pastikan panel **Messages** menampilkan pesan query berhasil.

File ini membuat tabel dasar: `users`, `categories`, `products`, `orders`, dan `order_items`.

## Langkah 4 — masukkan data contoh Checkpoint 1

Ulangi cara yang sama menggunakan file [`seed.sql`](seed.sql): buka file, **Cmd+A**, **Cmd+C**, tempel ke Query Tool `revoshop_db`, lalu klik ▶. File ini mengisi contoh user, kategori, produk, order, dan item order.

Setelah itu jalankan query ini sendiri di Query Tool:

```sql
SELECT current_database();
```

Hasilnya harus `revoshop_db`. Kemudian jalankan query ini secara terpisah:

```sql
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
ORDER BY table_name;
```

Kamu harus melihat lima tabel tadi. Jalankan juga:

```sql
SELECT COUNT(*) AS jumlah_user FROM users;
```

Catat angkanya. Kita bandingkan lagi setelah migration untuk memastikan data user tidak hilang.

## Langkah 5 — isi alamat database untuk Flask

Di folder proyek sudah ada file `.env`. Buka file itu di VS Code. Isi `DATABASE_URL` dengan password PostgreSQL-mu sendiri:

```text
DATABASE_URL=postgresql+psycopg://postgres:PASSWORD_POSTGRES_KAMU@localhost:5432/revoshop_db
```

Simpan dengan **Cmd+S**. Jangan kirim password atau file `.env` ke chat/GitHub. Jika password memuat `@`, `#`, `/`, `:` atau `%`, karakter itu perlu diubah ke format URL terlebih dahulu.

## Langkah 6 — jalankan migration Checkpoint 2

Di VS Code pilih **Terminal → New Terminal**. Jalankan:

```bash
source .venv/bin/activate
```

Lalu periksa status migration:

```bash
flask --app app:create_app db current
```

Untuk database baru yang barusan dibuat dari `schema.sql` dan `seed.sql`, tandai struktur Checkpoint 1 sebagai titik awal:

```bash
flask --app app:create_app db stamp 0001_checkpoint1
```

Lalu terapkan perubahan Checkpoint 2:

```bash
flask --app app:create_app db upgrade
```

`stamp` mencatat bahwa tabel dasar sudah ada; tidak membuat atau mengubah tabel. `upgrade` menjalankan tiga migration: menambah `username`, menambah `role` dengan nilai awal `customer`, dan memastikan password tersimpan di `password_hash`. Jika database masih memakai kolom lama `password`, nilainya di-hash; jika sudah memakai `password_hash`, migration membiarkannya.

Jangan jalankan `stamp` untuk kedua kalinya setelah database mencatat migration. Jika perintah koneksi menunjukkan password salah, berhenti di sini dan perbaiki password di `.env`; jangan mengulang schema atau seed.

## Langkah 7 — periksa hasil migration di pgAdmin

Kembali ke Query Tool `revoshop_db`, jalankan:

```sql
SELECT user_id, username, email, role, created_at
FROM users
ORDER BY user_id;
```

Pastikan jumlah user sama dengan angka yang dicatat di Langkah 4, dan kolom `role` berisi `customer`.

Untuk membuktikan satu order berisi beberapa produk, jalankan:

```sql
SELECT o.order_number, p.sku, p.name, oi.quantity, oi.unit_price
FROM order_items AS oi
JOIN orders AS o ON o.order_id = oi.order_id
JOIN products AS p ON p.product_id = oi.product_id
ORDER BY o.order_number, p.sku;
```

## Langkah 8 — jalankan aplikasi dan coba di Postman

Di terminal VS Code:

```bash
flask --app app:create_app run --debug
```

Biarkan terminal tetap terbuka. Di Postman coba:

| Method | URL | Hasil |
|---|---|---|
| GET | `http://127.0.0.1:5000/health/db` | Menunjukkan koneksi database aktif |
| GET | `http://127.0.0.1:5000/products` | Daftar produk JSON |
| GET | `http://127.0.0.1:5000/products/1` | Satu produk JSON |
| GET | `http://127.0.0.1:5000/products/999` | 404 produk tidak ditemukan |
| POST | `http://127.0.0.1:5000/users/register` | Membuat user baru, status 201 |
| GET | `http://127.0.0.1:5000/users/ID` | Mengambil user yang baru dibuat |
| GET | `http://127.0.0.1:5000/users/999999` | 404 user tidak ditemukan |

Untuk POST, pilih **Body → raw → JSON**:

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

## Fungsi istilah yang perlu dipahami

- **Flask** menerima request dari Postman dan mengirim response.
- **SQLAlchemy** memetakan class Python ke tabel PostgreSQL.
- **Model** mendefinisikan kolom dan relasi tiap tabel.
- **`jsonify()`** mengirim data produk sebagai JSON.
- **`db.session.add()` + `commit()`** menyimpan user baru ke database.
- **`set_password()`** menyimpan hash PBKDF2-SHA256, bukan password asli.
- **Migration** memperbarui struktur database sambil mempertahankan data yang sudah ada.
- **`order_items`** adalah tabel penghubung many-to-many: satu order dapat memiliki banyak produk.

## Bukti untuk dikumpulkan

Ambil screenshot Postman untuk daftar produk, satu produk, register/retrieve user, dan kasus 404. Ambil screenshot pgAdmin untuk kolom `role` bersama data user yang tetap ada, serta hasil query `order_items` yang menunjukkan satu order memiliki beberapa produk. Jangan tampilkan password database atau `password_hash`.
