<?php

namespace App\Http\Controllers;

use App\Support\Bank;
use App\Support\Respon;
use Illuminate\Http\Request;
use Illuminate\Support\Carbon;
use Illuminate\Support\Facades\DB;

/** Riwayat try out dan progres belajar. */
class HasilController
{
    private function uid(Request $r): int
    {
        return $r->attributes->get('user')['id'];
    }

    public function daftar(Request $r)
    {
        // ringkasan saja (tanpa detail 110 soal) untuk riwayat di beranda
        $rows = DB::select(
            "SELECT id, dibuat, JSON_EXTRACT(hasil, '$.hasil.nilai') AS nilai, JSON_EXTRACT(hasil, '$.hasil.lulus') AS lulus,
                    JSON_EXTRACT(hasil, '$.paket') AS paket, total
             FROM tryout_hasil WHERE user_id = ? ORDER BY id DESC LIMIT 100", [$this->uid($r)]);
        $dec = fn ($v) => $v === null ? null : json_decode($v);

        return Respon::ok(array_map(fn ($x) => [
            'id' => (int) $x->id, 'tanggal' => Carbon::parse($x->dibuat)->toAtomString(),
            'nilai' => $dec($x->nilai), 'lulus' => $dec($x->lulus), 'paket' => $dec($x->paket), 'total' => (int) $x->total,
        ], $rows));
    }

    /** Hapus riwayat try out milik sendiri untuk satu paket (?paket=N, 0 = acak). */
    public function reset(Request $r)
    {
        $p = filter_var($r->query('paket'), FILTER_VALIDATE_INT);
        if ($p === false || $p < 0 || $p > Bank::get()->jumlahPaket()) {
            return Respon::gagal(400, 'Paket try out tidak ditemukan');
        }
        // hasil lama tanpa field paket dihitung sebagai acak, sama seperti di frontend
        DB::delete("DELETE FROM tryout_hasil WHERE user_id = ? AND IFNULL(JSON_UNQUOTE(JSON_EXTRACT(hasil, '$.paket')), '0') = ?", [$this->uid($r), (string) $p]);

        return Respon::ok();
    }

    public function detail(Request $r, string $id)
    {
        $x = DB::table('tryout_hasil')->select('user_id', 'dibuat', 'hasil')->where('id', $id)->first();
        $u = $r->attributes->get('user');
        if (! $x || ((int) $x->user_id !== $u['id'] && $u['role'] !== 'admin')) {
            return Respon::gagal(404, 'Hasil tidak ditemukan');
        }
        $out = json_decode($x->hasil, true);
        $out['tanggal'] = Carbon::parse($x->dibuat)->toAtomString();

        return Respon::ok($out);
    }

    public function semuaProgres(Request $r)
    {
        $out = [];
        foreach (DB::table('progres_belajar')->where('user_id', $this->uid($r))->get(['materi_id', 'data']) as $x) {
            $out[$x->materi_id] = json_decode($x->data);
        }

        return Respon::ok((object) $out);
    }

    public function ambilProgres(Request $r, string $materi)
    {
        $d = DB::table('progres_belajar')->where('user_id', $this->uid($r))->where('materi_id', $materi)->value('data');

        return Respon::ok($d === null ? null : json_decode($d));
    }

    public function simpanProgres(Request $r, string $materi)
    {
        if (! Bank::get()->cariMateri($materi)) {
            return Respon::gagal(404, 'Materi tidak ditemukan');
        }
        $body = $r->getContent();
        json_decode($body); // json_validate() baru ada di PHP 8.3
        if (strlen($body) > 60000 || json_last_error() !== JSON_ERROR_NONE) {
            return Respon::gagal(400, 'Data progres tidak valid');
        }
        DB::statement('INSERT INTO progres_belajar (user_id, materi_id, data) VALUES (?, ?, ?) ON DUPLICATE KEY UPDATE data = VALUES(data)',
            [$this->uid($r), $materi, $body]);

        return Respon::ok();
    }
}
