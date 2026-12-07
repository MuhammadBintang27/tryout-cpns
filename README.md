# Try Out SKD CPNS

Vue 3 + PrimeVue (frontend) dan Go Fiber + MySQL (backend), mengikuti pola POS Warkop.

- **Login**: tidak ada registrasi publik. Admin membuat akun di menu *Admin › Kelola Pengguna*.
  Admin pertama dibuat otomatis dari `ADMIN_USERNAME` / `ADMIN_PASSWORD` saat database belum punya admin.
- **Try Out**: 110 soal acak (TWK 30, TIU 35, TKP 45) merata dari semua materi, 100 menit, ragu-ragu, kirim otomatis
  saat waktu habis, nilai & passing grade (65/80/166), pembahasan tiap soal. Hasil tersimpan di database.
- **Belajar**: TWK/TIU/TKP → materi → soal satu per satu → "Lihat Pembahasan". Progres tersimpan di database.

Tabel MySQL (`users`, `tryout_hasil`, `progres_belajar`) dibuat otomatis saat server jalan; pakai database tersendiri.
Gambar soal (`/img`) hanya bisa dibuka setelah login.

## Jalan di komputer sendiri

```bash
cp backend/.env.example backend/.env   # isi DB_DSN, JWT_SECRET, ADMIN_*
cd frontend && npm install && npm run build
cd ../backend && go run ./cmd/server    # http://localhost:8090
```

Mode pengembangan: `go run ./cmd/server` di `backend/` + `npm run dev` di `frontend/` (proxy `/api` & `/img` ke :8090).

## Deploy (Dokploy)

Aplikasi tipe *Dockerfile* dari repo ini (Dockerfile di root), port container **8080**. Isi tab Environment:

```
DB_DSN=user:password@tcp(host-database:3306)/nama_database
JWT_SECRET=<string acak minimal 32 karakter>
ADMIN_USERNAME=admin
ADMIN_PASSWORD=<password admin pertama>
```

## Bank soal

`backend/data/` (bank.json + gambar WebP) dibuat dari PDF di `Soal/` dengan:

```bash
pip install pymupdf pillow
# CATATAN: soal gambar dari PDF sudah dihapus dari bank.json (backup: git cabang backup/berrel). Jangan jalankan extract.py
# kecuali ingin memulihkannya; ia menulis ulang bank.json dari PDF. Tanpa extract, generator di bawah dapat dijalankan langsung.
python tools/extract.py
python tools/soal_cerita.py   # wajib setelah extract: menambah materi TIU soal cerita numerik (soal teks)
python tools/tiu_md.py  # mengimpor 12 materi TIU teks dari .md (D:\Work\CPNS\TIU ...), jalankan SEBELUM persamaan_nilai.py
python tools/persamaan_nilai.py  # menambah TIU Persamaan Nilai (Part 2), 480 soal teks, dan menulis ulang pembahasan Persamaan Nilai (tiu03) ke gaya yang sama
python tools/twk_baru.py  # wajib setelah extract: menambah materi TWK soal teks (Pilar Negara Part 2, twk06)
python tools/twk_md.py  # menambah materi TWK twk01-05 dan TKP tkp01-06 (soal teks) dari file .md di D:\Work\CPNS
python tools/figural/buat.py  # membuat ulang TIU bergambar (tiu07/08/09/11: 50+50+50+60 soal) lewat kode; PDF ke Soal/TIU Baru
```

Soal & pembahasan ditampilkan sebagai gambar potongan PDF (tabel, rumus, dan figural tetap utuh). Kunci TWK/TIU
diambil dari "Jawaban: X" di pembahasan tiap soal; skor TKP dari tabel skor tiap opsi.
