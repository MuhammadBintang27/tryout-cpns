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
$ids = array_column($b->susunTryout(2), 'id');
$cek('susunTryout(2) sama dgn Go', $ids, $f['ids']);
$cek('susunTryout(0) 110 soal', count($b->susunTryout(0)), 110);
echo $ok ? "SEMUA SAMA\n" : "ADA YANG BEDA\n";
