<?php

namespace App\Http\Controllers;

use App\Support\Respon;
use Illuminate\Database\QueryException;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\DB;

/** Admin: kelola agen, setujui pencairan manual, lihat pesanan. */
class AdminAgenController
{
    /** @return array{0:string,1:int}|string [tipe, nilai tersimpan] atau pesan galat. Persen diterima dalam persen (12.5) dan disimpan basis poin. */
    public function komisi(array $f): array|string
    {
        $tipe = $f['komisi_tipe'] ?? '';
        $n = $f['komisi_nilai'] ?? null;
        if (! in_array($tipe, ['nominal', 'persen'], true) || ! is_numeric($n) || $n <= 0) {
            return 'Komisi: pilih nominal atau persen dan isi nilai lebih dari 0';
        }
        if ($tipe === 'persen') {
            return $n > 100 ? 'Persen komisi maksimal 100' : ['persen', (int) round($n * 100)];
        }

        return $n > 1000000 ? 'Nominal komisi terlalu besar' : ['nominal', (int) round($n)];
    }

    public function daftar()
    {
        $rows = DB::select("
            SELECT a.user_id AS id, u.username, u.nama, u.aktif, a.kode, a.komisi_tipe, a.komisi_nilai,
                   (SELECT COUNT(*) FROM pesanan p WHERE p.agen_id = a.user_id AND p.status = 'lunas') AS pendaftar,
                   (SELECT COALESCE(SUM(k.jumlah),0) FROM komisi k WHERE k.agen_id = a.user_id AND k.status IN ('tertahan','diminta')) AS belum_dibayar
            FROM agen a JOIN users u ON u.id = a.user_id ORDER BY u.nama");

        return Respon::ok(array_map(fn ($a) => [
            'id' => (int) $a->id, 'username' => $a->username, 'nama' => $a->nama, 'aktif' => (bool) $a->aktif, 'kode' => $a->kode,
            'komisiTipe' => $a->komisi_tipe, 'komisiNilai' => $a->komisi_tipe === 'persen' ? $a->komisi_nilai / 100 : (int) $a->komisi_nilai,
            'pendaftar' => (int) $a->pendaftar, 'belumDibayar' => (int) $a->belum_dibayar,
        ], $rows));
    }

    public function tambah(Request $r)
    {
        $f = AuthController::body($r);
        $username = strtolower(trim((string) ($f['username'] ?? '')));
        $nama = trim((string) ($f['nama'] ?? ''));
        $kode = strtoupper(trim((string) ($f['kode'] ?? '')));
        $pass = (string) ($f['password'] ?? '');
        $k = $this->komisi($f);
        $err = match (true) {
            ! preg_match('/^[a-z0-9._]{3,50}$/', $username) => 'Username 3-50 karakter: huruf kecil, angka, titik, atau garis bawah',
            $nama === '' || mb_strlen($nama) > 100 => 'Nama wajib diisi (maks. 100 karakter)',
            ! preg_match('/^[A-Z0-9]{4,12}$/', $kode) => 'Kode referal 4-12 karakter: huruf dan angka',
            mb_strlen($pass) < 8 => 'Password minimal 8 karakter',
            is_string($k) => $k,
            default => '',
        };
        if ($err) {
            return Respon::gagal(400, $err);
        }
        try {
            DB::transaction(function () use ($username, $nama, $pass, $kode, $k) {
                $id = DB::table('users')->insertGetId([
                    'username' => $username, 'nama' => $nama, 'password_hash' => password_hash($pass, PASSWORD_BCRYPT, ['cost' => 10]),
                    'role' => 'agen', 'dibuat' => now(),
                ]);
                DB::table('agen')->insert(['user_id' => $id, 'kode' => $kode, 'komisi_tipe' => $k[0], 'komisi_nilai' => $k[1]]);
            });
        } catch (QueryException $e) {
            if (($e->errorInfo[1] ?? 0) === 1062) {
                return Respon::gagal(409, str_contains($e->getMessage(), 'kode') ? 'Kode referal sudah dipakai' : 'Username sudah dipakai');
            }
            throw $e;
        }

        return Respon::ok();
    }

    /** Ubah komisi agen. Berlaku untuk pendaftar berikutnya; komisi yang sudah tercatat tidak berubah. */
    public function ubah(Request $r, string $id)
    {
        $k = $this->komisi(AuthController::body($r));
        if (is_string($k)) {
            return Respon::gagal(400, $k);
        }
        if (! ctype_digit($id) || ! DB::table('agen')->where('user_id', $id)->update(['komisi_tipe' => $k[0], 'komisi_nilai' => $k[1]])) {
            return Respon::gagal(404, 'Agen tidak ditemukan atau tidak ada perubahan');
        }

        return Respon::ok();
    }

    public function pencairan(Request $r)
    {
        $q = DB::table('pencairan')->join('users', 'users.id', '=', 'pencairan.agen_id')->orderByDesc('pencairan.id')->limit(200);
        if (in_array($s = $r->query('status'), ['diminta', 'dibayar', 'ditolak'], true)) {
            $q->where('pencairan.status', $s);
        }

        return Respon::ok($q->get(['pencairan.id', 'users.nama as agen', 'pencairan.jumlah', 'pencairan.rekening', 'pencairan.status', 'pencairan.catatan', 'pencairan.dibuat', 'pencairan.diproses']));
    }

    /** Tandai sudah ditransfer (dibayar) atau tolak. Penolakan mengembalikan komisinya jadi tersedia lagi. */
    public function prosesPencairan(Request $r, string $id)
    {
        $f = AuthController::body($r);
        $status = $f['status'] ?? '';
        $catatan = mb_substr(trim((string) ($f['catatan'] ?? '')), 0, 200) ?: null;
        if (! ctype_digit($id) || ! in_array($status, ['dibayar', 'ditolak'], true)) {
            return Respon::gagal(400, 'Status harus dibayar atau ditolak');
        }

        return DB::transaction(function () use ($id, $status, $catatan) {
            $p = DB::table('pencairan')->where('id', $id)->lockForUpdate()->first();
            if (! $p) {
                return Respon::gagal(404, 'Pencairan tidak ditemukan');
            }
            if ($p->status !== 'diminta') {
                return Respon::gagal(409, 'Pencairan ini sudah diproses');
            }
            DB::table('pencairan')->where('id', $id)->update(['status' => $status, 'catatan' => $catatan, 'diproses' => now()]);
            DB::table('komisi')->where('pencairan_id', $id)->where('status', 'diminta')
                ->update($status === 'dibayar' ? ['status' => 'dibayar'] : ['status' => 'tertahan', 'pencairan_id' => null]);

            return Respon::ok();
        });
    }

    /** Ringkasan uang: pemasukan lunas, biaya gateway (perkiraan), komisi agen, dan bersih. Refund tidak dihitung sebagai pemasukan. */
    public function laporan()
    {
        $t = DB::selectOne("SELECT COUNT(*) AS n, COALESCE(SUM(bayar),0) AS kotor, COALESCE(SUM(biaya_gateway),0) AS biaya FROM pesanan WHERE status = 'lunas'");
        $refund = DB::selectOne("SELECT COUNT(*) AS n, COALESCE(SUM(bayar),0) AS jumlah FROM pesanan WHERE status = 'refund'");
        $k = [];
        foreach (DB::select('SELECT status, COALESCE(SUM(jumlah),0) AS jumlah FROM komisi GROUP BY status') as $r) {
            $k[$r->status] = (int) $r->jumlah;
        }
        $komisi = ($k['tertahan'] ?? 0) + ($k['diminta'] ?? 0) + ($k['dibayar'] ?? 0);
        $bulanan = DB::select("
            SELECT DATE_FORMAT(p.dibayar, '%Y-%m') AS bulan, COUNT(*) AS n, SUM(p.bayar) AS kotor, COALESCE(SUM(p.biaya_gateway),0) AS biaya, COALESCE(SUM(k.jumlah),0) AS komisi
            FROM pesanan p LEFT JOIN komisi k ON k.pesanan_id = p.id AND k.status <> 'batal'
            WHERE p.status = 'lunas' AND p.dibayar IS NOT NULL
            GROUP BY DATE_FORMAT(p.dibayar, '%Y-%m') ORDER BY bulan DESC LIMIT 12");

        return Respon::ok([
            'pembeli' => (int) $t->n, 'kotor' => (int) $t->kotor, 'biayaGateway' => (int) $t->biaya, 'komisi' => $komisi,
            'bersih' => (int) $t->kotor - (int) $t->biaya - $komisi,
            'komisiDibayar' => $k['dibayar'] ?? 0, 'komisiDiminta' => $k['diminta'] ?? 0, 'komisiTertahan' => $k['tertahan'] ?? 0,
            'refund' => ['jumlah' => (int) $refund->n, 'nilai' => (int) $refund->jumlah],
            'bulanan' => array_map(fn ($b) => [
                'bulan' => $b->bulan, 'pembeli' => (int) $b->n, 'kotor' => (int) $b->kotor, 'biayaGateway' => (int) $b->biaya,
                'komisi' => (int) $b->komisi, 'bersih' => (int) $b->kotor - (int) $b->biaya - (int) $b->komisi,
            ], $bulanan),
        ]);
    }

    public function pesanan()
    {
        return Respon::ok(DB::table('pesanan')->leftJoin('agen', 'agen.user_id', '=', 'pesanan.agen_id')->orderByDesc('pesanan.id')->limit(200)
            ->get(['pesanan.id', 'pesanan.order_id', 'pesanan.username', 'pesanan.nama', 'agen.kode', 'pesanan.bayar', 'pesanan.status', 'pesanan.metode', 'pesanan.dibuat', 'pesanan.dibayar']));
    }
}
