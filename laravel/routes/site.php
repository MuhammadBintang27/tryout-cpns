<?php

use App\Support\Respon;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Route;

Route::get('health', fn () => response('ok'));

// gambar soal & pembahasan hanya untuk pengguna yang login
Route::get('img/{path}', function (string $path) {
    $dasar = realpath(config('cpns.data_dir').'/img');
    $f = realpath("$dasar/$path");
    if (! $f || ! str_starts_with($f, $dasar.DIRECTORY_SEPARATOR) || ! is_file($f)) {
        abort(404);
    }

    // no-store: CDN Hostinger mengubah "private, max-age" jadi "public" dan menyimpan gambar ber-ekstensi,
    // sehingga konten berbayar bisa dibuka tanpa login. Browser tetap boleh menyimpan di cache pribadinya.
    return response()->file($f, ['Cache-Control' => 'private, no-store, max-age=0']);
})->where('path', '.*')->middleware('login');

// rute Vue (/belajar/tiu01) dijawab index.html; alamat berekstensi yang tidak ada = 404
Route::fallback(function (Request $r) {
    $html = config('cpns.static_dir').'/index.html';
    if ($r->is('api/*') || pathinfo($r->path(), PATHINFO_EXTENSION) !== '' || ! is_file($html)) {
        return $r->is('api/*') ? Respon::gagal(404, 'Endpoint tidak ditemukan') : response('Tidak ditemukan', 404);
    }

    return response(file_get_contents($html), 200, ['Content-Type' => 'text/html; charset=UTF-8', 'Cache-Control' => 'no-cache']);
});
