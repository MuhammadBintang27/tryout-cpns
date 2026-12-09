<?php

use App\Http\Controllers\AdminAgenController;
use App\Http\Controllers\AdminController;
use App\Http\Controllers\AgenController;
use App\Http\Controllers\DaftarController;
use App\Http\Controllers\AuthController;
use App\Http\Controllers\HasilController;
use App\Http\Controllers\TryoutController;
use Illuminate\Support\Facades\Route;

// Dimuat dengan prefix /api. Daftar endpoint sama dengan backend Go.
Route::post('auth/login', [AuthController::class, 'login'])->middleware('throttle:10,5,login');
Route::post('auth/logout', [AuthController::class, 'logout']);
Route::post('auth/google', [AuthController::class, 'google'])->middleware('throttle:10,5,google');
// kode email: throttle per IP di sini, batas per email ada di Otp::kirim
Route::post('auth/otp-daftar', [AuthController::class, 'otpDaftar'])->middleware('throttle:10,10,otp');
Route::post('auth/lupa', [AuthController::class, 'lupa'])->middleware('throttle:10,10,otp');
Route::post('auth/reset', [AuthController::class, 'reset'])->middleware('throttle:10,10,reset');

// pendaftaran berbayar (Midtrans). Webhook tanpa throttle: Midtrans mengulang kirim bila gagal.
Route::get('paket', [DaftarController::class, 'paket']);
Route::post('daftar', [DaftarController::class, 'daftar'])->middleware('throttle:10,10,daftar');
Route::get('daftar/status/{orderId}', [DaftarController::class, 'status'])->middleware('throttle:60,1,status');
Route::post('midtrans/notifikasi', [DaftarController::class, 'notifikasi']);

Route::middleware('login')->group(function () {
    Route::get('auth/me', [AuthController::class, 'saya']);
    Route::put('auth/password', [AuthController::class, 'gantiPassword']);

    Route::get('materi', [TryoutController::class, 'daftarMateri']);
    Route::get('materi/{id}', [TryoutController::class, 'detailMateri']);
    Route::get('tryout/paket', [TryoutController::class, 'jumlahPaket']);
    Route::post('tryout', [TryoutController::class, 'buat']);
    Route::post('tryout/nilai', [TryoutController::class, 'nilai']);

    Route::get('hasil', [HasilController::class, 'daftar']);
    Route::get('hasil/{id}', [HasilController::class, 'detail']);
    Route::delete('hasil', [HasilController::class, 'reset']);
    Route::get('progres', [HasilController::class, 'semuaProgres']);
    Route::get('progres/{materi}', [HasilController::class, 'ambilProgres']);
    Route::put('progres/{materi}', [HasilController::class, 'simpanProgres']);

    Route::middleware('agen')->prefix('agen')->group(function () {
        Route::get('ringkasan', [AgenController::class, 'ringkasan']);
        Route::get('komisi', [AgenController::class, 'komisi']);
        Route::get('pencairan', [AgenController::class, 'pencairan']);
        Route::post('pencairan', [AgenController::class, 'ajukanPencairan']);
    });

    Route::middleware('admin')->prefix('admin')->group(function () {
        Route::get('agen', [AdminAgenController::class, 'daftar']);
        Route::post('agen', [AdminAgenController::class, 'tambah']);
        Route::put('agen/{id}', [AdminAgenController::class, 'ubah']);
        Route::get('pencairan', [AdminAgenController::class, 'pencairan']);
        Route::put('pencairan/{id}', [AdminAgenController::class, 'prosesPencairan']);
        Route::get('pesanan', [AdminAgenController::class, 'pesanan']);
        Route::get('laporan', [AdminAgenController::class, 'laporan']);
        Route::get('users', [AdminController::class, 'daftar']);
        Route::post('users', [AdminController::class, 'tambah']);
        Route::put('users/{id}', [AdminController::class, 'ubah']);
        Route::delete('users/{id}', [AdminController::class, 'hapus']);
    });
});
