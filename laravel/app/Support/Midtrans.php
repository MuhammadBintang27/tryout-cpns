<?php

namespace App\Support;

use Illuminate\Support\Facades\Http;
use RuntimeException;

/** Satu-satunya tempat yang bicara dengan Midtrans (Snap). Ganti gateway = ganti kelas ini. */
class Midtrans
{
    public static function snap(string $orderId, int $bayar, string $nama): array
    {
        $c = config('cpns.midtrans');
        $url = $c['production'] ? 'https://app.midtrans.com/snap/v1/transactions' : 'https://app.sandbox.midtrans.com/snap/v1/transactions';
        $r = Http::withBasicAuth((string) $c['server_key'], '')->acceptJson()->timeout(15)->post($url, [
            'transaction_details' => ['order_id' => $orderId, 'gross_amount' => $bayar],
            'item_details' => [['id' => 'paket-tryout', 'price' => $bayar, 'quantity' => 1, 'name' => 'Paket Try Out CPNS']],
            'customer_details' => ['first_name' => mb_substr($nama, 0, 50)],
            // jika pembayaran perlu pengalihan (mis. 3DS), kembali ke situs ini, bukan situs lain
            'callbacks' => ['finish' => rtrim(config('app.url'), '/').'/daftar'],
        ]);
        if (! $r->successful() || ! $r->json('token')) {
            throw new RuntimeException('Midtrans menolak: HTTP '.$r->status());
        }

        return ['token' => $r->json('token'), 'redirect_url' => $r->json('redirect_url')];
    }

    /** Status transaksi langsung dari Midtrans (cadangan bila webhook telat/tidak sampai). null = belum ada transaksi / gagal dihubungi. */
    public static function status(string $orderId): ?array
    {
        $c = config('cpns.midtrans');
        $url = ($c['production'] ? 'https://api.midtrans.com' : 'https://api.sandbox.midtrans.com').'/v2/'.rawurlencode($orderId).'/status';
        try {
            $r = Http::withBasicAuth((string) $c['server_key'], '')->acceptJson()->timeout(8)->get($url);
        } catch (\Throwable) {
            return null;
        }
        $j = $r->json();

        return $r->successful() && is_array($j) && isset($j['transaction_status'], $j['order_id']) ? $j : null;
    }

    /** signature_key = SHA512(order_id + status_code + gross_amount + ServerKey) */
    public static function sahSignature(array $p): bool
    {
        foreach (['order_id', 'status_code', 'gross_amount', 'signature_key'] as $k) {
            if (! isset($p[$k]) || ! is_string($p[$k])) {
                return false;
            }
        }
        $harap = hash('sha512', $p['order_id'].$p['status_code'].$p['gross_amount'].config('cpns.midtrans.signature_key'));

        return hash_equals($harap, strtolower($p['signature_key']));
    }

    /** @return int perkiraan biaya gateway (rupiah) untuk transaksi ini, dasar hitung komisi persen */
    public static function perkiraanBiaya(string $metode, int $bayar): int
    {
        [$bp, $flat] = config("cpns.biaya_gateway.$metode") ?? config('cpns.biaya_gateway.default');

        return intdiv($bayar * $bp + 9999, 10000) + $flat; // pembulatan ke atas
    }
}
