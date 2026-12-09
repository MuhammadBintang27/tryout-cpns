<?php

namespace App\Support;

use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Log;
use Illuminate\Support\Facades\Mail;
use Throwable;

/** Kode 6 digit lewat email (verifikasi daftar, reset password). Di cache sebagai hash: berlaku 10 menit, 5 kali salah hangus. */
class Otp
{
    /** @return string|null null bila terkirim, selain itu pesan galat untuk pengguna */
    public static function kirim(string $tujuan, string $email): ?string
    {
        // batas per email (bukan hanya per IP) supaya endpoint ini tidak jadi alat spam dan kuota 100 email/hari tidak habis
        if (! Cache::add("otp_jeda:$email", 1, 60)) {
            return 'Tunggu 1 menit sebelum minta kode lagi';
        }
        Cache::add("otp_n:$email", 0, 3600);
        if (Cache::increment("otp_n:$email") > 5) {
            return 'Terlalu banyak permintaan kode, coba lagi dalam 1 jam';
        }
        $kode = str_pad((string) random_int(0, 999999), 6, '0', STR_PAD_LEFT);
        Cache::put("otp:$tujuan:$email", ['h' => hash('sha256', $kode), 'salah' => 0], 600);
        try {
            [$judul, $pesan, $subjek] = $tujuan === 'reset'
                ? ['Reset password', 'Masukkan kode ini di halaman lupa password untuk membuat password baru.', "Kode reset password: $kode"]
                : ['Verifikasi email', 'Masukkan kode ini di halaman pendaftaran untuk memastikan emailmu benar.', "Kode verifikasi: $kode"];
            Mail::send(['html' => 'email.kode', 'text' => 'email.kode_teks'], compact('judul', 'pesan', 'kode'), fn ($m) => $m->to($email)->subject($subjek));
        } catch (Throwable $e) {
            Log::error('Kirim OTP gagal: '.$e->getMessage());
            Cache::forget("otp_jeda:$email");

            return 'Email belum bisa dikirim, coba lagi sebentar lagi';
        }

        return null;
    }

    public static function benar(string $tujuan, string $email, string $kode): bool
    {
        $k = "otp:$tujuan:$email";
        $d = Cache::get($k);
        if (! $d) {
            return false;
        }
        if (hash_equals($d['h'], hash('sha256', trim($kode)))) {
            return true;
        }
        if (++$d['salah'] >= 5) {
            Cache::forget($k);
        } else {
            Cache::put($k, $d, 600);
        }

        return false;
    }

    public static function hapus(string $tujuan, string $email): void
    {
        Cache::forget("otp:$tujuan:$email");
    }

    /** Email huruf kecil bila bentuknya wajar, selain itu null. */
    public static function email(mixed $v): ?string
    {
        $e = is_string($v) ? strtolower(trim($v)) : '';

        return strlen($e) <= 190 && filter_var($e, FILTER_VALIDATE_EMAIL) ? $e : null;
    }
}
