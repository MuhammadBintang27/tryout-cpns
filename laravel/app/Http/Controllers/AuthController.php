<?php

namespace App\Http\Controllers;

use App\Http\Middleware\WajibLogin;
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
        $u = DB::table('users')->where('username', $user)->first();
        if (! $u || ! password_verify($pass, $u->password_hash)) {
            return Respon::gagal(401, 'Username atau password salah');
        }
        if (! $u->aktif) {
            return Respon::gagal(403, 'Akun dinonaktifkan, hubungi admin');
        }
        $token = bin2hex(random_bytes(32));
        DB::table('users')->where('id', $u->id)->update([
            'session_id' => hash('sha256', $token),
            'sesi_exp' => now()->addDays(config('cpns.sesi_hari')),
        ]);

        return Respon::ok(['id' => (int) $u->id, 'username' => $u->username, 'nama' => $u->nama, 'role' => $u->role, 'aktif' => true])
            ->withCookie($this->cookie($token));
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
