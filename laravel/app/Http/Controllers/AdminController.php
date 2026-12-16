<?php

namespace App\Http\Controllers;

use App\Support\Komisi;
use App\Support\Otp;
use App\Support\Respon;
use Illuminate\Database\QueryException;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

class AdminController
{
    public function daftar()
    {
        $rows = DB::select("
            SELECT u.id, u.username, u.email, u.nama, u.role, u.aktif, DATE_FORMAT(u.dibuat, '%Y-%m-%dT%H:%i:%s') AS dibuat,
                   COUNT(h.id) AS tryout, MAX(h.total) AS terbaik
            FROM users u LEFT JOIN tryout_hasil h ON h.user_id = u.id
            GROUP BY u.id, u.username, u.email, u.nama, u.role, u.aktif, u.dibuat ORDER BY u.role, u.nama");

        return Respon::ok(array_map(fn ($u) => [
            'id' => (int) $u->id, 'username' => $u->username, 'email' => $u->email, 'nama' => $u->nama, 'role' => $u->role, 'aktif' => (bool) $u->aktif,
            'dibuat' => $u->dibuat, 'tryout' => (int) $u->tryout, 'terbaik' => $u->terbaik === null ? null : (int) $u->terbaik,
        ], $rows));
    }

    /** @return string pesan galat, kosong bila valid */
    private function cek(array $f, bool $baru): string
    {
        $nama = trim((string) ($f['nama'] ?? ''));
        $pass = (string) ($f['password'] ?? '');

        return match (true) {
            $baru && ! preg_match('/^[a-z0-9._]{3,50}$/', $f['username']) => 'Username 3-50 karakter: huruf kecil, angka, titik, atau garis bawah',
            $nama === '' || mb_strlen($nama) > 100 => 'Nama wajib diisi (maks. 100 karakter)',
            ! in_array($f['role'] ?? '', ['admin', 'user', 'agen'], true) => 'Peran harus admin, user, atau agen',
            ($baru || $pass !== '') && mb_strlen($pass) < 8 => 'Password minimal 8 karakter',
            default => '',
        };
    }

    /** Email opsional: null bila kosong, false bila tidak valid. */
    private function email(array $f): string|false|null
    {
        $v = trim((string) ($f['email'] ?? ''));

        return $v === '' ? null : (Otp::email($v) ?? false);
    }

    private function hash(string $p): string
    {
        return password_hash($p, PASSWORD_BCRYPT, ['cost' => 10]);
    }

    public function tambah(Request $r)
    {
        $f = AuthController::body($r);
        $email = $this->email($f);
        if ($email === false) {
            return Respon::gagal(400, 'Format email tidak valid');
        }
        if (($f['role'] ?? '') === 'user' && ! $email) {
            return Respon::gagal(400, 'Email wajib diisi: peserta masuk pakai email');
        }
        if ($email && DB::table('users')->where('email', $email)->exists()) {
            return Respon::gagal(409, 'Email sudah dipakai akun lain');
        }
        // peserta cukup email; username dibuat dari email seperti pendaftaran online
        $f['username'] = strtolower(trim((string) ($f['username'] ?? '')));
        if ($f['username'] === '' && $email) {
            $f['username'] = DaftarController::usernameDari($email);
        }
        if ($msg = $this->cek($f, true)) {
            return Respon::gagal(400, $msg);
        }
        // pendaftaran manual (via WA) dengan kode referal: dicatat sebagai pesanan lunas agar komisi agen & laporan ikut jalan
        $kode = strtoupper(trim((string) ($f['referal'] ?? '')));
        $agen = null;
        if ($kode !== '') {
            if ($f['role'] !== 'user') {
                return Respon::gagal(400, 'Kode referal hanya untuk peserta');
            }
            $agen = DB::table('agen')->join('users', 'users.id', '=', 'agen.user_id')
                ->where('agen.kode', $kode)->where('users.aktif', 1)->select('agen.*')->first();
            if (! $agen) {
                return Respon::gagal(400, 'Kode referal tidak valid');
            }
        }
        try {
            DB::transaction(function () use ($f, $agen, $email) {
                $hash = $this->hash($f['password']);
                $uid = DB::table('users')->insertGetId([
                    'username' => $f['username'], 'email' => $email, 'nama' => trim($f['nama']), 'password_hash' => $hash, 'role' => $f['role'], 'dibuat' => now(),
                ]);
                if (! $agen) {
                    return;
                }
                $harga = config('cpns.harga');
                $diskon = config('cpns.diskon_referal');
                $pid = DB::table('pesanan')->insertGetId([
                    'order_id' => 'MANUAL-'.now()->format('ymdHis').'-'.bin2hex(random_bytes(3)), 'username' => $f['username'], 'email' => $email, 'nama' => trim($f['nama']),
                    'password_hash' => $hash, 'agen_id' => $agen->user_id, 'harga' => $harga, 'diskon' => $diskon, 'bayar' => $harga - $diskon,
                    'status' => 'lunas', 'metode' => 'manual', 'biaya_gateway' => 0, 'user_id' => $uid, 'dibuat' => now(), 'dibayar' => now(),
                ]);
                DB::table('komisi')->insert([
                    'agen_id' => $agen->user_id, 'pesanan_id' => $pid, 'jumlah' => Komisi::hitung($agen->komisi_tipe, (int) $agen->komisi_nilai, $harga - $diskon, 0),
                    'tersedia_pada' => now()->addDays(config('cpns.tahan_hari')), 'dibuat' => now(),
                ]);
            });
        } catch (QueryException $e) {
            return ($e->errorInfo[1] ?? 0) === 1062 ? Respon::gagal(409, 'Username atau email sudah dipakai') : throw $e;
        }

        return Respon::ok(['username' => $f['username']]);
    }

    public function ubah(Request $r, string $id)
    {
        if (! ctype_digit($id)) {
            return Respon::gagal(400, 'ID tidak valid');
        }
        $f = AuthController::body($r);
        if ($msg = $this->cek($f, false)) {
            return Respon::gagal(400, $msg);
        }
        $email = $this->email($f);
        if ($email === false) {
            return Respon::gagal(400, 'Format email tidak valid');
        }
        if ($email && DB::table('users')->where('email', $email)->where('id', '!=', $id)->exists()) {
            return Respon::gagal(409, 'Email sudah dipakai akun lain');
        }
        $aktif = ! array_key_exists('aktif', $f) || $f['aktif'] === null || (bool) $f['aktif'];
        if ((int) $id === $r->attributes->get('user')['id'] && (! $aktif || $f['role'] !== 'admin')) {
            return Respon::gagal(400, 'Tidak bisa menonaktifkan atau menurunkan peran akun sendiri');
        }
        $lama = DB::table('users')->where('id', $id)->first();
        if (! $lama) {
            return Respon::gagal(404, 'Pengguna tidak ditemukan');
        }
        $punyaAgen = DB::table('agen')->where('user_id', $id)->exists();

        // peran agen butuh baris agen (kode referal + komisi); keluar dari peran agen hanya boleh bila belum ada uang yang tercatat
        $agen = null;
        if ($f['role'] === 'agen' && ! $punyaAgen) {
            $kode = strtoupper(trim((string) ($f['kode'] ?? '')));
            $k = (new AdminAgenController)->komisi($f);
            if (! preg_match('/^[A-Z0-9]{4,12}$/', $kode)) {
                return Respon::gagal(400, 'Kode referal 4-12 karakter: huruf dan angka');
            }
            if (is_string($k)) {
                return Respon::gagal(400, $k);
            }
            $agen = ['user_id' => (int) $id, 'kode' => $kode, 'komisi_tipe' => $k[0], 'komisi_nilai' => $k[1]];
        }
        if ($f['role'] !== 'agen' && $punyaAgen) {
            if (DB::table('komisi')->where('agen_id', $id)->exists() || DB::table('pencairan')->where('agen_id', $id)->exists()) {
                return Respon::gagal(409, 'Agen ini sudah punya komisi atau pencairan, perannya tidak bisa diubah. Nonaktifkan saja akunnya.');
            }
        }

        try {
            DB::transaction(function () use ($id, $f, $aktif, $agen, $punyaAgen, $email) {
                DB::table('users')->where('id', $id)->update(['nama' => trim($f['nama']), 'role' => $f['role'], 'aktif' => $aktif] + ($email ? ['email' => $email] : []));
                if ($agen) {
                    DB::table('agen')->insert($agen);
                } elseif ($f['role'] !== 'agen' && $punyaAgen) {
                    DB::table('agen')->where('user_id', $id)->delete();
                }
            });
        } catch (\Illuminate\Database\QueryException $e) {
            if (($e->errorInfo[1] ?? 0) === 1062) {
                return Respon::gagal(409, 'Kode referal sudah dipakai');
            }
            throw $e;
        }
        if (($f['password'] ?? '') !== '') {
            // ganti password oleh admin juga mengakhiri sesi lama pengguna itu
            DB::table('users')->where('id', $id)->update(['password_hash' => $this->hash($f['password']), 'session_id' => null, 'sesi_exp' => null]);
        }

        return Respon::ok();
    }

    public function hapus(Request $r, string $id)
    {
        if (! ctype_digit($id)) {
            return Respon::gagal(400, 'ID tidak valid');
        }
        if ((int) $id === $r->attributes->get('user')['id']) {
            return Respon::gagal(400, 'Tidak bisa menghapus akun sendiri');
        }
        DB::table('users')->where('id', $id)->delete();

        return Respon::ok();
    }
}
