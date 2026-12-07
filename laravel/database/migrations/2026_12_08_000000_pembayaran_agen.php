<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Support\Facades\DB;

// Pendaftaran berbayar (Midtrans), agen referal, komisi, dan pencairan manual.
// Pesanan menyimpan data pendaftar; baris users baru dibuat saat pembayaran lunas.
return new class extends Migration
{
    public function up(): void
    {
        DB::unprepared(<<<'SQL'
ALTER TABLE users MODIFY role ENUM('admin','user','agen') NOT NULL DEFAULT 'user';

CREATE TABLE IF NOT EXISTS agen (
  user_id BIGINT NOT NULL PRIMARY KEY,
  kode VARCHAR(12) NOT NULL UNIQUE,
  komisi_tipe ENUM('nominal','persen') NOT NULL,
  komisi_nilai INT NOT NULL COMMENT 'rupiah (nominal) atau basis poin (persen, 1250 = 12,5%)',
  CONSTRAINT fk_agen_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS pesanan (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  order_id VARCHAR(40) NOT NULL UNIQUE,
  username VARCHAR(50) NOT NULL,
  nama VARCHAR(100) NOT NULL,
  password_hash VARCHAR(100) NOT NULL,
  agen_id BIGINT NULL,
  harga INT NOT NULL,
  diskon INT NOT NULL DEFAULT 0,
  bayar INT NOT NULL,
  status ENUM('pending','lunas','gagal','kedaluwarsa','refund','perlu_cek') NOT NULL DEFAULT 'pending',
  metode VARCHAR(30) NULL,
  biaya_gateway INT NULL,
  user_id BIGINT NULL,
  dibuat DATETIME NOT NULL,
  dibayar DATETIME NULL,
  INDEX idx_pesanan_username (username, status),
  INDEX idx_pesanan_agen (agen_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS pencairan (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  agen_id BIGINT NOT NULL,
  jumlah INT NOT NULL,
  rekening VARCHAR(200) NOT NULL,
  status ENUM('diminta','dibayar','ditolak') NOT NULL DEFAULT 'diminta',
  catatan VARCHAR(200) NULL,
  dibuat DATETIME NOT NULL,
  diproses DATETIME NULL,
  INDEX idx_pencairan_agen (agen_id),
  INDEX idx_pencairan_status (status),
  CONSTRAINT fk_pencairan_agen FOREIGN KEY (agen_id) REFERENCES agen(user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS komisi (
  id BIGINT AUTO_INCREMENT PRIMARY KEY,
  agen_id BIGINT NOT NULL,
  pesanan_id BIGINT NOT NULL UNIQUE,
  jumlah INT NOT NULL,
  status ENUM('tertahan','diminta','dibayar','batal') NOT NULL DEFAULT 'tertahan',
  tersedia_pada DATETIME NOT NULL,
  pencairan_id BIGINT NULL,
  dibuat DATETIME NOT NULL,
  INDEX idx_komisi_agen (agen_id, status),
  CONSTRAINT fk_komisi_agen FOREIGN KEY (agen_id) REFERENCES agen(user_id),
  CONSTRAINT fk_komisi_pesanan FOREIGN KEY (pesanan_id) REFERENCES pesanan(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
SQL);
    }

    public function down(): void
    {
        // sengaja kosong: tabel ini berisi data uang
    }
};
