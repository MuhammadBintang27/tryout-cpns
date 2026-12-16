<?php

namespace App\Http\Controllers;

use App\Support\Bank;
use App\Support\Komisi;
use App\Support\Google;
use App\Support\Midtrans;
use App\Support\Otp;
use App\Support\Respon;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Log;
use Throwable;

/** Pendaftaran berbayar: pesanan dibuat dulu, akun baru dibuat saat Midtrans menyatakan lunas. */
class DaftarController
{
    /** Info publik untuk halaman produk. Jumlah soal di-cache 1 jam: endpoint ini terbuka dan bank.json 3 MB mahal diparse tiap kunjungan. */
    public function paket()
    {
        $soal = Cache::remember('stat_bank', 3600, function () {
            $b = Bank::get();
            $o = [];
            foreach (Bank::KATEGORI as $k) {
                $o[$k] = array_sum(array_map(fn ($m) => count($m['soal']), $b->materi[$k] ?? []));
            }

            return $o + ['total' => array_sum($o), 'paket' => $b->jumlahPaket()];
        });

        return Respon::ok(['harga' => config('cpns.harga'), 'hargaCoret' => config('cpns.harga_coret'), 'diskonReferal' => config('cpns.diskon_referal'), 'googleClientId' => config('cpns.google_client_id'), 'soal' => $soal]);
    }

    public function daftar(Request $r)
    {
        $f = AuthController::body($r);
        $username = strtolower(trim((string) ($f['username'] ?? '')));
        $nama = trim((string) ($f['nama'] ?? ''));
        $pass = (string) ($f['password'] ?? '');
        $kode = strtoupper(trim((string) ($f['kode'] ?? '')));
        // Kode rahasia untuk tes bayar nominal kecil; hanya aktif selama KODE_TES terisi di .env server.
        $tes = config('cpns.kode_tes') !== '' && hash_equals(config('cpns.kode_tes'), $kode);
        // sandbox = pembayaran bohongan: pendaftaran publik ditutup sampai Midtrans produksi (pemilik tetap bisa uji pakai KODE_TES)
        if (! config('cpns.midtrans.production') && ! $tes) {
            return Respon::gagal(403, 'Pendaftaran online belum dibuka, silakan daftar lewat WhatsApp');
        }
        $g = ! empty($f['google']) ? Google::verifikasi($f['google']) : null;

        if (! empty($f['google']) && ! $g) {
            return Respon::gagal(400, 'Login Google kedaluwarsa, klik tombol Google lagi');
        }
        if ($g) {
            // email sudah diverifikasi Google: tanpa OTP dan password; username dibuat otomatis, masuk lewat Google atau email
            $email = $g['email'];
            $nama = $nama !== '' ? $nama : $g['name'];
            $pass = bin2hex(random_bytes(16));
            $username = self::usernameDari($email);
        } else {
            $email = Otp::email($f['email'] ?? null);
            if (! $email) {
                return Respon::gagal(400, 'Email tidak valid');
            }
            if (! is_string($f['otp'] ?? null) || ! Otp::benar('daftar', $email, $f['otp'])) {
                return Respon::gagal(400, 'Kode verifikasi email salah atau sudah kedaluwarsa');
            }
            // form daftar tidak lagi meminta username: dibuat dari email, masuknya pakai email
            $username = $username !== '' ? $username : self::usernameDari($email);
        }
        if (! preg_match('/^[a-z0-9._]{3,50}$/', $username)) {
            return Respon::gagal(400, 'Username 3-50 karakter: huruf kecil, angka, titik, atau garis bawah');
        }
        if ($nama === '' || mb_strlen($nama) > 100) {
            return Respon::gagal(400, 'Nama wajib diisi (maks. 100 karakter)');
        }
        if (mb_strlen($pass) < 8) {
            return Respon::gagal(400, 'Password minimal 8 karakter');
        }
        $terpakai = DB::table('users')->where('username', $username)->exists()
            || DB::table('pesanan')->where('username', $username)->where('status', 'pending')->where('dibuat', '>', now()->subDay())->exists();
        if ($terpakai) {
            return Respon::gagal(409, 'Username sudah dipakai');
        }
        if (DB::table('users')->where('email', $email)->exists()) {
            return Respon::gagal(409, 'Email sudah terdaftar, silakan masuk');
        }

        $agen = null;
        if ($kode !== '' && ! $tes) {
            $agen = DB::table('agen')->join('users', 'users.id', '=', 'agen.user_id')
                ->where('agen.kode', $kode)->where('users.aktif', 1)->select('agen.user_id', 'users.username')->first();
            if (! $agen) {
                return Respon::gagal(400, 'Kode referal tidak valid');
            }
            if ($agen->username === $username) {
                return Respon::gagal(400, 'Kode referal tidak bisa dipakai sendiri');
            }
        }

        $harga = $tes ? config('cpns.harga_tes') : config('cpns.harga');
        $diskon = $agen ? config('cpns.diskon_referal') : 0;
        $bayar = $harga - $diskon;
        $orderId = 'CPNS-'.now()->format('ymdHis').'-'.bin2hex(random_bytes(3));
        $id = DB::table('pesanan')->insertGetId([
            'order_id' => $orderId, 'username' => $username, 'email' => $email, 'nama' => $nama,
            'password_hash' => password_hash($pass, PASSWORD_BCRYPT, ['cost' => 10]),
            'agen_id' => $agen?->user_id, 'harga' => $harga, 'diskon' => $diskon, 'bayar' => $bayar, 'dibuat' => now(),
        ]);
        try {
            $snap = \App\Support\Midtrans::snap($orderId, $bayar, $nama);
        } catch (Throwable $e) {
            Log::error('Snap gagal: '.$e->getMessage());
            DB::table('pesanan')->where('id', $id)->delete();

            return Respon::gagal(502, 'Pembayaran belum bisa dibuat, coba lagi sebentar lagi');
        }
        Otp::hapus('daftar', $email); // dipakai setelah pesanan jadi, jadi kegagalan Snap tidak menghanguskan kode

        return Respon::ok([
            'orderId' => $orderId, 'snapToken' => $snap['token'], 'redirectUrl' => $snap['redirect_url'],
            'clientKey' => config('cpns.midtrans.client_key'), 'production' => config('cpns.midtrans.production'),
            'harga' => $harga, 'diskon' => $diskon, 'bayar' => $bayar,
        ]);
    }

    /** Username bebas dari bagian depan email; bentrok diberi angka acak. */
    public static function usernameDari(string $email): string
    {
        $dasar = substr(preg_replace('/[^a-z0-9._]/', '', explode('@', $email)[0]), 0, 40);
        $dasar = strlen($dasar) >= 3 ? $dasar : 'peserta';
        $u = $dasar;
        while (DB::table('users')->where('username', $u)->exists()
            || DB::table('pesanan')->where('username', $u)->where('status', 'pending')->where('dibuat', '>', now()->subDay())->exists()) {
            $u = $dasar.random_int(100, 99999);
        }

        return $u;
    }

    /** Dipolling halaman setelah popup Snap ditutup; hanya status, tanpa data pendaftar. */
    public function status(string $orderId)
    {
        $s = DB::table('pesanan')->where('order_id', $orderId)->value('status');
        if ($s === 'pending' && ($p = Midtrans::status($orderId))) {
            $this->terapkan($p);
            $s = DB::table('pesanan')->where('order_id', $orderId)->value('status');
        }

        return $s ? Respon::ok(['status' => $s]) : Respon::gagal(404, 'Pesanan tidak ditemukan');
    }

    /** Webhook Midtrans. Aman diulang: pesanan yang sudah lunas tidak diproses dua kali. */
    public function notifikasi(Request $r)
    {
        $p = json_decode($r->getContent(), true);
        Log::info('Webhook Midtrans: '.($p['order_id'] ?? '?').' '.($p['transaction_status'] ?? '?').' sig='.(is_array($p) && Midtrans::sahSignature($p) ? 'ok' : 'salah'));
        if (! is_array($p) || ! Midtrans::sahSignature($p)) {
            return Respon::gagal(403, 'Signature tidak valid');
        }

        return $this->terapkan($p);
    }

    /** Dipakai webhook dan pengecekan status: memajukan pesanan sesuai status Midtrans. Aman diulang. */
    private function terapkan(array $p)
    {
        return DB::transaction(function () use ($p) {
            $x = DB::table('pesanan')->where('order_id', $p['order_id'])->lockForUpdate()->first();
            if (! $x) {
                return Respon::gagal(404, 'Pesanan tidak ditemukan');
            }
            if ((int) round((float) $p['gross_amount']) !== (int) $x->bayar) {
                Log::error("Nominal tidak cocok untuk {$x->order_id}: {$p['gross_amount']} vs {$x->bayar}");

                return Respon::gagal(400, 'Nominal tidak cocok');
            }
            $metode = substr((string) ($p['payment_type'] ?? ''), 0, 30) ?: null;
            // e-wallet/QRIS membawa nama penyedia di "issuer"/"acquirer"; payment_type sudah cukup untuk tarif
            $ts = $p['transaction_status'] ?? '';
            $fraud = $p['fraud_status'] ?? 'accept';

            if (($ts === 'settlement' || ($ts === 'capture' && $fraud === 'accept')) && $x->status === 'pending') {
                $this->lunas($x, $metode);
            } elseif (in_array($ts, ['deny', 'cancel', 'failure'], true) && $x->status === 'pending') {
                DB::table('pesanan')->where('id', $x->id)->update(['status' => 'gagal', 'metode' => $metode]);
            } elseif ($ts === 'expire' && $x->status === 'pending') {
                DB::table('pesanan')->where('id', $x->id)->update(['status' => 'kedaluwarsa', 'metode' => $metode]);
            } elseif (in_array($ts, ['refund', 'partial_refund', 'chargeback'], true) && $x->status === 'lunas') {
                $this->refund($x);
            }

            return Respon::ok();
        });
    }

    private function lunas(object $x, ?string $metode): void
    {
        if (DB::table('users')->where('username', $x->username)->orWhere(fn ($q) => $x->email && $q->where('email', $x->email))->exists()) {
            // username/email diambil akun lain setelah pesanan dibuat (mis. admin): jangan menimpa, butuh penanganan manual
            Log::error("Pesanan {$x->order_id} lunas tapi username {$x->username} atau emailnya sudah ada");
            DB::table('pesanan')->where('id', $x->id)->update(['status' => 'perlu_cek', 'metode' => $metode, 'dibayar' => now()]);

            return;
        }
        $uid = DB::table('users')->insertGetId([
            'username' => $x->username, 'email' => $x->email, 'nama' => $x->nama, 'password_hash' => $x->password_hash, 'role' => 'user', 'dibuat' => now(),
        ]);
        $biaya = Midtrans::perkiraanBiaya($metode ?? 'default', (int) $x->bayar);
        DB::table('pesanan')->where('id', $x->id)->update([
            'status' => 'lunas', 'metode' => $metode, 'biaya_gateway' => $biaya, 'user_id' => $uid, 'dibayar' => now(),
        ]);
        if ($x->agen_id && ($a = DB::table('agen')->where('user_id', $x->agen_id)->first())) {
            DB::table('komisi')->insert([
                'agen_id' => $a->user_id, 'pesanan_id' => $x->id,
                'jumlah' => Komisi::hitung($a->komisi_tipe, (int) $a->komisi_nilai, (int) $x->bayar, $biaya),
                'tersedia_pada' => now()->addDays(config('cpns.tahan_hari')), 'dibuat' => now(),
            ]);
        }
    }

    /** Dana dikembalikan: akun pembeli dinonaktifkan, komisi yang belum diminta dibatalkan. */
    private function refund(object $x): void
    {
        DB::table('pesanan')->where('id', $x->id)->update(['status' => 'refund']);
        DB::table('users')->where('id', $x->user_id)->update(['aktif' => 0, 'session_id' => null, 'sesi_exp' => null]);
        DB::table('komisi')->where('pesanan_id', $x->id)->where('status', 'tertahan')->update(['status' => 'batal']);
        // komisi yang sudah 'diminta'/'dibayar' sengaja tidak disentuh: admin menyelesaikannya manual
    }
}
