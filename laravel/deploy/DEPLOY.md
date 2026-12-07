# Deploy ke Hostinger (shared hosting)

Perkiraan 15–20 menit. Pola sama dengan app Laravel lain di akun ini: tarball → `scp` → artisan.

## 1. Di laptop

```bash
bash laravel/deploy/paket.sh      # hasil: cpns-app.tgz (kode + vendor) dan cpns-data.tgz (16 MB) di root repo
```

## 2. Di hPanel (sekali saja)

1. **Domain / subdomain** untuk CPNS (HTTPS/SSL otomatis dari hPanel). Midtrans meminta link web, jadi pastikan bisa dibuka publik.
2. **Database MySQL**: buat database, user, dan password. Catat nama ketiganya.
3. Cek **versi PHP** di hPanel (Advanced → PHP Configuration): minimal **8.2**.
4. Jangan menyentuh situs lain di akun ini (OCEAN, folder simoto/presensi, subdomain absen): hanya folder domain CPNS yang diubah.

## 3. Di server (SSH)

```bash
ls -la ~/domains/mamahsuruhpns.my.id/                # cek isi dulu, jangan menebak
mkdir -p ~/backups ~/domains/mamahsuruhpns.my.id/cpns && cd ~/domains/mamahsuruhpns.my.id/cpns
# dari laptop:  scp -P 65002 cpns-app.tgz cpns-data.tgz USER@HOST:~/cpns/
tar xzf cpns-app.tgz && tar xzf cpns-data.tgz        # data/ berisi bank.json, img/, rangkuman/
cp .env.example .env && nano .env                    # isi seperti di bawah
php artisan key:generate --force
php artisan migrate --force
php artisan cpns:admin                               # buat admin pertama dari ADMIN_USERNAME/ADMIN_PASSWORD
php artisan package:discover

# arahkan situs domain ke public/ (pola OCEAN: public_html adalah symlink ke <app>/public)
cd ~/domains/mamahsuruhpns.my.id && mv public_html public_html.bak && ln -s cpns/public public_html
```

`.env` yang harus diubah:

```
APP_ENV=production
APP_DEBUG=false
APP_URL=https://DOMAIN-KAMU            # dipakai untuk alamat kembali dari pembayaran
DB_HOST=localhost   DB_DATABASE=...   DB_USERNAME=...   DB_PASSWORD=...
CACHE_STORE=file    SESSION_DRIVER=array    QUEUE_CONNECTION=sync
DATA_DIR=data
ADMIN_USERNAME=...  ADMIN_PASSWORD=...          # hapus password dari .env setelah admin terbentuk
MIDTRANS_SERVER_KEY=...  MIDTRANS_CLIENT_KEY=...  MIDTRANS_PRODUCTION=false   # true hanya untuk key production
```

Jangan jalankan `route:cache` atau `config:cache`: rute memakai closure dan perintah admin membaca `.env` langsung.

## 4. Di dashboard Midtrans (Settings → Configuration)

- **Payment Notification URL**: `https://DOMAIN-KAMU/api/midtrans/notifikasi`
- **Finish / Unfinish / Error Redirect URL**: `https://DOMAIN-KAMU/daftar` (tetap di situs ini, sesuai syarat "halaman pembayaran tidak dialihkan ke website lain").

## 5. Cek setelah deploy

- Buka `https://DOMAIN-KAMU/` → halaman produk tampil, link Syarat, Refund, Kontak berfungsi.
- `https://DOMAIN-KAMU/api/paket` → `{"data":{"harga":45000,...}}`.
- Login sebagai admin, lalu coba daftar dengan akun uji dan bayar lewat simulator sandbox.

## Update berikutnya

Jalankan `paket.sh` lagi, kirim hanya `cpns-app.tgz` (kirim `cpns-data.tgz` bila soal berubah), lalu:

```bash
cd ~/cpns && mysqldump -u USER -p DB > ~/backups/cpns-$(date +%F).sql   # backup sebelum migrasi
php artisan down; tar xzf cpns-app.tgz; php artisan migrate --force; php artisan up
```

`.env` dan `storage/` tidak ikut tarball sehingga tidak tertimpa. Setelah memindahkan path, jalankan `php artisan optimize:clear`.

Catatan: akun ini berbagi 1 core CPU dan batas ~20 koneksi MySQL baru per detik dengan situs lain. Jangan deploy atau uji beban saat ada situs lain yang sedang dipakai ujian.
