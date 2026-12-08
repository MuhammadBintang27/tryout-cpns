<?php
require __DIR__.'/../../vendor/autoload.php';
$app = require __DIR__.'/../../bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
config(['cpns.data_dir' => realpath(__DIR__.'/../../../backend/data')]);
$f = json_decode(file_get_contents(__DIR__.'/fixture_nilai.json'), true);
$b = App\Support\Bank::get();
$norm = fn ($x) => json_decode(json_encode($x), true);
$ok = true;
$cek = function ($nama, $a, $b) use (&$ok) { $s = $a == $b; $ok &= $s; echo ($s ? 'OK   ' : 'BEDA ').$nama."\n"; };
$cek('nilai paket 2 (110 soal)', $norm($b->nilai($f['ids'], $f['jawab'])), $f['hasil']);
$cek('jumlahPaket', $b->jumlahPaket(), 6);
// paket tetap sengaja berbeda dari ekspor Go (Analogi Kata diganti lewat tools/ganti_analogi_paket.py): cek bentuknya saja
$semua = [];
$sehat = true;
foreach (range(1, 6) as $n) {
    $ids = array_column($b->susunTryout($n), 'id');
    $sehat = $sehat && count($ids) === 110 && count(array_unique($ids)) === 110 && ! array_intersect($ids, $semua);
    $semua = array_merge($semua, $ids);
}
$cek('paket tetap 1-6: 110 soal, tanpa soal berulang antar paket', $sehat, true);
$tanpaTO = [];
foreach ($b->materi['TIU'] as $m) { if (($m['tryout'] ?? true) === false) { foreach ($m['soal'] as $s) { $tanpaTO[] = $s['id']; } } }
$cek('paket tetap 1-6 tanpa materi tanpa-tryout', array_intersect($semua, $tanpaTO), []);
$cek('susunTryout(0) 110 soal', count($b->susunTryout(0)), 110);
echo $ok ? "SEMUA SAMA\n" : "ADA YANG BEDA\n";
// try out acak: TIU mengikuti jatah level (9/14/9 + 3 tanpa level), 35 soal tanpa kembar
$lv = []; $tanpa = [];
foreach ($b->materi['TIU'] as $m) { foreach ($m['soal'] as $s) { $lv[$s['id']] = $s['level'] ?? ''; if (($m['tryout'] ?? true) === false) { $tanpa[$s['id']] = 1; } } }
$sama = true;
for ($i = 0; $i < 200; $i++) {
    $tiu = array_values(array_filter($b->susunTryout(0), fn ($s) => $s['kategori'] === 'TIU'));
    $c = array_count_values(array_map(fn ($s) => $lv[$s['id']], $tiu));
    $sama = $sama && ! array_intersect_key($tanpa, array_flip(array_column($tiu, 'id'))) && count($tiu) === 35 && count(array_unique(array_column($tiu, 'id'))) === 35
        && ($c['Mudah'] ?? 0) === 9 && ($c['Sedang'] ?? 0) === 14 && ($c['Sulit'] ?? 0) === 9 && ($c[''] ?? 0) === 3;
}
$cek('susunTryout(0) TIU: 35 soal, jatah level 9/14/9/+3, tanpa materi tanpa-tryout, 200 kali acak', $sama, true);
echo $ok ? "SEMUA SAMA (termasuk level)\n" : "ADA YANG BEDA\n";
