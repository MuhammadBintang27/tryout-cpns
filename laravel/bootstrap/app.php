<?php

use App\Http\Middleware\WajibAdmin;
use App\Http\Middleware\WajibAgen;
use App\Http\Middleware\WajibLogin;
use App\Support\Respon;
use Illuminate\Foundation\Application;
use Illuminate\Foundation\Configuration\Exceptions;
use Illuminate\Foundation\Configuration\Middleware;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;
use Symfony\Component\HttpKernel\Exception\HttpExceptionInterface;

return Application::configure(basePath: dirname(__DIR__))
    ->withRouting(
        api: __DIR__.'/../routes/api.php',
        commands: __DIR__.'/../routes/console.php',
        // /img dan rute Vue tanpa grup web: tanpa sesi/CSRF/enkripsi cookie, tidak menyentuh DB
        then: fn () => Route::group([], base_path('routes/site.php')),
    )
    ->withMiddleware(function (Middleware $middleware): void {
        // JANGAN trustProxies('*'): Hostinger sudah mengisi REMOTE_ADDR dengan IP asli; mempercayai X-Forwarded-For membuat throttle bisa dilewati dengan header palsu
        $middleware->alias(['login' => WajibLogin::class, 'admin' => WajibAdmin::class, 'agen' => WajibAgen::class]);
    })
    ->withExceptions(function (Exceptions $exceptions): void {
        $exceptions->shouldRenderJsonWhen(fn (Request $r) => $r->is('api/*'));
        $exceptions->render(function (Throwable $e, Request $r) {
            if (! $r->is('api/*')) {
                return null;
            }
            $kode = $e instanceof HttpExceptionInterface ? $e->getStatusCode() : 500;
            $pesan = match ($kode) {
                404 => 'Endpoint tidak ditemukan',
                429 => 'Terlalu banyak percobaan. Coba lagi '.max(1, (int) ceil(((int) ($e->getHeaders()['Retry-After'] ?? 60)) / 60)).' menit lagi.',
                default => $kode >= 500 ? 'Terjadi kesalahan di server' : $e->getMessage(),
            };

            return Respon::gagal($kode, $pesan);
        });
    })->create();
