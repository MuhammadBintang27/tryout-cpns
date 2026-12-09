<?php

namespace App\Support;

use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\Http;
use Throwable;

/** Verifikasi ID token "Masuk dengan Google" (JWT RS256) secara lokal dengan sertifikat publik Google. */
class Google
{
    private const CERTS = 'https://www.googleapis.com/oauth2/v1/certs';

    /** @return array{email:string,name:string}|null null bila token palsu, kedaluwarsa, untuk aplikasi lain, atau emailnya belum diverifikasi Google */
    public static function verifikasi(mixed $jwt): ?array
    {
        $id = config('cpns.google_client_id');
        if ($id === '' || ! is_string($jwt) || substr_count($jwt, '.') !== 2) {
            return null;
        }
        [$h, $p, $s] = explode('.', $jwt);
        $head = json_decode(self::b64($h), true);
        $pay = json_decode(self::b64($p), true);
        if (! is_array($head) || ! is_array($pay) || ($head['alg'] ?? '') !== 'RS256' || ! is_string($head['kid'] ?? null)) {
            return null;
        }
        $pem = self::sertifikat($head['kid']);
        if (! $pem || openssl_verify("$h.$p", self::b64($s), $pem, OPENSSL_ALGO_SHA256) !== 1) {
            return null;
        }
        if (($pay['aud'] ?? '') !== $id || ! in_array($pay['iss'] ?? '', ['accounts.google.com', 'https://accounts.google.com'], true) || ($pay['exp'] ?? 0) < time()) {
            return null;
        }
        $email = Otp::email($pay['email'] ?? null);
        if (! $email || ! filter_var($pay['email_verified'] ?? false, FILTER_VALIDATE_BOOLEAN)) {
            return null;
        }

        return ['email' => $email, 'name' => mb_substr(trim((string) ($pay['name'] ?? '')), 0, 100)];
    }

    private static function b64(string $s): string
    {
        return base64_decode(strtr($s, '-_', '+/')) ?: '';
    }

    private static function sertifikat(string $kid): ?string
    {
        // kid tak dikenal: kunci Google mungkin baru dirotasi, ambil ulang sekali (throttle rute membatasi penyalahgunaan)
        for ($i = 0; $i < 2; $i++) {
            $c = Cache::remember('google_certs', 3600, function () {
                try {
                    return Http::timeout(5)->get(self::CERTS)->json() ?: [];
                } catch (Throwable) {
                    return [];
                }
            });
            if (is_string($c[$kid] ?? null)) {
                return $c[$kid];
            }
            Cache::forget('google_certs');
        }

        return null;
    }
}
