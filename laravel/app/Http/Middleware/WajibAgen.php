<?php

namespace App\Http\Middleware;

use App\Support\Respon;
use Closure;
use Illuminate\Http\Request;

class WajibAgen
{
    public function handle(Request $r, Closure $next)
    {
        return $r->attributes->get('user')['role'] === 'agen' ? $next($r) : Respon::gagal(403, 'Khusus agen');
    }
}
