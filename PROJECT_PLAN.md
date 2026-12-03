# PROJECT PLAN
## Sistem Inventaris Barang - Secure Containerized Application

**Status:** Implementasi awal dimulai; panduan setup/run ada di README.md  
**Target pengerjaan:** Localhost menggunakan Docker Desktop  
**Lokasi proyek:** `C:\Users\Lenovo\OneDrive\Documents\Codex\Projek UAS Cloud Computing\Sistem Inventaris`  
**Catatan:** Dokumen ini adalah rencana kerja. Kode awal aplikasi dan README.md sudah tersedia di folder proyek; lakukan pengujian dan finalisasi mengikuti tahapan di bawah.

---

## 1. Ringkasan Proyek

Proyek ini merencanakan aplikasi web sederhana untuk mencatat dan melihat barang inventaris. Aplikasi dibuat dengan Python dan Flask, menyimpan data pada SQLite, lalu dijalankan di dalam Docker Container. Pengguna harus login. Admin dapat mengelola data barang, sedangkan User hanya dapat melihat data. Pengerjaan juga mencakup security assessment, penerapan security hardening dasar, pengujian, dan dokumentasi hasil.

Tugas berfokus pada pemahaman hubungan source code, Dockerfile, image, container, dan aplikasi web serta pembuktian penerapan keamanan dasar. Aplikasi akan berjalan hanya di komputer pengembang dan diakses melalui browser pada `http://localhost:5000`.

### 1.1 Tujuan

1. Membuat aplikasi web inventaris dengan dashboard dan sedikitnya tiga fitur utama.
2. Menyimpan akun dan data barang dalam SQLite.
3. Membuat Dockerfile sendiri, memahami instruksi pentingnya, membangun image, dan menjalankan container.
4. Menerapkan login, role Admin/User, pembatasan hak akses, dan prinsip least privilege.
5. Menangani secret melalui environment variable dan tidak menanamkannya di source code atau image.
6. Mengidentifikasi sedikitnya lima risiko, menerapkan kontrol, lalu membuktikan hasilnya melalui pengujian.
7. Menghasilkan screenshot dan laporan sesuai instruksi UAS.

### 1.2 Batasan dan Asumsi

- Penggunaan hanya untuk demonstrasi UAS pada satu komputer, dengan Docker Desktop, VS Code, dan browser.
- Aplikasi diakses melalui loopback/localhost; tidak dipublikasikan ke internet.
- Tidak menggunakan hosting, server cloud berbayar, domain, atau database server terpisah.
- Tidak melakukan penetration testing; pengujian dibatasi pada skenario kelas dan pemeriksaan konfigurasi.
- Tidak mengejar sistem production. Fokusnya adalah konsep security dasar yang dapat dijelaskan dan dibuktikan.
- Fitur dibatasi pada inventaris barang, autentikasi, kontrol role, dan pencatatan aktivitas dasar. Tidak ada transaksi pembelian, pemasok, barcode, multi-cabang, atau workflow persetujuan.
- Untuk menjaga lingkup tetap sederhana, User bersifat read-only dan pengelolaan akun melalui seed akun demo, bukan modul administrasi pengguna.

---

## 2. Ruang Lingkup dan Fitur

### 2.1 Fitur yang Direncanakan

| Fitur | Admin | User | Keterangan |
|---|---:|---:|---|
| Login dan logout | Ya | Ya | Username dan password; password tersimpan sebagai hash |
| Dashboard | Ya | Ya | Ringkasan jumlah jenis barang dan total stok |
| Melihat daftar barang | Ya | Ya | Tabel nama, kode, kategori, jumlah stok, dan lokasi |
| Mencari/filter barang | Ya | Ya | Pencarian sederhana berdasarkan nama, kode, atau kategori |
| Menambah barang | Ya | Tidak | Input divalidasi di server |
| Mengubah barang/stok | Ya | Tidak | Route dan aksi tulis dibatasi di server |
| Menghapus barang | Ya | Tidak | Konfirmasi pada antarmuka; pemeriksaan role tetap di server |
| Melihat aktivitas keamanan dasar | Ya | Tidak | Ringkasan aktivitas tanpa password, secret, atau token |

Tiga fitur inti untuk memenuhi kebutuhan aplikasi minimal adalah melihat daftar barang, menambahkan barang, dan mengubah atau menghapus barang. Dashboard, pencarian, serta login/RBAC mendukung demo dan penilaian keamanan.

### 2.2 Aturan Akses

- Semua halaman aplikasi selain login mengharuskan sesi login yang valid.
- Admin boleh membaca dan melakukan Create, Read, Update, Delete (CRUD) pada barang.
- User hanya boleh membaca dashboard dan daftar/detail barang.
- Pengecekan role dilakukan pada route dan permintaan perubahan data di server. Menyembunyikan tombol pada HTML saja tidak dianggap sebagai otorisasi.
- Permintaan tanpa sesi diarahkan ke login; permintaan User ke fungsi Admin ditolak dengan status akses yang sesuai (403) atau halaman penolakan.
- Pesan login gagal tidak mengungkap apakah username atau password yang salah.

---

## 3. Stack yang Dipilih

| Bagian | Pilihan | Penggunaan |
|---|---|---|
| Bahasa | Python | Logika aplikasi |
| Web backend | Flask | Routing, sesi, pemrosesan form |
| Database | SQLite | Data akun, barang, dan log aktivitas dasar |
| Frontend | HTML, CSS, Bootstrap | Halaman login, dashboard, dan tabel/form |
| Container | Docker Desktop | Build image dan menjalankan container lokal |
| Version control | Git | Riwayat perubahan; remote GitHub bersifat opsional |
| Browser/editor | Browser dan VS Code | Demo aplikasi dan pengembangan |

Dependensi Python dijaga sesedikit mungkin dan versinya ditentukan secara konsisten di `requirements.txt`. Gunakan password hashing Werkzeug/Flask yang tersedia pada stack, query SQLite berparameter, dan perlindungan CSRF untuk form yang mengubah data. Aset Bootstrap disimpan sebagai file statis lokal agar tampilan tidak membutuhkan koneksi browser ke CDN.

### 3.1 Rencana Secret dan Konfigurasi

- `SECRET_KEY` Flask disediakan saat container dijalankan melalui environment variable.
- Kredensial akun demo awal (jika proses seed membutuhkannya) diberikan melalui environment variable lokal, lalu disimpan hanya sebagai hash di SQLite. Jangan tulis password aktual di kode, Dockerfile, Git, log, atau dokumentasi.
- File `.env` lokal tidak di-commit dan dicantumkan pada `.gitignore` serta `.dockerignore`. `.env.example` hanya berisi nama variabel dan nilai placeholder, bukan secret.
- Secret diberikan saat runtime, bukan melalui Dockerfile `ENV`, `ARG`, maupun perintah build. Batasi dan samarkan nilainya saat mengambil bukti terminal.
- Untuk penggunaan lokal via HTTP, cookie sesi dikonfigurasi HttpOnly dan SameSite; atribut Secure hanya dapat diaktifkan bila memakai HTTPS. Pembatasan bind ke localhost menjadi pengaman tambahan dalam batas demo ini.

---

## 4. Desain Database

Database utama berupa satu file SQLite pada direktori data yang dipasang sebagai volume agar data bertahan setelah container dihentikan dan dibuat ulang. File database tidak ditempatkan di folder static atau disajikan sebagai file web.

### 4.1 Tabel `users`

| Kolom | Tipe | Aturan/Rasional |
|---|---|---|
| id | INTEGER | Primary key |
| username | TEXT | Wajib dan unik |
| password_hash | TEXT | Hash password, bukan password asli |
| role | TEXT | Wajib; nilai dibatasi ke `admin` atau `user` |
| is_active | INTEGER | Status akun aktif/nonaktif |
| created_at | TEXT | Waktu pembuatan akun |

### 4.2 Tabel `items`

| Kolom | Tipe | Aturan/Rasional |
|---|---|---|
| id | INTEGER | Primary key |
| item_code | TEXT | Wajib dan unik |
| name | TEXT | Wajib |
| category | TEXT | Kategori sebagai teks sederhana agar tidak perlu tabel relasi tambahan |
| quantity | INTEGER | Wajib, tidak boleh negatif |
| location | TEXT | Lokasi penyimpanan |
| description | TEXT | Opsional |
| created_at | TEXT | Waktu pembuatan |
| updated_at | TEXT | Waktu pembaruan terakhir |

### 4.3 Tabel `audit_logs` (Minimum)

| Kolom | Tipe | Aturan/Rasional |
|---|---|---|
| id | INTEGER | Primary key |
| user_id | INTEGER | Foreign key ke `users.id`, boleh kosong untuk kejadian anonim |
| event_type | TEXT | Contoh: login berhasil/gagal, akses ditolak, item dibuat/diubah/dihapus |
| target_type | TEXT | Jenis objek, misalnya `item` |
| target_id | INTEGER | ID objek bila ada |
| created_at | TEXT | Waktu kejadian |

Log hanya mencatat metadata secukupnya. Jangan catat password, `SECRET_KEY`, isi cookie/session, atau kredensial. Untuk demo kecil, pencatatan aktivitas aplikasi ke file/container stdout dan tabel log dapat dibuat minimal; hindari menjadikan log sebagai subsistem besar.

---

## 5. Struktur Folder yang Diusulkan

```text
Sistem Inventaris/
├── app.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
├── .gitignore
├── .env.example
├── README.md
├── inventory_app/
│   ├── __init__.py
│   ├── config.py
│   ├── db.py
│   ├── auth.py
│   ├── inventory.py
│   ├── security.py
│   ├── templates/
│   │   ├── base.html
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   ├── items.html
│   │   ├── item_form.html
│   │   └── access_denied.html
│   └── static/
│       ├── css/
│       └── js/
├── data/
│   └── .gitkeep
├── docs/
│   ├── PROJECT_PLAN.md
│   ├── security-assessment.md
│   ├── test-results.md
│   └── screenshots/
└── report/
    └── laporan-uas.pdf
```

File database aktual dan file `.env` tidak dimasukkan ke repository atau Docker image. Folder `data/` dipakai sebagai lokasi mount volume lokal. `.dockerignore` harus mengecualikan setidaknya `.env`, `.git`, cache Python, file database lokal, file virtual environment, screenshot/laporan yang tidak dibutuhkan runtime, serta file sementara.

---

## 6. Arsitektur dan Alur Request

### 6.1 Komponen

- **Browser:** mengirim permintaan HTTP ke `localhost:5000`.
- **Port mapping Docker:** meneruskan port host 5000 ke port aplikasi dalam container. Bind host direncanakan ke `127.0.0.1` agar layanan hanya tersedia di komputer lokal.
- **Flask:** memvalidasi form, sesi login, role, dan aturan fitur.
- **SQLite:** menyimpan hash akun, data barang, serta aktivitas dasar pada volume data.
- **Docker Image/Container:** image berisi runtime Python, dependensi yang diperlukan, dan source aplikasi; container berjalan dengan user non-root.

### 6.2 Alur Request

1. Browser meminta halaman login melalui localhost.
2. Flask memeriksa kredensial terhadap hash akun pada SQLite.
3. Jika valid, Flask membuat sesi dengan konfigurasi cookie yang sesuai dan mencatat hasil login tanpa menyimpan credential.
4. Untuk setiap halaman terlindungi, Flask memverifikasi sesi; untuk route Admin, Flask memverifikasi role pada server.
5. Route inventory memvalidasi input, lalu melakukan query SQLite berparameter. Perubahan data hanya diterima dari Admin dan form tervalidasi/CSRF.
6. Flask mengembalikan HTML ke browser dan mencatat aktivitas penting tanpa secret.
7. Data SQLite ditulis ke volume lokal sehingga tetap ada ketika container diganti.

```text
Browser (127.0.0.1:5000)
          │ HTTP
          ▼
Port mapping Docker ──► Flask app (non-root)
                            │
                 autentikasi + otorisasi
                            │
                            ▼
                  SQLite pada volume lokal
```

---

## 7. Rencana Security Assessment

Assessment dilakukan setelah versi dasar aplikasi dan container berjalan, sebelum kontrol hardening dinilai selesai. Temuan di bawah adalah risiko awal yang harus diperiksa dalam desain dan implementasi. Jangan sengaja membuka layanan rentan ke jaringan atau internet. Setiap temuan dicatat dengan asset, threat, vulnerability, risk, security control, dan status, sesuai format audit matrix UAS.

| No. | Asset | Threat | Vulnerability/risiko awal yang dinilai | Risk | Security control yang direncanakan | Status target |
|---:|---|---|---|---|---|---|
| 1 | Akun pengguna | Credential theft / akses tanpa izin | Belum ada authentication atau endpoint terlindungi | High | Login, hash password, sesi, logout | Fixed dan diuji |
| 2 | Fungsi administrasi | Penyalahgunaan perubahan data | Semua pengguna memiliki akses sama; role tidak dicek server-side | High | RBAC Admin CRUD / User read-only; cek di setiap route | Fixed dan diuji |
| 3 | Kredensial aplikasi | Kebocoran source/repository/image | Secret atau password ditulis langsung di source code atau dimasukkan saat build | High | Environment variable saat runtime; abaikan file secret; pemeriksaan source/image | Fixed dan diperiksa |
| 4 | Password akun | Pengambilalihan akun bila database bocor | Password disimpan sebagai teks biasa atau hash lemah | High | Hash password Werkzeug; jangan pernah log password; validasi login | Fixed dan diuji |
| 5 | Container | Dampak membesar bila aplikasi dieksploitasi | Proses container berjalan sebagai root | Medium/High | Buat user non-root dan verifikasi UID runtime | Fixed dan dibuktikan |
| 6 | Database inventaris | Akses/eksfiltrasi data | File DB berada di static/image atau bisa diunduh lewat HTTP; izin terlalu luas | High | Simpan pada volume data, jangan sajikan via route, batasi izin file/user | Fixed dan diuji |
| 7 | Data aplikasi | Modifikasi query/akses data | Input disisipkan langsung ke SQL atau validasi server kurang | High | Query berparameter, validasi tipe/rentang, uji input berbahaya dengan aman | Fixed dan diuji |
| 8 | Image dan dependensi | Eksploitasi komponen rentan | Base image/dependensi lama atau tidak diperiksa | Medium | Gunakan image minimal yang masih didukung, pin versi dependensi, perbarui dan scan bila tersedia | Ditinjau; scan bila tersedia |

Risk level awal digunakan untuk menentukan prioritas, bukan klaim bahwa insiden telah terjadi. Setelah kontrol diterapkan, isi status aktual dengan bukti pemeriksaan. Jangan menandai `Fixed` sebelum hasilnya diverifikasi. Penilaian risiko bisa memakai skala sederhana High/Medium/Low dan menjelaskan alasan kemungkinan serta dampak pada laporan.

---

## 8. Security Controls dan Hardening

### 8.1 Authentication dan Authorization

- Gunakan password hash melalui mekanisme yang disediakan Werkzeug; jangan simpan password asli.
- Terapkan halaman login/logout, sesi yang ditandatangani oleh `SECRET_KEY`, dan pesan error generik.
- Terapkan decorator/helper autentikasi dan pemeriksaan role di server.
- User tidak dapat melakukan operasi Admin dengan mengetik URL langsung atau mengirim POST secara manual.
- Tambahkan perlindungan CSRF pada form yang mengubah data.

### 8.2 Least Privilege dan Data

- User hanya memiliki izin baca; Admin memiliki izin yang dibutuhkan untuk pengelolaan inventaris.
- Aplikasi hanya membuka route dan port yang diperlukan; container berjalan non-root.
- Validasi input di server, gunakan query SQLite berparameter dan constraint database untuk kode barang unik serta jumlah stok tidak negatif.
- Database berada di volume lokal yang tidak masuk image dan tidak terekspos sebagai aset web.
- Log hanya aktivitas minimum yang berguna untuk demonstrasi; tidak memuat secret atau credential.

### 8.3 Secret dan Container

- Gunakan environment variable runtime untuk `SECRET_KEY` dan konfigurasi bootstrap akun.
- Tambahkan `.env` ke `.gitignore` dan `.dockerignore`; jangan menyalin file secret ke image.
- Gunakan base image Python slim yang masih didukung; perbarui patch image dan tinjau/pin versi dependensi secara konsisten.
- Buat user non-root pada Dockerfile dan verifikasi user container saat berjalan.
- Terapkan `.dockerignore` untuk mengecilkan build context dan mencegah file sensitif/lokal masuk ke image.
- Jangan expose port ke interface jaringan luar; jalankan mapping host pada `127.0.0.1:5000`.
- Lakukan vulnerability scan terhadap image/dependensi jika alat yang tersedia mendukungnya; catat nama alat, waktu, ringkasan hasil, dan keterbatasan. Scan tidak menggantikan pembaruan atau analisis.

---

## 9. Tahapan Implementasi

| Tahap | Pekerjaan | Hasil yang harus tersedia | Kriteria selesai |
|---|---|---|---|
| 0. Persiapan | Buat struktur proyek dan Git lokal; pastikan Docker Desktop dan Python tersedia; catat kebutuhan UAS | Folder kerja, repository lokal opsional, daftar kebutuhan | Lokasi kerja sesuai dan ruang lingkup disepakati |
| 1. Build aplikasi dasar | Buat app Flask, template, dashboard, SQLite, CRUD barang, akun demo dan role | Aplikasi berjalan lokal untuk pengembangan | Admin dapat CRUD; User dapat membaca; data tervalidasi |
| 2. Containerize | Tulis Dockerfile sendiri, requirements, .dockerignore; build image dan jalankan container dengan volume data | Image dan container lokal | Aplikasi dapat diakses di localhost; data tetap ada setelah container restart |
| 3. Security assessment | Tinjau aplikasi/container terhadap temuan awal; isi audit matrix dengan status awal dan prioritas | Matrix minimal 5 temuan dan catatan bukti awal | Asset, threat, vulnerability, risk, control, status tercatat |
| 4. Security hardening | Terapkan auth, RBAC, least privilege, secret runtime, non-root, image/dependency hygiene, file ignore, validasi, dan log minimal | Versi aplikasi/container yang diperkeras | Kontrol dapat ditelusuri ke satu atau lebih temuan assessment |
| 5. Security testing | Jalankan skenario fungsional dan keamanan pada container; dokumentasikan expected vs actual | Tabel hasil pengujian dan bukti screenshot | Sedikitnya 5 skenario sukses; kegagalan akses/credential ditolak sesuai harapan |
| 6. Dokumentasi dan finalisasi | Ambil screenshot, lengkapi README, assessment matrix, analisis Zero Trust dan laporan PDF | Source, dokumentasi, bukti, laporan maksimal 10–15 halaman | Semua item deliverable UAS tersedia dan bisa didemonstrasikan |

Urutan ini menjaga prinsip tugas: **Build → Containerize → Test → Secure → Document**. Uji alur dasar lebih dulu, lalu dokumentasikan temuan dan bukti perbaikan; jangan menganggap fitur aman hanya karena tombolnya tidak tampak di UI.

---

## 10. Skenario Pengujian Keamanan dan Fungsional

Catat setiap pengujian dengan ID, prasyarat, langkah ringkas, hasil yang diharapkan, hasil aktual, status lulus/gagal, dan screenshot/bukti. Jalankan terhadap aplikasi lokal.

| ID | Skenario | Hasil yang diharapkan | Bukti yang disimpan |
|---|---|---|---|
| T1 | Admin memasukkan username/password benar | Login berhasil dan dashboard tampil | Screenshot login berhasil |
| T2 | Username benar dengan password salah | Login ditolak; pesan tidak membocorkan detail akun | Screenshot login gagal |
| T3 | User membuka route Admin secara langsung | Akses ditolak (403/halaman penolakan); tidak ada perubahan data | Screenshot akses ditolak |
| T4 | User mencoba mengirim permintaan POST edit/hapus langsung | Server menolak; item dan stok tetap sama | Screenshot hasil/response dan catatan sebelum-sesudah |
| T5 | Periksa source code, konfigurasi Git, dan image untuk secret | Tidak ditemukan nilai secret aktual yang ter-commit/tertanam; nilai runtime tidak dicetak ke bukti | Screenshot pemeriksaan dengan nilai sensitif disamarkan |
| T6 | Periksa identitas proses dalam container | Aplikasi berjalan dengan user non-root | Screenshot terminal yang menunjukkan user/UID |
| T7 | Coba akses file database melalui URL dan input SQL khusus pada form pencarian | DB tidak dapat diunduh; query tetap berjalan sebagai pencarian biasa dan data tidak bocor/berubah | Screenshot respons dan catatan hasil |
| T8 | Akses halaman terlindungi tanpa login; uji logout lalu kembali ke halaman | Dialihkan/ditolak; sesi lama tidak lagi memberikan akses | Screenshot penolakan setelah logout |
| T9 | Kirim form perubahan tanpa token CSRF (jika perlindungan diterapkan) | Permintaan ditolak dan data tidak berubah | Hasil uji dan bukti response |
| T10 | Build dan jalankan image setelah update dependency; scan bila tersedia | Image dapat dibangun/dijalankan; hasil scan dicatat dan temuan kritis ditinjau | Screenshot build/scan dan versi yang diuji |

Untuk pengujian input SQL, gunakan input teks yang tidak merusak atau menghapus data. Tidak perlu melakukan eksploitasi lanjutan atau penetration testing karena bukan bagian tugas.

---

## 11. Screenshot Wajib

Ambil bukti dari versi akhir yang berjalan di container, dengan informasi sensitif disamarkan dan teks tetap terbaca.

1. Source code aplikasi.
2. Dockerfile.
3. Proses `docker build`.
4. Hasil `docker images`.
5. Hasil `docker ps`.
6. Aplikasi berjalan melalui browser.
7. Halaman login.
8. Login berhasil.
9. Login gagal.
10. Authorization/RBAC (perbedaan hak Admin dan User).
11. Akses yang ditolak.
12. Konfigurasi security container (khususnya user non-root dan mapping port).
13. Security assessment matrix.
14. Hasil security testing.

> Instruksi PDF menyebut screenshot source code aplikasi, Dockerfile, proses build, `docker images`, `docker ps`, aplikasi pada browser, login, authorization, konfigurasi keamanan, assessment matrix, dan hasil pengujian. Daftar di atas menggabungkan bukti yang berkaitan, tetapi pastikan setiap bukti tersebut benar-benar tercakup. Simpan file gambar pada `docs/screenshots/` dengan nama yang jelas, misalnya `01-source.png`, `02-dockerfile.png`, dan seterusnya.

---

## 12. Zero Trust Mini Analysis

Bagian laporan menjelaskan penerapan prinsip berikut sesuai instruksi UAS:

- **Authentication:** identitas diverifikasi melalui login sebelum fitur terlindungi dapat digunakan.
- **Authorization:** setiap request diperiksa berdasarkan role; login tidak otomatis memberi hak Admin.
- **Least privilege:** User hanya dapat membaca; akses CRUD hanya untuk Admin.
- **Verification:** validasi sesi, role, input, dan token CSRF dilakukan pada request, termasuk request langsung ke route.
- **Monitoring/logging:** aktivitas login, akses ditolak, dan perubahan data dicatat seperlunya tanpa merekam secret.

Alur ringkas: User → Authentication → Authorization → Least Privilege → Application → Database. Analisis juga harus menjawab pertanyaan UAS tentang beda authentication dan authorization, alasan RBAC, risiko hak Admin untuk semua user, risiko password hard-code, risiko root container, asset utama, minimal tiga threat, minimal tiga vulnerability, efektivitas security control, dan penerapan Zero Trust.

---

## 13. Kerangka Laporan

Target panjang laporan adalah 10–15 halaman, mengikuti batas pada instruksi UAS.

1. **BAB 1 — Pendahuluan:** latar belakang, tujuan, deskripsi Sistem Inventaris, batasan proyek.
2. **BAB 2 — Perancangan Aplikasi:** arsitektur/request flow, fitur dan role, desain database, struktur aplikasi.
3. **BAB 3 — Containerization:** Dockerfile dan fungsi `FROM`, `WORKDIR`, `COPY`, `RUN`, `EXPOSE`, `CMD`; build image; menjalankan container; alur source → image → container → browser.
4. **BAB 4 — Security Assessment:** asset, threat, vulnerability, penilaian risk, security audit matrix minimal lima baris, status dan bukti.
5. **BAB 5 — Security Hardening:** authentication, authorization/RBAC, least privilege, secret management, container security, Zero Trust mini analysis.
6. **BAB 6 — Pengujian:** metode dan skenario, hasil aktual, status pass/fail, screenshot, analisis hasil.
7. **BAB 7 — Kesimpulan:** hasil, keterbatasan, hal yang dipelajari, pengembangan selanjutnya.

README menjelaskan prasyarat, cara menyiapkan environment variable tanpa menampilkan secret, perintah build/run lokal, URL localhost, lokasi data, akun demo yang dibuat secara aman, serta ringkasan role. Jangan menaruh password demo aktual di repository publik.

---

## 14. Kesesuaian dengan Rubrik

| Komponen rubrik | Bobot | Rencana pemenuhan | Bukti utama |
|---|---:|---|---|
| Fungsionalitas aplikasi | 15% | Dashboard dan minimal tiga fitur utama; CRUD barang untuk Admin, read-only untuk User | Browser, skenario fitur |
| Dockerfile & containerization | 15% | Dockerfile dibuat sendiri dan instruksi penting dipahami | Dockerfile, build |
| Aplikasi berjalan dalam container | 10% | Jalankan image, map port lokal, persistensi volume SQLite | `docker ps`, browser, restart/persistensi |
| Security assessment | 15% | Identifikasi ≥5 temuan; asset/threat/vulnerability/risk/control/status | Assessment matrix |
| Authentication & Authorization | 15% | Login, logout, dua role, pemeriksaan route server-side | Login berhasil/gagal, RBAC, penolakan |
| Least Privilege & Secret Management | 10% | User read-only, Admin sesuai kebutuhan, secret runtime env, tak ada secret pada source/image | Hasil inspeksi yang disamarkan |
| Container Security | 10% | Non-root, image minimal dan diperbarui, .dockerignore, dependensi terjaga, scan bila tersedia | Dockerfile, identitas UID, build/scan |
| Pengujian & bukti | 5% | ≥5 pengujian dengan expected/actual dan bukti | Test matrix dan screenshot |
| Laporan & dokumentasi | 5% | Laporan 7 bab, maksimal 10–15 halaman, README, screenshot | PDF dan folder docs |
| **Total** | **100%** |  |  |

---

## 15. Kriteria Penerimaan Akhir

Proyek dianggap siap dikumpulkan jika seluruh poin berikut terpenuhi:

- [ ] Aplikasi inventaris memiliki dashboard dan sedikitnya tiga fitur utama berjalan.
- [ ] Aplikasi dapat di-build menjadi Docker Image dan dijalankan di Docker Container.
- [ ] Browser lokal dapat mengakses aplikasi melalui localhost; layanan tidak perlu di-host.
- [ ] Database SQLite tetap tersedia setelah container dihentikan dan dijalankan kembali.
- [ ] Login valid berhasil; password salah ditolak.
- [ ] Terdapat role Admin dan User; User tidak dapat melakukan operasi Admin, termasuk melalui request langsung.
- [ ] Password disimpan sebagai hash; secret diberikan melalui environment variable dan tidak tertanam di source/image/repository.
- [ ] Container berjalan sebagai non-root dan memakai `.dockerignore`.
- [ ] Base image dan dependensi ditinjau untuk pembaruan; scan dicatat jika alat tersedia.
- [ ] Assessment matrix memuat setidaknya lima baris dengan seluruh kolom yang diminta PDF.
- [ ] Sedikitnya lima skenario keamanan diuji dan hasil aktual dicatat.
- [ ] Semua screenshot wajib tersedia dan dapat dibaca.
- [ ] Laporan PDF mencakup tujuh bab yang diminta dan berada pada rentang 10–15 halaman.
- [ ] Mahasiswa mampu menjelaskan perbedaan authentication/authorization, RBAC, least privilege, pengelolaan secret, non-root container, temuan assessment, Zero Trust, dan alur Docker.

---

## 16. Constraints dan Keputusan Lingkup

Proyek tetap sederhana dan lokal. Docker Desktop yang telah dipasang dan diuji digunakan untuk menjalankan container; SQLite menghindari instalasi server database; Git membantu menyimpan riwayat perubahan dan GitHub hanya pilihan. Tidak ada langkah hosting, cloud, domain, atau penetration testing. Keberhasilan dinilai dari aplikasi yang berfungsi, container yang benar, kontrol keamanan yang dapat ditunjukkan, temuan yang dianalisis, pengujian yang tercatat, dan laporan yang lengkap.

