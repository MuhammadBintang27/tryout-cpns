<?php

namespace App\Http\Middleware;

use App\Support\Respon;
use Closure;
use Illuminate\Http\Request;

class WajibAdmin
{
    public function handle(Request $r, Closure $next)
    {
        return $r->attributes->get('user')['role'] === 'admin' ? $next($r) : Respon::gagal(403, 'Khusus admin');
    }
}
