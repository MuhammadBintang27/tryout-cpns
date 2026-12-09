<?php

namespace App\Http\Middleware;

use App\Support\Respon;
use Closure;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

/**
 * Token sesi acak di cookie "sesi"; hash-nya disimpan di users.session_id. Login baru menimpa
 * session_id, jadi perangkat lama otomatis tertendang (satu akun, satu perangkat).
 * Status akun dibaca dari DB tiap permintaan agar akun nonaktif langsung tidak bisa masuk.
 */
class WajibLogin
{
    public const COOKIE = 'sesi';

    public function handle(Request $r, Closure $next)
    {
        $tok = $r->cookie(self::COOKIE);
        if (! is_string($tok) || $tok === '') {
            return Respon::gagal(401, 'Silakan login dulu');
        }
        $u = DB::table('users')->select('id', 'username', 'email', 'nama', 'role', 'aktif')
            ->where('session_id', hash('sha256', $tok))->where('sesi_exp', '>', now())->first();
        if (! $u) {
            return Respon::gagal(401, 'Sesi berakhir atau akun dipakai login di perangkat lain. Silakan login lagi.')
                ->withCookie(cookie()->forget(self::COOKIE));
        }
        if (! $u->aktif) {
            return Respon::gagal(401, 'Akun tidak aktif, hubungi admin')->withCookie(cookie()->forget(self::COOKIE));
        }
        $r->attributes->set('user', ['id' => (int) $u->id, 'username' => $u->username, 'email' => $u->email, 'nama' => $u->nama, 'role' => $u->role, 'aktif' => (bool) $u->aktif]);

        return $next($r);
    }
}
