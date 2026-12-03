# Sistem Inventaris Barang

Aplikasi web lokal untuk tugas UAS **Secure Containerized Application**. Aplikasi menggunakan Python, Flask, SQLite, HTML/CSS, Bootstrap, dan Docker Desktop. Fokusnya adalah fitur inventaris sederhana beserta authentication, RBAC, least privilege, secret management, dan container security dasar.

Aplikasi hanya dipublikasikan pada loopback komputer lokal. Tidak ada hosting, domain, server cloud, atau database server terpisah.

## Fitur

- Login dan logout dengan password yang disimpan sebagai hash.
- Dashboard jumlah jenis barang, total stok, barang terbaru, dan stok rendah.
- Daftar dan pencarian barang berdasarkan kode, nama, atau kategori.
- Detail barang, tambah, ubah, dan hapus barang.
- Role **Admin** dapat mengelola barang; role **User** hanya dapat membaca.
- Route Admin diperiksa di server, bukan hanya disembunyikan dari halaman.
- Form POST dilindungi CSRF; input dicek di server dan query SQLite memakai parameter.
- Catatan aktivitas dasar login/logout, akses ditolak, dan perubahan barang.
- Database SQLite persisten pada Docker named volume saat dijalankan dengan Compose.

## Prasyarat

### Untuk Docker (disarankan)

- Docker Desktop terpasang dan status engine berjalan.
- Git opsional untuk version control.

### Untuk mode Python lokal (opsional)

- Python 3.12 direkomendasikan.
- PowerShell atau terminal.
- Browser.

## Konfigurasi awal

1. Buka folder proyek di terminal.
2. Salin template environment:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Buat nilai secret acak:

   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

4. Buka file `.env` di editor. Ganti `SECRET_KEY` dengan hasil di atas. Ganti `ADMIN_PASSWORD` dan `USER_PASSWORD` dengan password berbeda dan unik, minimal 12 karakter. Placeholder `CHANGE_ME` tidak boleh dibiarkan.
5. Simpan file. `.env` dikecualikan dari Git dan Docker build context. Jangan mengirim atau mengunggah file ini.

Username awal bisa diubah juga. Akun Admin dan User dibuat otomatis saat database baru pertama kali diinisialisasi. Folder proyek ini berada di OneDrive, sehingga `.env` bisa ikut tersinkron saat sinkronisasi aktif. Gunakan password demo unik yang tidak dipakai untuk akun pribadi atau layanan lain; `.env` memang dikecualikan dari Git dan Docker image, tetapi bukan dari sinkronisasi OneDrive. Password hanya dibaca untuk proses bootstrap dan disimpan di SQLite dalam bentuk hash. Setelah akun dibuat, perubahan password pada `.env` **tidak** mengganti password di database.

> Bila `.env` berisi nilai placeholder, bootstrap akun menolak password yang terlalu pendek. Untuk mengubah password setelah akun dibuat, gunakan proses pengelolaan akun/database yang direncanakan terpisah; jangan menghapus volume kecuali memang ingin menghapus semua data.

## Menjalankan dengan Docker Desktop (disarankan)

Jalankan dari folder proyek setelah Docker Desktop aktif dan file `.env` selesai diisi:

```powershell
docker compose build --pull
docker compose up -d
```

Compose akan membangun image `sistem-inventaris:local` lalu menjalankan container. Port host diikat ke `127.0.0.1:5000`, jadi akses melalui:

- Aplikasi: [http://localhost:5000](http://localhost:5000)
- Health check: [http://localhost:5000/healthz](http://localhost:5000/healthz)

Container memakai user non-root, root filesystem read-only, menghapus Linux capabilities, menolak privilege escalation, dan memberi akses tulis hanya pada volume data serta `/tmp`. Image menggunakan base image Python slim dan versi dependensi yang ditentukan di `requirements.txt`. Bootstrap CSS disimpan di dalam proyek, jadi browser tidak perlu mengakses CDN atau layanan eksternal untuk menampilkan aplikasi.

### Perintah Docker yang berguna

```powershell
# Lihat container yang berjalan
docker compose ps

# Lihat log aplikasi
docker compose logs -f web

# Hentikan container, data tetap tersimpan
docker compose down

# Jalankan kembali setelah dihentikan
docker compose up -d

# Bangun ulang image setelah perubahan source/dependensi
docker compose build --pull
docker compose up -d
```

SQLite berada pada named volume Docker bernama `inventory-data`, terpisah dari image/container sehingga data tetap ada setelah `docker compose down` biasa. Perintah `docker compose down -v` menghapus volume tersebut beserta seluruh data inventaris. Gunakan hanya jika memang ingin reset total.

Jika port 5000 sudah digunakan, ubah sisi kiri mapping di `compose.yaml`, misalnya `127.0.0.1:5001:5000`, kemudian akses `http://localhost:5001`.

## Menjalankan langsung dengan Python

Mode ini tidak menjalankan aplikasi di container dan hanya untuk pengembangan lokal.

```powershell
# Buat dan aktifkan virtual environment
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependensi
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# Setelah .env dibuat dan diisi sesuai bagian konfigurasi
python app.py
```

Buka [http://127.0.0.1:5000](http://127.0.0.1:5000). Database lokal dibuat di `instance/inventory.db`. Jika PowerShell memblokir aktivasi virtual environment, gunakan executable virtual environment secara langsung: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`, lalu `.\.venv\Scripts\python.exe app.py`.

## Cara menggunakan aplikasi

1. Login memakai username/password yang ditentukan pada `.env` saat database pertama kali dibuat.
2. Admin membuka **Tambah barang**, mengisi kode, nama, kategori, stok, dan lokasi, lalu menyimpan.
3. Admin bisa melihat detail, mengubah, atau menghapus barang. Aksi perubahan dicatat pada menu **Aktivitas**.
4. Logout, lalu login sebagai User. User dapat membuka dashboard, daftar, pencarian, dan detail, tetapi tidak memiliki tombol/akses server untuk menambah, mengubah, menghapus, atau melihat aktivitas Admin.
5. Logout menggunakan tombol pada navbar.

Tidak ada kredensial default yang ditanamkan di source. Jika database telah memiliki akun, environment variable bootstrap tidak digunakan untuk mereset akun tersebut.

## Struktur proyek

```text
Sistem Inventaris/
├── app.py
├── requirements.txt
├── Dockerfile
├── compose.yaml
├── .dockerignore
├── .gitignore
├── .env.example
├── README.md
├── PROJECT_PLAN.md
├── LICENSES/Bootstrap-MIT.txt
└── inventory_app/
    ├── __init__.py
    ├── auth.py
    ├── db.py
    ├── inventory.py
    ├── security.py
    ├── static/css/app.css
    └── templates/
```

## Variabel lingkungan

| Nama | Wajib | Keterangan |
|---|---|---|
| `SECRET_KEY` | Ya | Secret aplikasi untuk menandatangani sesi; minimal 32 karakter acak |
| `ADMIN_USERNAME` | Saat database kosong | Username awal role Admin |
| `ADMIN_PASSWORD` | Saat database kosong | Password awal Admin, minimal 12 karakter |
| `USER_USERNAME` | Saat database kosong | Username awal role User; harus berbeda dari Admin |
| `USER_PASSWORD` | Saat database kosong | Password awal User, minimal 12 karakter dan berbeda dari Admin |
| `DATABASE_PATH` | Tidak | Lokasi file SQLite; Compose mengatur ke `/data/inventory.db` |
| `SESSION_COOKIE_SECURE` | Tidak | Tetap `false` untuk HTTP localhost; gunakan `true` hanya jika aplikasi memakai HTTPS |

Cookie sesi diatur HttpOnly dan SameSite=Lax. Pada setup HTTP localhost, cookie Secure dimatikan agar browser lokal dapat mengirim sesi; aplikasi dibatasi pada loopback dan bukan untuk publikasi internet.

## Kontrol keamanan yang diterapkan

- Password menggunakan hash Werkzeug; username/password tidak ditulis pada source, Dockerfile, atau image.
- Session key berasal dari environment runtime.
- Login gagal memberikan pesan generik; data password tidak disimpan ke log.
- Role User read-only. Route admin memeriksa role di server.
- POST dilindungi CSRF. Input divalidasi dan query database memakai parameter.
- SQLite tidak berada dalam folder static dan tidak dapat diunduh sebagai URL.
- Container berjalan sebagai UID non-root `10001`, dengan read-only filesystem, `cap_drop: ALL`, 
o-new-privileges`, dan volume data khusus.
- Host port hanya dipetakan pada `127.0.0.1`.
- `.dockerignore` dan `.gitignore` mengecualikan secret, database lokal, cache, dan file pengembangan.
- Response menambahkan header dasar seperti `X-Content-Type-Options`, `X-Frame-Options`, dan Content Security Policy.

Kontrol ini dibuat untuk pembelajaran UAS. Aplikasi tetap bukan sistem production dan belum melalui penetration testing.

## Assessment dan bukti UAS

README ini melengkapi `PROJECT_PLAN.md`. Untuk deliverable UAS, dokumentasikan assessment matrix dan hasil skenario pada `docs/`, lalu ambil screenshot source, Dockerfile, build, image, container, browser, login berhasil/gagal, RBAC/akses ditolak, konfigurasi non-root, dan hasil pengujian. Isi hasil aktual berdasarkan apa yang benar-benar diuji; jangan menganggap temuan sudah fixed sebelum dibuktikan.

## Troubleshooting

- **`SECRET_KEY belum diatur`:** pastikan file `.env` ada, tidak berisi `CHANGE_ME`, dan jalankan perintah dari folder proyek.
- **Password bootstrap ditolak:** gunakan password awal minimal 12 karakter dan pastikan nama Admin/User berbeda.
- **Perubahan `.env` tidak mengubah akun yang sudah ada:** normal; akun hanya dibuat saat database kosong.
- **Port tidak tersedia:** ubah port host di `compose.yaml` atau hentikan aplikasi lain pada port yang sama.
- **Perlu melihat error container:** gunakan `docker compose logs -f web`.
- **Container berjalan tapi browser tidak tersambung:** pastikan Docker Desktop engine aktif, container sehat dengan `docker compose ps`, dan URL port sesuai mapping.

## Dependensi dan tampilan

Versi dependensi utama Python dipatok di `requirements.txt`; pip memasang dependensi transitif yang dibutuhkan oleh versi tersebut. Tampilan menggunakan Bootstrap 5.3.9 CSS lokal di `inventory_app/static/vendor/bootstrap.min.css` dan stylesheet proyek `inventory_app/static/css/app.css`. Lisensi MIT Bootstrap disertakan di `LICENSES/Bootstrap-MIT.txt`. Perbarui file tersebut dari rilis resmi saat memperbarui versinya.
