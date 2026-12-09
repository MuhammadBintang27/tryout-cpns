<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Support\Facades\Schema;

// Email dipakai untuk masuk dan pemulihan password. Nullable: akun lama, admin, dan agen belum punya email.
return new class extends Migration
{
    public function up(): void
    {
        if (! Schema::hasColumn('users', 'email')) {
            Schema::table('users', fn ($t) => $t->string('email', 190)->nullable()->unique());
        }
        if (! Schema::hasColumn('pesanan', 'email')) {
            Schema::table('pesanan', fn ($t) => $t->string('email', 190)->nullable());
        }
    }

    public function down(): void
    {
        // sengaja kosong: tabel ini berisi data pengguna
    }
};
