<?php

namespace App\Http\Controllers;

use App\Support\Bank;
use App\Support\Respon;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;
use RuntimeException;

class TryoutController
{
    public function daftarMateri()
    {
        $out = [];
        foreach (Bank::KATEGORI as $k) {
            foreach (Bank::get()->materi[$k] ?? [] as $m) {
                $row = ['id' => $m['id'], 'judul' => $m['judul'], 'jumlah' => count($m['soal'])]
                    + array_intersect_key($m, ['kelompok' => 1, 'sub' => 1]);
                // sebaran tingkat (Mudah/Sedang/Sulit) untuk pratinjau di halaman Belajar; hanya bila soalnya bertanda level
                if ($lv = array_count_values(array_filter(array_column($m['soal'], 'level')))) {
                    $row['level'] = $lv;
                }
                $out[$k][] = $row;
            }
        }

        return Respon::ok((object) $out);
    }

    public function detailMateri(string $id)
    {
        $bank = Bank::get();
        if (! ($c = $bank->cariMateri($id))) {
            return Respon::gagal(404, 'Materi tidak ditemukan');
        }
        [$m, $k] = $c;
        // rangkuman di data/rangkuman/<id>.txt; materi "(Part n)" memakai rangkuman materi utamanya
        $rid = $m['id'];
        if (preg_match('/^(.*) \(Part \d+\)$/', $m['judul'], $p)) {
            $dasar = $p[1];
            foreach ($bank->materi[$k] as $x) {
                if ($x['judul'] === $dasar) {
                    $rid = $x['id'];
                }
            }
        }
        $f = config('cpns.data_dir').'/rangkuman/'.basename($rid).'.txt';
        $teks = is_file($f) ? str_replace("\r\n", "\n", file_get_contents($f)) : '';

        return Respon::ok(['id' => $m['id'], 'judul' => $m['judul'], 'kategori' => $k, 'soal' => $m['soal'], 'rangkuman' => $teks]);
    }

    public function jumlahPaket()
    {
        return Respon::ok(['jumlah' => Bank::get()->jumlahPaket()]);
    }

    public function buat(Request $r)
    {
        $paket = AuthController::body($r)['paket'] ?? 0;
        $bank = Bank::get();
        if (! is_int($paket) || $paket < 0 || $paket > $bank->jumlahPaket()) {
            return Respon::gagal(400, 'Paket try out tidak ditemukan');
        }

        return Respon::ok(['soal' => $bank->susunTryout($paket), 'paket' => $paket, 'durasiMenit' => Bank::DURASI_MENIT, 'passingGrade' => Bank::PASSING]);
    }

    public function nilai(Request $r)
    {
        $b = AuthController::body($r);
        $soal = $b['soal'] ?? null;
        $jawab = $b['jawab'] ?? [];
        $paket = $b['paket'] ?? 0;
        $bank = Bank::get();
        $valid = is_array($soal) && array_is_list($soal) && $soal && count($soal) <= 200
            && count(array_filter($soal, 'is_string')) === count($soal)
            && is_array($jawab) && is_int($paket) && $paket >= 0 && $paket <= $bank->jumlahPaket();
        if (! $valid) {
            return Respon::gagal(400, 'Data jawaban tidak valid');
        }
        foreach ($jawab as $j) {
            if (! is_string($j)) {
                return Respon::gagal(400, 'Data jawaban tidak valid');
            }
            if (strlen($j) > 1 || ($j !== '' && ! str_contains('ABCDE', $j))) {
                return Respon::gagal(400, 'Jawaban harus A-E');
            }
        }
        try {
            $h = $bank->nilai($soal, $jawab);
        } catch (RuntimeException $e) {
            return Respon::gagal(400, $e->getMessage());
        }
        $isi = json_encode(['hasil' => $h, 'paket' => $paket, 'passingGrade' => Bank::PASSING], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
        $id = DB::table('tryout_hasil')->insertGetId([
            'user_id' => $r->attributes->get('user')['id'],
            'total' => $h['total'],
            'lulus' => $h['lulus']['TWK'] && $h['lulus']['TIU'] && $h['lulus']['TKP'],
            'hasil' => $isi,
            'dibuat' => now(),
        ]);

        return Respon::ok(['id' => $id]);
    }
}
