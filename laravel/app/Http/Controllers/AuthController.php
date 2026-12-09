<?php

namespace App\Http\Controllers;

use App\Http\Middleware\WajibLogin;
use App\Support\Google;
use App\Support\Otp;
use App\Support\Respon;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

class AuthController
{
    /** Body JSON; kunci dibuat huruf kecil seperti decoder Go yang tidak peka huruf besar. */
    public static function body(Request $r): array
    {
        $b = json_decode($r->getContent(), true);

        return is_array($b) ? array_change_key_case($b) : [];
    }

    private function cookie(string $token)
    {
        return cookie(WajibLogin::COOKIE, $token, config('cpns.sesi_hari') * 1440, '/', null, app()->isProduction(), true, false, 'lax');
    }

    public function login(Request $r)
    {
        $b = self::body($r);
        $user = is_string($b['username'] ?? null) ? strtolower(trim($b['username'])) : '';
        $pass = is_string($b['password'] ?? null) ? $b['password'] : '';
        // username tidak boleh memuat "@", jadi tidak bisa bentrok dengan email
        $u = DB::table('users')->where('username', $user)->orWhere('email', $user)->first();
        if (! $u || ! password_verify($pass, $u->password_hash)) {
            return Respon::gagal(401, 'Username/email atau password salah');
        }

        return $this->masuk($u);
    }

    /** Masuk dengan Google: email dari token yang sudah diverifikasi harus sudah terdaftar (akun dibuat lewat pendaftaran berbayar). */
    public function google(Request $r)
    {
        $g = Google::verifikasi(self::body($r)['credential'] ?? null);
        if (! $g) {
            return Respon::gagal(401, 'Login Google gagal, coba lagi');
        }
        $u = DB::table('users')->where('email', $g['email'])->first();
        if (! $u) {
            return Respon::gagal(404, 'Email Google ini belum terdaftar. Daftar dulu, atau masuk pakai username jika akunmu lama.');
        }

        return $this->masuk($u);
    }

    private function masuk(object $u)
    {
        if (! $u->aktif) {
            return Respon::gagal(403, 'Akun dinonaktifkan, hubungi admin');
        }
        $token = bin2hex(random_bytes(32));
        DB::table('users')->where('id', $u->id)->update([
            'session_id' => hash('sha256', $token),
            'sesi_exp' => now()->addDays(config('cpns.sesi_hari')),
        ]);

        return Respon::ok(['id' => (int) $u->id, 'username' => $u->username, 'email' => $u->email, 'nama' => $u->nama, 'role' => $u->role, 'aktif' => true])
            ->withCookie($this->cookie($token));
    }

    /** Kode verifikasi email untuk pendaftaran. */
    public function otpDaftar(Request $r)
    {
        $email = Otp::email(self::body($r)['email'] ?? null);
        if (! $email) {
            return Respon::gagal(400, 'Email tidak valid');
        }
        if (DB::table('users')->where('email', $email)->exists()) {
            return Respon::gagal(409, 'Email sudah terdaftar, silakan masuk');
        }

        return ($err = Otp::kirim('daftar', $email)) ? Respon::gagal(429, $err) : Respon::ok();
    }

    /** Lupa password: jawaban sama baik email terdaftar atau tidak, supaya tidak membocorkan siapa yang punya akun. */
    public function lupa(Request $r)
    {
        $email = Otp::email(self::body($r)['email'] ?? null);
        if (! $email) {
            return Respon::gagal(400, 'Email tidak valid');
        }
        if (DB::table('users')->where('email', $email)->where('aktif', 1)->exists() && ($err = Otp::kirim('reset', $email))) {
            return Respon::gagal(429, $err);
        }

        return Respon::ok();
    }

    public function reset(Request $r)
    {
        $b = self::body($r);
        $email = Otp::email($b['email'] ?? null);
        $baru = $b['baru'] ?? null;
        if (! $email || ! is_string($baru) || mb_strlen($baru) < 8) {
            return Respon::gagal(400, 'Email dan password baru (minimal 8 karakter) wajib diisi');
        }
        if (! is_string($b['kode'] ?? null) || ! Otp::benar('reset', $email, $b['kode'])) {
            return Respon::gagal(400, 'Kode salah atau sudah kedaluwarsa');
        }
        // sesi dicabut: yang mungkin memegang akun ini harus masuk lagi dengan password baru
        DB::table('users')->where('email', $email)->update([
            'password_hash' => password_hash($baru, PASSWORD_BCRYPT, ['cost' => 10]), 'session_id' => null, 'sesi_exp' => null,
        ]);
        Otp::hapus('reset', $email);

        return Respon::ok();
    }

    public function logout(Request $r)
    {
        $tok = $r->cookie(WajibLogin::COOKIE);
        if (is_string($tok) && $tok !== '') {
            DB::table('users')->where('session_id', hash('sha256', $tok))->update(['session_id' => null, 'sesi_exp' => null]);
        }

        return Respon::ok()->withCookie(cookie()->forget(WajibLogin::COOKIE));
    }

    public function saya(Request $r)
    {
        return Respon::ok($r->attributes->get('user'));
    }

    public function gantiPassword(Request $r)
    {
        $b = self::body($r);
        $baru = $b['baru'] ?? null;
        if (! is_string($baru) || mb_strlen($baru) < 8) {
            return Respon::gagal(400, 'Password baru minimal 8 karakter');
        }
        $id = $r->attributes->get('user')['id'];
        $hash = DB::table('users')->where('id', $id)->value('password_hash');
        if (! is_string($b['lama'] ?? null) || ! password_verify($b['lama'], $hash)) {
            return Respon::gagal(400, 'Password lama salah');
        }
        DB::table('users')->where('id', $id)->update(['password_hash' => password_hash($baru, PASSWORD_BCRYPT, ['cost' => 10])]);

        return Respon::ok();
    }
}
