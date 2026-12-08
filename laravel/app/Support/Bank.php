<?php

namespace App\Support;

use RuntimeException;

/** Bank soal dari bank.json (tetap file, bukan DB) + penyusunan dan penilaian try out SKD. Port dari backend/internal/bank/bank.go. */
class Bank
{
    public const KATEGORI = ['TWK', 'TIU', 'TKP'];

    public const KOMPOSISI = ['TWK' => 30, 'TIU' => 35, 'TKP' => 45];

    public const PASSING = ['TWK' => 65, 'TIU' => 80, 'TKP' => 166];

    public const DURASI_MENIT = 100;

    private static ?self $inst = null;

    /** @var array<string, list<array>> kategori => materi[] (tiap materi punya id, judul, soal[]) */
    public array $materi;

    /** @var array<string, array> id soal => soal + 'kat' */
    private array $byId = [];

    public static function get(): self
    {
        return self::$inst ??= new self(config('cpns.data_dir').'/bank.json');
    }

    public function __construct(string $path)
    {
        $raw = @file_get_contents($path);
        $this->materi = $raw === false ? [] : (json_decode($raw, true) ?? throw new RuntimeException('bank.json rusak'));
        if ($raw === false) {
            throw new RuntimeException("bank.json tidak ditemukan: $path");
        }
        foreach (self::KATEGORI as $k) {
            foreach ($this->materi[$k] ?? [] as $m) {
                foreach ($m['soal'] as $s) {
                    $this->byId[$s['id']] = $s + ['kat' => $k];
                }
            }
        }
    }

    /** @return array{0: array, 1: string}|null [materi, kategori] */
    public function cariMateri(string $id): ?array
    {
        foreach (self::KATEGORI as $k) {
            foreach ($this->materi[$k] ?? [] as $m) {
                if ($m['id'] === $id) {
                    return [$m, $k];
                }
            }
        }

        return null;
    }

    /** Banyaknya paket tetap tanpa soal berulang antar paket. */
    public function jumlahPaket(): int
    {
        $n = null;
        foreach (self::KATEGORI as $k) {
            $total = array_sum(array_map(fn ($m) => count($m['soal']), $this->materi[$k] ?? []));
            $p = intdiv($total, self::KOMPOSISI[$k]);
            $n = $n === null ? $p : min($n, $p);
        }

        return $n ?? 0;
    }

    /**
     * Paket 0 = acak tiap kali. Paket 1..N dibaca dari resources/paket.json (hasil backend/cmd/exportpaket),
     * karena PRNG Go tidak ditiru di PHP; ekspor ulang bila bank.json berubah.
     */
    public function susunTryout(int $paket): array
    {
        $out = [];
        if ($paket > 0) {
            $tetap = json_decode(file_get_contents(resource_path('paket.json')), true)['paket'][(string) $paket] ?? [];
            foreach ($tetap as $id) {
                $out[] = $this->soalTO($this->byId[$id]);
            }

            return $out;
        }
        foreach (self::KATEGORI as $k) {
            $pilih = $k === 'TIU' ? $this->pilihTIU(self::KOMPOSISI[$k]) : array_slice($this->urut($k), 0, self::KOMPOSISI[$k]);
            foreach ($pilih as $s) {
                $out[] = $this->soalTO($s + ['kat' => $k]);
            }
        }

        return $out;
    }

    private function soalTO(array $s): array
    {
        $o = ['id' => $s['id'], 'kategori' => $s['kat']];
        foreach (['q', 'teks'] as $f) {
            if (($s[$f] ?? '') !== '') {
                $o[$f] = $s[$f];
            }
        }

        return $o;
    }

    /** Semua soal satu kategori bergiliran antar materi supaya tiap topik ikut terwakili. */
    private function urut(string $k): array
    {
        return $this->gilir(array_map(fn ($m) => $m['soal'], $this->materi[$k] ?? []));
    }

    /** @param list<list<array>> $pool daftar soal per materi; hasilnya diacak lalu diambil bergiliran antar materi */
    private function gilir(array $pool): array
    {
        $pool = array_map(function ($s) {
            shuffle($s);

            return $s;
        }, $pool);
        shuffle($pool);
        $out = [];
        for ($ada = true; $ada;) {
            $ada = false;
            foreach ($pool as &$p) {
                if ($p) {
                    $out[] = array_shift($p);
                    $ada = true;
                }
            }
            unset($p);
        }

        return $out;
    }

    /** Jatah tingkat TIU untuk try out acak (jumlahnya = KOMPOSISI['TIU']); '' = soal tanpa level (mis. soal gambar). */
    public const KUOTA_LEVEL_TIU = ['Mudah' => 9, 'Sedang' => 14, 'Sulit' => 9, '' => 3];

    /**
     * TIU acak: tiap tingkat diambil sesuai jatah, tetap bergiliran antar materi di dalam tingkat itu, lalu diacak.
     * Bila satu tingkat kekurangan soal, kekurangannya diisi dari sisa tingkat lain.
     */
    private function pilihTIU(int $n): array
    {
        $per = [];
        foreach ($this->materi['TIU'] ?? [] as $m) {
            if (($m['tryout'] ?? true) === false) {
                continue; // mis. Analogi Kata: tidak ada di kisi-kisi SKD 2026
            }
            foreach ($m['soal'] as $s) {
                $per[$s['level'] ?? ''][$m['id']][] = $s;
            }
        }
        $out = $sisa = [];
        foreach (self::KUOTA_LEVEL_TIU as $lv => $q) {
            $urut = $this->gilir(array_values($per[$lv] ?? []));
            array_push($out, ...array_slice($urut, 0, $q));
            array_push($sisa, ...array_slice($urut, $q));
        }
        if (count($out) < $n) {
            shuffle($sisa);
            array_push($out, ...array_slice($sisa, 0, $n - count($out)));
        }
        shuffle($out);

        return array_slice($out, 0, $n);
    }

    /** TWK/TIU benar 5, salah/kosong 0. TKP skor opsi 1-5, kosong 0. */
    public function nilai(array $ids, array $jawab): array
    {
        $h = ['nilai' => [], 'lulus' => [], 'total' => 0, 'benar' => [], 'detail' => []];
        foreach ($ids as $id) {
            $s = $this->byId[$id] ?? throw new RuntimeException("soal \"$id\" tidak ada");
            $j = $jawab[$id] ?? '';
            $d = ['id' => $id, 'kategori' => $s['kat']];
            foreach (['q', 'p', 'teks', 'bahas'] as $f) {
                if (($s[$f] ?? '') !== '') {
                    $d[$f] = $s[$f];
                }
            }
            $d['jawab'] = $j;
            if (($s['kunci'] ?? '') !== '') {
                $d['kunci'] = $s['kunci'];
            }
            if (! empty($s['skor'])) {
                $d['skor'] = $s['skor'];
            }
            $nilai = 0;
            if ($s['kat'] === 'TKP') {
                $nilai = $s['skor'][$j] ?? 0;
            } elseif ($j !== '' && $j === ($s['kunci'] ?? '')) {
                $nilai = 5;
                $h['benar'][$s['kat']] = ($h['benar'][$s['kat']] ?? 0) + 1;
            }
            $d['nilai'] = $nilai;
            $h['nilai'][$s['kat']] = ($h['nilai'][$s['kat']] ?? 0) + $nilai;
            $h['total'] += $nilai;
            $h['detail'][] = $d;
        }
        foreach (self::KATEGORI as $k) {
            $h['lulus'][$k] = ($h['nilai'][$k] ?? 0) >= self::PASSING[$k];
        }
        // peta kosong harus tetap {} di JSON
        foreach (['nilai', 'benar'] as $f) {
            $h[$f] = (object) $h[$f];
        }

        return $h;
    }
}
