<?php
// php tests/parity/komisi.php — tes mandiri tanpa DB
require __DIR__.'/../../app/Support/Komisi.php';

use App\Support\Komisi;

$gagal = 0;
$cek = function (string $nama, $dapat, $harap) use (&$gagal) {
    $ok = $dapat === $harap;
    $gagal += ! $ok;
    echo ($ok ? 'OK   ' : "BEDA (dapat $dapat, harap $harap) ").$nama."\n";
};

// harga 47.000, diskon referal 1.000 => pembeli bayar 46.000
$cek('nominal 10rb, QRIS (fee 308)', Komisi::hitung('nominal', 10000, 44000, 308), 10000);
$cek('persen 30%, QRIS (fee 308)', Komisi::hitung('persen', 3000, 44000, 308), 13107); // 43.692 * 30% = 13.107,6 -> turun
$cek('persen 30%, VA (fee 4000)', Komisi::hitung('persen', 3000, 44000, 4000), 12000);
$cek('persen 12,5%', Komisi::hitung('persen', 1250, 44000, 308), 5461); // 43.692 * 12,5% = 5.461,5 -> turun
$cek('nominal melebihi uang bersih dibatasi', Komisi::hitung('nominal', 50000, 44000, 4000), 40000);
$cek('fee lebih besar dari bayar => 0', Komisi::hitung('persen', 3000, 1000, 4000), 0);
try {
    Komisi::hitung('lain', 1, 1, 0);
    $cek('tipe asing ditolak', 'tidak error', 'error');
} catch (InvalidArgumentException) {
    $cek('tipe asing ditolak', 'error', 'error');
}
exit($gagal ? 1 : 0);
