# RevoShop — Checkpoint 1

Desain database PostgreSQL sederhana untuk toko online RevoShop. Proyek ini mencakup tabel pengguna, kategori, produk, pesanan, dan detail produk di dalam pesanan.

> Untuk menjaga keamanan, tabel `users` menyimpan `password_hash`, bukan password asli. Kolom `role` belum dibuat karena baru diminta pada Checkpoint 2.

## Isi proyek

- `schema.sql` — membuat lima tabel beserta primary key, foreign key, aturan nilai, dan indeks.
- `seed.sql` — mengisi data contoh yang saling terhubung.
- `queries.sql` — contoh pencarian produk dan laporan pesanan.
- `docs/erd.md` — diagram hubungan antartabel.

## Hubungan tabel

- Satu kategori dapat memiliki banyak produk.
- Satu pengguna dapat membuat banyak pesanan.
- Satu pesanan dapat memiliki banyak produk, dan satu produk dapat muncul di banyak pesanan. Tabel `order_items` menghubungkan keduanya.
- `unit_price` di `order_items` menyimpan harga saat transaksi. Nilai ini tetap benar meskipun harga produk berubah kemudian.

Lihat diagram lengkap di [`docs/erd.md`](docs/erd.md).

## Menyiapkan database secara lokal

### 1. Pastikan PostgreSQL tersedia

Buka Terminal dan jalankan:

```bash
psql --version
pg_isready
```

Jika PostgreSQL belum terpasang, instal dari situs resmi PostgreSQL atau gunakan installer yang disarankan kelas. Atur password untuk pengguna `postgres` saat instalasi dan simpan secara aman. Jangan menaruh password di file proyek atau GitHub.

### 2. Buat database melalui pgAdmin

1. Buka pgAdmin dan hubungkan ke server lokal. Masukkan password `postgres` yang dibuat saat instalasi.
2. Di panel Browser, klik kanan **Databases** → **Create** → **Database…**.
3. Isi nama database `revoshop_db`, lalu klik **Save**.
4. Pastikan `revoshop_db` terlihat di bawah **Databases**.

### 3. Jalankan file SQL

Cara paling mudah untuk pemula adalah memakai Query Tool di pgAdmin:

1. Klik kanan `revoshop_db` → **Query Tool**.
2. Buka `schema.sql`, jalankan dengan tombol ▶.
3. Buka `seed.sql`, jalankan dengan tombol ▶.
4. Buka `queries.sql` untuk melihat contoh query dan hasilnya.

Alternatif melalui Terminal (jalankan dari folder proyek):

```bash
psql -U postgres -d revoshop_db -f schema.sql
psql -U postgres -d revoshop_db -f seed.sql
psql -U postgres -d revoshop_db -f queries.sql
```

Perintah `psql` akan meminta password `postgres`. Jangan menulis password langsung di perintah atau menyimpan password ke repository.

`schema.sql` dan `seed.sql` dapat dijalankan ulang tanpa menggandakan tabel atau data contoh. Untuk mengulang dari kondisi kosong, hapus tabel lewat pgAdmin hanya jika memang ingin menghapus semua data lokal, lalu jalankan lagi kedua file tersebut.

## Riwayat commit

Riwayat commit proyek ini dibagi bertahap: setup repository, schema, sample data, lalu query dan dokumentasi. Sebelum mengunggah ke GitHub, gunakan nama dan email Git milikmu:

```bash
git config user.name "Nama Kamu"
git config user.email "email-kamu@example.com"
```

Lihat riwayat dengan:

```bash
git log --oneline
```

> Catatan: akun pada `seed.sql` sepenuhnya fiktif. Nilai `password_hash` di sana adalah placeholder agar contoh tidak terlihat seperti password asli; aplikasi sungguhan harus menggantinya dengan hash yang dibuat oleh library autentikasi.
