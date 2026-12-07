<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Schema;

// Skema identik dengan backend/internal/db/schema.sql (CREATE IF NOT EXISTS), jadi DB milik versi Go bisa dipakai langsung.
return new class extends Migration
{
    public function up(): void
    {
        DB::unprepared(<<<'SQL'
CREATE TABLE IF NOT EXISTS users (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  nama VARCHAR(100) NOT NULL,
  password_hash VARCHAR(100) NOT NULL,
  role ENUM('admin','user') NOT NULL DEFAULT 'user',
  aktif TINYINT(1) NOT NULL DEFAULT 1,
  dibuat DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS tryout_hasil (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  user_id BIGINT NOT NULL,
  total INT NOT NULL,
  lulus TINYINT(1) NOT NULL,
  hasil MEDIUMTEXT NOT NULL,
  dibuat DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_hasil_user (user_id, dibuat),
  CONSTRAINT fk_hasil_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS progres_belajar (
  user_id BIGINT NOT NULL,
  materi_id VARCHAR(20) NOT NULL,
  data TEXT NOT NULL,
  diubah DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, materi_id),
  CONSTRAINT fk_progres_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
SQL);

        // satu akun satu perangkat: hash token sesi aktif + masa berlakunya
        if (! Schema::hasColumn('users', 'session_id')) {
            Schema::table('users', function ($t) {
                $t->char('session_id', 64)->nullable()->index();
                $t->dateTime('sesi_exp')->nullable();
            });
        }
    }

    public function down(): void
    {
        // sengaja kosong: tabel ini berisi data pengguna
    }
};
