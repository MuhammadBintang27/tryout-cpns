<?php

namespace App\Http\Controllers;

use App\Support\Respon;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

/** Dashboard dan pencairan untuk agen yang sedang login (role agen). */
class AgenController
{
    private function uid(Request $r): int
    {
        return $r->attributes->get('user')['id'];
    }

    public function ringkasan(Request $r)
    {
        $id = $this->uid($r);
        $a = DB::table('agen')->where('user_id', $id)->first();
        if (! $a) {
            return Respon::gagal(404, 'Data agen tidak ditemukan');
        }
        $per = DB::table('komisi')->where('agen_id', $id)->selectRaw(
            "COALESCE(SUM(CASE WHEN status='tertahan' AND tersedia_pada > ? THEN jumlah END),0) AS ditahan,
             COALESCE(SUM(CASE WHEN status='tertahan' AND tersedia_pada <= ? THEN jumlah END),0) AS tersedia,
             COALESCE(SUM(CASE WHEN status='diminta' THEN jumlah END),0) AS diminta,
             COALESCE(SUM(CASE WHEN status='dibayar' THEN jumlah END),0) AS dibayar", [now(), now()])->first();

        return Respon::ok([
            'kode' => $a->kode, 'komisiTipe' => $a->komisi_tipe,
            'komisiNilai' => $a->komisi_tipe === 'persen' ? $a->komisi_nilai / 100 : (int) $a->komisi_nilai,
            'pendaftar' => DB::table('pesanan')->where('agen_id', $id)->where('status', 'lunas')->count(),
            'ditahan' => (int) $per->ditahan, 'tersedia' => (int) $per->tersedia,
            'diminta' => (int) $per->diminta, 'dibayar' => (int) $per->dibayar,
            'minPencairan' => config('cpns.min_pencairan'), 'tahanHari' => config('cpns.tahan_hari'),
        ]);
    }

    public function komisi(Request $r)
    {
        $rows = DB::table('komisi')->join('pesanan', 'pesanan.id', '=', 'komisi.pesanan_id')
            ->where('komisi.agen_id', $this->uid($r))->orderByDesc('komisi.id')->limit(100)
            ->get(['komisi.id', 'pesanan.nama', 'komisi.jumlah', 'komisi.status', 'komisi.tersedia_pada', 'komisi.dibuat']);

        return Respon::ok($rows->map(fn ($k) => [
            'id' => (int) $k->id, 'nama' => $k->nama, 'jumlah' => (int) $k->jumlah, 'tanggal' => $k->dibuat,
            // 'tertahan' yang masa tahannya lewat tampil sebagai 'tersedia'
            'status' => $k->status === 'tertahan' && $k->tersedia_pada <= now()->toDateTimeString() ? 'tersedia' : $k->status,
            'tersediaPada' => $k->tersedia_pada,
        ]));
    }

    public function ajukanPencairan(Request $r)
    {
        $rek = trim((string) (AuthController::body($r)['rekening'] ?? ''));
        if (mb_strlen($rek) < 5 || mb_strlen($rek) > 200) {
            return Respon::gagal(400, 'Isi rekening atau e-wallet tujuan (bank/e-wallet, nomor, atas nama)');
        }
        $id = $this->uid($r);

        return DB::transaction(function () use ($id, $rek) {
            $ids = DB::table('komisi')->where('agen_id', $id)->where('status', 'tertahan')->where('tersedia_pada', '<=', now())
                ->lockForUpdate()->pluck('jumlah', 'id');
            $total = (int) $ids->sum();
            if ($total < config('cpns.min_pencairan')) {
                return Respon::gagal(400, 'Saldo tersedia belum mencapai minimum Rp'.number_format(config('cpns.min_pencairan'), 0, ',', '.'));
            }
            $pid = DB::table('pencairan')->insertGetId(['agen_id' => $id, 'jumlah' => $total, 'rekening' => $rek, 'dibuat' => now()]);
            DB::table('komisi')->whereIn('id', $ids->keys())->update(['status' => 'diminta', 'pencairan_id' => $pid]);

            return Respon::ok(['id' => $pid, 'jumlah' => $total]);
        });
    }

    public function pencairan(Request $r)
    {
        return Respon::ok(DB::table('pencairan')->where('agen_id', $this->uid($r))->orderByDesc('id')->limit(100)
            ->get(['id', 'jumlah', 'rekening', 'status', 'catatan', 'dibuat', 'diproses']));
    }
}
