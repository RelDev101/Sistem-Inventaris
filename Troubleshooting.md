# Troubleshooting dan Security Testing

Panduan ringkas untuk mengecek aplikasi dan menjawab pertanyaan saat presentasi proyek Sistem Inventaris Barang. Jalankan perintah Docker dari PowerShell pada folder proyek:

```powershell
Set-Location 'C:\Users\Lenovo\OneDrive\Documents\Codex\Projek UAS Cloud Computing\Sistem Inventaris'
```

Jangan tampilkan atau membagikan isi `.env`, password, `SECRET_KEY`, cookie sesi, atau token CSRF saat mengambil screenshot. Catat hasil yang benar-benar terlihat; contoh di bawah adalah hasil yang diharapkan, bukan hasil pengujian yang sudah dilakukan.

## Cek cepat untuk presentasi

### 1. Apakah container berjalan?

```powershell
docker compose ps
```

Container bernama `sistem-inventaris` seharusnya berstatus `Up` dan health check seharusnya `healthy`. Jika belum berjalan:

```powershell
docker compose up -d
docker compose ps
```

### 2. Bagaimana membuktikan aplikasi merespons?

```powershell
(Invoke-WebRequest -Uri 'http://127.0.0.1:5000/healthz').StatusCode
```

Status `200` berarti health endpoint merespons. URL aplikasi: `http://localhost:5000`. Ambil screenshot terminal atau buka `/healthz` di browser.

### 3. Bagaimana melihat error aplikasi?

```powershell
docker compose logs --tail 100 web
```

Untuk mengikuti log yang masuk secara langsung:

```powershell
docker compose logs -f web
```

Tekan `Ctrl+C` untuk berhenti mengikuti log. Log membantu mencari penyebab container gagal start atau request bermasalah. Jangan tampilkan data rahasia jika ada yang tidak sengaja tercatat.

### 4. Bagaimana membuktikan container berjalan non-root dan dibatasi?

```powershell
docker exec sistem-inventaris id
docker inspect sistem-inventaris --format 'User={{.Config.User}} ReadOnlyRootfs={{.HostConfig.ReadonlyRootfs}} CapDrop={{json .HostConfig.CapDrop}} SecurityOpt={{json .HostConfig.SecurityOpt}}'
```

Hasil yang diharapkan: UID/GID `10001`, `ReadOnlyRootfs=true`, `CapDrop=["ALL"]`, dan pengaturan `no-new-privileges`. Screenshot terminal ini dapat digunakan sebagai bukti konfigurasi keamanan container.

### 5. Apakah aplikasi hanya terbuka di komputer lokal?

```powershell
docker port sistem-inventaris
```

Pemetaan yang diharapkan untuk port 5000 adalah `127.0.0.1:5000`. Ini menunjukkan port host diikat ke loopback, bukan `0.0.0.0`. Periksa juga bagian `ports` pada `compose.yaml` yang berisi `127.0.0.1:5000:5000`.

### 6. Bagaimana mengecek RBAC Admin dan User?

1. Login sebagai User melalui browser.
2. Ketik langsung `http://127.0.0.1:5000/items/new` pada address bar.
3. Akses harus ditolak (umumnya status/halaman `403`). User tetap dapat membuka daftar dan detail barang.
4. Login sebagai Admin dan buka URL yang sama; Admin dapat mengakses form barang.

Ambil screenshot yang menunjukkan perbedaan hak akses. Gunakan akun demo, dan jangan tampilkan password.

### 7. Bagaimana mengecek perlindungan CSRF?

1. Login sebagai Admin dan buka form tambah barang.
2. Tekan `F12`, buka **Console**, lalu jalankan:

   ```javascript
   document.querySelector('input[name="csrf_token"]')?.remove()
   ```

3. Kirim form dengan data uji. Request tanpa token seharusnya ditolak (umumnya `400`) dan barang tidak tersimpan.
4. Jika barang tetap tersimpan, catat sebagai `FAIL`, hapus data uji setelahnya, dan jangan menyatakan kontrol ini lulus.

### 8. Bagaimana mengecek akses database dan input pencarian?

Coba URL berikut di browser:

```text
http://127.0.0.1:5000/inventory.db
http://127.0.0.1:5000/static/inventory.db
```

File database seharusnya tidak dapat diunduh (umumnya `404` atau `403`). Pada kotak pencarian inventaris, coba teks berikut sebagai input pencarian biasa:

```text
%' OR 1=1 --
```

Aplikasi seharusnya tidak menampilkan error SQL atau mengembalikan semua data karena input tersebut. Catat hasil aktual; jangan menyimpulkan aman hanya dari satu input.

### 9. Bagaimana membuktikan data tetap ada setelah container restart?

1. Buat satu barang uji dengan kode unik, misalnya `UJI-PERSIST-01`, dan pastikan barang itu muncul.
2. Restart service Compose:

   ```powershell
   docker compose restart web
   docker compose ps
   ```

3. Cari kode barang yang sama setelah aplikasi aktif kembali. Jika masih ada, data bertahan melewati restart container.
4. Ambil screenshot sebelum dan sesudah restart. Hapus barang uji setelah bukti diambil jika tidak dibutuhkan lagi.

Volume bernama `inventory-data` menyimpan database Docker. **Jangan gunakan `docker compose down -v`** saat menguji persistensi karena opsi `-v` menghapus volume beserta datanya.

### 10. Bagaimana mengecek dependensi dan status image?

```powershell
docker compose exec web python -m pip check
docker image ls sistem-inventaris:local
```

`pip check` memeriksa konflik dependensi Python; hasil `No broken requirements found.` berarti tidak ditemukan konflik versi oleh pemeriksaan tersebut. Perintah ini bukan pemindaian kerentanan. Untuk membangun image terbaru dari base image yang tersedia:

```powershell
docker compose build --pull
docker compose up -d
```

## Masalah umum saat demo

### Port 5000 sudah digunakan

Mode Docker dan Python tidak bisa memakai host port yang sama secara bersamaan. Untuk pindah dari Docker ke Python:

```powershell
docker compose stop web
python app.py
```

Setelah selesai mencoba Python, hentikan proses dengan `Ctrl+C`, lalu kembalikan mode Docker:

```powershell
docker compose up -d
```

Jika Docker gagal start, periksa `docker compose ps` dan `docker compose logs --tail 100 web`.

### Container tidak sehat atau tidak merespons

Periksa urutan status dan log berikut:

```powershell
docker compose ps
docker compose logs --tail 100 web
```

Pastikan Docker Desktop aktif, file `.env` sudah dibuat dan dikonfigurasi, dan port 5000 belum dipakai proses lain.

### Perubahan password di `.env` tidak berpengaruh

Akun awal dibuat ketika database pertama kali diinisialisasi. Mengubah nilai bootstrap di `.env` tidak mengganti akun yang sudah ada di database. Jangan menghapus volume sebagai cara reset kecuali memang ingin menghapus seluruh data inventaris.

## Catatan untuk menjawab pertanyaan dosen

- Jelaskan batasan proyek: aplikasi hanya untuk localhost, bukan layanan production atau deployment cloud.
- Bedakan bukti konfigurasi dari hasil uji: `compose.yaml` menunjukkan pengaturan, sedangkan `id`, `docker inspect`, dan percobaan role/CSRF memberi bukti runtime.
- Tulis PASS hanya jika perilaku yang diharapkan terlihat. Jika gagal atau belum diuji, catat hasilnya apa adanya dan jelaskan langkah tindak lanjut.
- Simpan screenshot terminal/browser dengan label seperti `T8-nonroot.png` atau `T11-persistensi.png`; pastikan rahasia tidak masuk gambar.

## File penting yang mungkin ditanyakan dosen

Gunakan tabel ini sebagai contekan lisan saat presentasi. Tunjukkan file terkait di editor bila diminta; jangan membuka `.env` di layar bersama.

| Pertanyaan | Jawaban singkat | File untuk ditunjukkan |
|---|---|---|
| Dari file mana aplikasi mulai dijalankan? | `app.py` memuat variabel lokal dan membuat aplikasi Flask; `inventory_app/__init__.py` mengatur konfigurasi aplikasi dan mendaftarkan route. | `app.py`, `inventory_app/__init__.py` |
| Di mana login dan pemeriksaan role dilakukan? | `auth.py` menangani login/logout dan memeriksa hash password. `security.py` menyediakan pemeriksaan login dan Admin; route barang memakai decorator Admin di server. | `inventory_app/auth.py`, `inventory_app/security.py`, `inventory_app/inventory.py` |
| Bagaimana password disimpan? | Password awal di-hash saat akun dibuat; tabel pengguna menyimpan `password_hash`, bukan password teks biasa. Saat login, hash diverifikasi. | `inventory_app/db.py`, `inventory_app/auth.py` |
| Di mana tabel dan query database dibuat? | `db.py` membuat tabel SQLite, membuka koneksi, membuat akun awal, dan mencatat aktivitas. `inventory.py` menjalankan query fitur inventaris dengan parameter. | `inventory_app/db.py`, `inventory_app/inventory.py` |
| Di mana lokasi database? | Mode Docker memakai `DATABASE_PATH=/data/inventory.db` pada named volume `inventory-data`. Mode Python lokal memakai `instance/inventory.db`. Volume bertahan saat container dihentikan atau dibuat ulang selama tidak dihapus. | `compose.yaml`, `inventory_app/db.py` |
| Bagaimana container dibatasi? | `Dockerfile` menetapkan user UID/GID `10001:10001`, dan Compose membatasi port ke loopback, membuat root filesystem read-only, menghapus capabilities, serta mencegah privilege escalation. | `Dockerfile`, `compose.yaml` |
| Mengapa aplikasi hanya untuk localhost? | Port host diikat ke `127.0.0.1:5000`; proyek ini demo lokal dan tidak memakai hosting atau domain. | `compose.yaml` |
| Bagaimana secret dijaga? | Nilai runtime diberikan lewat environment file. `.env` dikecualikan dari Git dan build context; `.env.example` hanya template. Password tidak ditampilkan atau dimasukkan ke image. | `.env.example`, `.gitignore`, `.dockerignore`, `compose.yaml` (jangan tampilkan `.env`) |
| Di mana CSRF dan header keamanan diatur? | Proteksi CSRF diaktifkan saat aplikasi dibuat; header keamanan dasar ditambahkan pada response. Form POST memakai token. | `inventory_app/__init__.py`, template form di `inventory_app/templates/` |
| Bagaimana container dicek sehat dan bagaimana log dilihat? | Health check memanggil `/healthz`; log aplikasi diarahkan ke output container agar bisa diperiksa dengan Compose. | `Dockerfile`, `inventory_app/__init__.py`, perintah `docker compose logs -f web` |
| File mana yang menjelaskan setup dan cara memakai aplikasi? | `README.md` berisi prasyarat, konfigurasi, cara menjalankan, akun awal, dan troubleshooting umum. `PROJECT_PLAN.md` menjelaskan rencana serta ruang lingkup proyek. | `README.md`, `PROJECT_PLAN.md` |

### Perintah cepat untuk melihat file

```powershell
Get-ChildItem
Get-Content .\compose.yaml
Get-Content .\Dockerfile
Get-Content .\inventory_app\security.py
Get-Content .\inventory_app\db.py
```

Saat demo, tunjukkan bagian yang relevan saja. Jangan menjalankan `Get-Content .\.env`, menempelkan isinya ke laporan, atau mengambil screenshot yang menampilkan credential.
