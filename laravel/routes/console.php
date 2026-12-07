<?php

use Illuminate\Foundation\Inspiring;
use Illuminate\Support\Facades\Artisan;

Artisan::command('inspire', function () {
    $this->comment(Inspiring::quote());
})->purpose('Display an inspiring quote');

// Pengganti PastikanAdmin di Go: buat admin pertama dari env bila belum ada admin.
Artisan::command('cpns:admin', function () {
    if (DB::table('users')->where('role', 'admin')->exists()) {
        return $this->info('Admin sudah ada.');
    }
    $u = env('ADMIN_USERNAME');
    $p = (string) env('ADMIN_PASSWORD');
    if (! $u || strlen($p) < 8) {
        return $this->error('Isi ADMIN_USERNAME dan ADMIN_PASSWORD (minimal 8 karakter) di .env');
    }
    DB::table('users')->insert(['username' => $u, 'nama' => 'Administrator', 'password_hash' => password_hash($p, PASSWORD_BCRYPT, ['cost' => 10]), 'role' => 'admin', 'dibuat' => now()]);
    $this->info("Admin '$u' dibuat.");
})->purpose('Buat akun admin pertama dari ADMIN_USERNAME/ADMIN_PASSWORD');
