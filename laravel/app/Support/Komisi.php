<?php

namespace App\Support;

/** Komisi agen per pembayaran. Semua uang dalam rupiah bulat (int); persen dalam basis poin (1250 = 12,5%). */
class Komisi
{
    /**
     * @param  string  $tipe  'nominal' | 'persen'
     * @param  int  $nilai  rupiah (nominal) atau basis poin (persen)
     * @param  int  $bayar  yang dibayar pembeli (sudah setelah diskon)
     * @param  int  $biayaGateway  potongan gateway untuk transaksi itu
     */
    public static function hitung(string $tipe, int $nilai, int $bayar, int $biayaGateway): int
    {
        $bersih = max(0, $bayar - $biayaGateway);

        return match ($tipe) {
            'nominal' => min($nilai, $bersih),
            'persen' => intdiv($bersih * $nilai, 10000),
            default => throw new \InvalidArgumentException("tipe komisi tidak dikenal: $tipe"),
        };
    }
}
