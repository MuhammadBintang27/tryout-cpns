# MamahSuruhCPNS (try out SKD CPNS)

Vue 3 + PrimeVue (`frontend/`) dan Laravel 12 (`laravel/`). Backend Go di `backend/` hanya cadangan lama dan sumber `bank.json`/gambar soal (`backend/data`). Kerja di branch `main` (sama dengan `laravel`).

## Hosting (penting)

- **Live: Hostinger shared**, https://mamahsuruhcpns.my.id. Bukan VPS Dokploy. Dokploy (repo ini, branch `main`, trigger *On Tag*) hanya jalan kalau ada tag git baru dan menjalankan versi Go lama. Commit/push biasa tidak men-deploy apa pun.
- SSH: user `u528116865`, host `145.79.28.106`, port `65002`, pakai SSH key yang sudah ada di laptop. Akun yang sama dipakai situs lain (OCEAN, firmanparlindungan, presensi): **jangan sentuh** selain folder CPNS di bawah.
- App di server: `~/domains/mamahsuruhcpns.my.id/cpns` (`public_html` = symlink ke `cpns/public`). `.env` dan `storage/` hanya ada di server, tidak ikut deploy. Data soal di `cpns/data` (`DATA_DIR=data`).
- Laravel dijalankan tanpa `route:cache`/`config:cache` (rute memakai closure, `env()` dibaca langsung). Setelah ubah config/kode backend: `php artisan optimize:clear`.
- Composer di server tidak bisa diandalkan: `vendor/` dibundel dari laptop (`bash laravel/deploy/paket.sh`; langkah lengkap `laravel/deploy/DEPLOY.md`).

## Cara deploy (manual, tanpa git)

Jalankan dari Git Bash. Pakai path `/c/...` untuk `tar` (path `C:/...` dikira host remote).

```bash
R=u528116865@145.79.28.106; A='~/domains/mamahsuruhcpns.my.id/cpns'; T=/c/Users/<user>/AppData/Local/Temp/fe.tgz

# frontend: build lalu ganti isi public
cd frontend && npx vite build && tar czf "$T" -C dist . && scp -P 65002 "$T" $R:/tmp/fe.tgz
ssh -p 65002 $R "cd $A/public && rm -rf assets && tar xzf /tmp/fe.tgz && rm /tmp/fe.tgz"

# backend (file PHP/config): scp ke /tmp lalu mv ke tempatnya, lalu bersihkan cache
scp -P 65002 laravel/config/cpns.php $R:/tmp/cpns.php
ssh -p 65002 $R "cd $A && mv /tmp/cpns.php config/cpns.php && php artisan optimize:clear"

# data soal: kirim bank.json + img + rangkuman ke cpns/data (cadangkan bank.json dulu)
cd backend/data && tar czf "$T" bank.json img rangkuman && scp -P 65002 "$T" $R:/tmp/data.tgz
ssh -p 65002 $R "cd $A && cp data/bank.json ~/bank.json.sebelum && cd data && tar xzf /tmp/data.tgz && rm /tmp/data.tgz && cd .. && php artisan optimize:clear"
```

Migrasi DB baru: `php artisan migrate --force` di server. Cek hasil: `curl https://mamahsuruhcpns.my.id/api/paket` (harus 200).

## Jebakan

- **CDN Hostinger (hcdn)** menyimpan aset statis: favicon di-cache 7 hari (pakai `?v=N` saat diganti) dan `/img` wajib `private, no-store`, kalau tidak gambar soal berbayar bisa dibuka tanpa login.
- **Jangan `trustProxies('*')`**: Hostinger sudah mengisi IP asli, `X-Forwarded-For` bisa dipalsukan sehingga throttle bisa dilewati. Throttle diberi nama (`login`, `daftar`, `status`) karena throttle tanpa nama berbagi satu ember per IP.
- **Midtrans** (sandbox dulu; produksi setelah review bisnis): tiga kunci berbeda di `.env` server: `MIDTRANS_SERVER_KEY` (API, `SB-Mid-server-…`), `MIDTRANS_SIGNATURE_KEY` (verifikasi webhook, `Mid-server-…`), client key `Mid-client-…` (Snap). Ke produksi: ganti ketiganya + `MIDTRANS_PRODUCTION=true`. Webhook: `/api/midtrans/notifikasi` di dashboard Midtrans.
- Harga di `config/cpns.php` (`HARGA_PAKET` 47.000, `HARGA_CORET` hiasan, `DISKON_REFERAL` 2.000); tes `PembayaranTest` mengunci angka ini.
- Isi kontak bisnis (email/alamat) di `frontend/src/utils/bisnis.js` masih perlu dilengkapi sebelum aktivasi produksi Midtrans.
- Akun hosting berbagi 1 core dan batas koneksi MySQL dengan situs lain: jangan uji beban.
- Jika `bank.json` berubah: `go run ./cmd/exportpaket` di `backend`, simpan ke `laravel/resources/paket.json`, lalu deploy data + paket.json.
- Setelah mengekspor ulang `paket.json`, jalankan `python tools/ganti_analogi_paket.py` (Go tidak tahu penanda `tryout: false`, jadi Analogi Kata tiu12 kembali masuk). Metadata paket TIU (`kelompok`, `sub`, `tryout`) diisi `python tools/metadata_materi.py`; level soal `python tools/beri_level.py`.

## Aturan kerja

- Jangan ubah DB/server live (hapus data, reset) tanpa izin eksplisit pemilik; cadangkan dulu dengan `mysqldump` ke `~` (bukan folder web).
- Jangan tulis password/kunci ke repo atau chat. `.env` tidak ikut git.
- Commit tanpa baris `Co-Authored-By` dari Claude.
- Tes backend: `cd laravel && php vendor/bin/phpunit` (butuh MariaDB `cpns_phpunit`).
