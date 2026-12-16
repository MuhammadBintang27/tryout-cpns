<?php

namespace Tests\Feature;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\Cache;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

// Butuh MySQL/MariaDB (DB_* dari .env, database cpns_phpunit). Midtrans ditiru dengan Http::fake.
class PembayaranTest extends TestCase
{
    use RefreshDatabase;

    private const KEY = 'SB-Mid-server-tes';

    protected function setUp(): void
    {
        parent::setUp();
        config(['cpns.midtrans.server_key' => self::KEY, 'cpns.midtrans.signature_key' => self::KEY, 'cpns.midtrans.client_key' => 'SB-Mid-client-tes']);
        Http::fake(['*snap/v1/transactions' => Http::response(['token' => 'tok123', 'redirect_url' => 'https://pay.test/x'], 201)]);
    }

    private function agen(string $tipe = 'nominal', float $nilai = 10000, string $kode = 'BUDI01'): int
    {
        $id = DB::table('users')->insertGetId(['username' => 'agen1', 'nama' => 'Agen Satu', 'password_hash' => password_hash('passagen1', PASSWORD_BCRYPT), 'role' => 'agen', 'dibuat' => now()]);
        DB::table('agen')->insert(['user_id' => $id, 'kode' => $kode, 'komisi_tipe' => $tipe, 'komisi_nilai' => $tipe === 'persen' ? (int) round($nilai * 100) : (int) $nilai]);

        return $id;
    }

    private function daftar(array $extra = [], string $username = 'peserta1')
    {
        // OTP email ditanam langsung di cache (alur kirim/cek kodenya diuji di AuthEmailTest)
        $email = "$username@tes.test";
        Cache::put("otp:daftar:$email", ['h' => hash('sha256', '123456'), 'salah' => 0], 600);

        return $this->postJson('/api/daftar', $extra + ['username' => $username, 'email' => $email, 'otp' => '123456', 'nama' => 'Peserta', 'password' => 'rahasia123']);
    }

    public function test_sandbox_menutup_pendaftaran_kecuali_kode_tes(): void
    {
        config(['cpns.midtrans.production' => false, 'cpns.kode_tes' => 'TESKU']);
        $this->daftar()->assertStatus(403);
        $this->assertSame(0, DB::table('pesanan')->count());
        $this->daftar(['kode' => 'TESKU'])->assertOk();
    }

    private function notif(string $orderId, int $gross, string $status = 'settlement', string $tipe = 'qris', ?string $sig = null)
    {
        $gs = number_format($gross, 2, '.', '');
        $p = ['order_id' => $orderId, 'status_code' => '200', 'gross_amount' => $gs, 'transaction_status' => $status, 'payment_type' => $tipe, 'fraud_status' => 'accept'];
        $p['signature_key'] = $sig ?? hash('sha512', $orderId.'200'.$gs.self::KEY);

        return $this->postJson('/api/midtrans/notifikasi', $p);
    }

    private function loginSebagai(string $u, string $p): array
    {
        $r = $this->postJson('/api/auth/login', ['username' => $u, 'password' => $p]);
        $r->assertOk();

        return ['sesi' => $r->getCookie('sesi', false)->getValue()];
    }

    public function test_info_paket_publik_memuat_harga_dan_jumlah_soal(): void
    {
        $r = $this->getJson('/api/paket')->assertOk()->assertJsonPath('data.harga', 47000)->assertJsonPath('data.diskonReferal', 2000);
        $s = $r->json('data.soal');
        $this->assertSame($s['TWK'] + $s['TIU'] + $s['TKP'], $s['total']);
        $this->assertGreaterThan(0, $s['total']);
        $this->assertSame(6, $s['paket']);
    }

    public function test_daftar_tanpa_kode_membuat_pesanan_pending_dan_belum_ada_user(): void
    {
        $r = $this->daftar()->assertOk()->assertJsonPath('data.bayar', 47000)->assertJsonPath('data.snapToken', 'tok123');
        $this->assertSame(0, DB::table('users')->where('username', 'peserta1')->count());
        $this->assertSame('pending', DB::table('pesanan')->where('order_id', $r->json('data.orderId'))->value('status'));
    }

    public function test_kode_referal_memberi_diskon_dan_kode_salah_ditolak(): void
    {
        $this->agen();
        $this->daftar(['kode' => 'budi01'])->assertOk()->assertJsonPath('data.bayar', 45000)->assertJsonPath('data.diskon', 2000);
        $this->daftar(['kode' => 'NGAWUR'], 'peserta2')->assertStatus(400)->assertJsonPath('message', 'Kode referal tidak valid');
    }

    public function test_kode_tes_menagih_3000_hanya_bila_diaktifkan_di_env(): void
    {
        $this->daftar(['kode' => 'RAHASIA'])->assertStatus(400); // KODE_TES kosong: dianggap kode referal biasa
        config(['cpns.kode_tes' => 'RAHASIA']);
        $this->daftar(['kode' => 'rahasia'], 'peserta2')->assertOk()->assertJsonPath('data.bayar', 3000)->assertJsonPath('data.diskon', 0);
    }

    public function test_agen_tidak_bisa_pakai_kode_sendiri_dan_username_ganda_ditolak(): void
    {
        $this->agen();
        $this->daftar(['kode' => 'BUDI01'], 'agen1')->assertStatus(409); // username agen1 sudah ada
        $this->daftar();
        $this->daftar()->assertStatus(409)->assertJsonPath('message', 'Username sudah dipakai');
    }

    public function test_gagal_dari_midtrans_tidak_meninggalkan_pesanan(): void
    {
        Http::swap(new \Illuminate\Http\Client\Factory); // buang fake bawaan setUp
        Http::fake(['*snap/v1/transactions' => Http::response(['error' => 'x'], 401)]);
        $this->daftar()->assertStatus(502);
        $this->assertSame(0, DB::table('pesanan')->count());
    }

    public function test_webhook_signature_salah_ditolak(): void
    {
        $oid = $this->daftar()->json('data.orderId');
        $this->notif($oid, 47000, 'settlement', 'qris', 'salah')->assertStatus(403);
        $this->assertSame('pending', DB::table('pesanan')->value('status'));
    }

    public function test_nominal_tidak_cocok_ditolak(): void
    {
        $oid = $this->daftar()->json('data.orderId');
        $this->notif($oid, 1000)->assertStatus(400);
        $this->assertSame(0, DB::table('users')->where('username', 'peserta1')->count());
    }

    public function test_lunas_membuat_akun_dan_komisi_dan_idempoten(): void
    {
        $agen = $this->agen('persen', 30);
        $oid = $this->daftar(['kode' => 'BUDI01'])->json('data.orderId');
        $this->notif($oid, 45000, 'settlement', 'qris')->assertOk();
        $this->notif($oid, 45000, 'settlement', 'qris')->assertOk(); // webhook terkirim dua kali

        $this->assertSame(1, DB::table('users')->where('username', 'peserta1')->where('aktif', 1)->count());
        $this->assertSame(1, DB::table('komisi')->count());
        $k = DB::table('komisi')->first();
        $this->assertSame($agen, (int) $k->agen_id);
        $this->assertSame(13405, (int) $k->jumlah); // (45000 - 315) * 30%
        $this->assertSame('tertahan', $k->status);
        $this->loginSebagai('peserta1', 'rahasia123'); // password yang didaftarkan berlaku
    }

    public function test_status_menanyakan_midtrans_bila_webhook_belum_sampai(): void
    {
        $oid = $this->daftar()->json('data.orderId');
        Http::fake(['*/v2/*/status' => Http::response(['order_id' => $oid, 'status_code' => '200', 'gross_amount' => '47000.00', 'transaction_status' => 'settlement', 'payment_type' => 'qris'])]);

        $this->getJson("/api/daftar/status/$oid")->assertOk()->assertJsonPath('data.status', 'lunas');
        $this->assertSame(1, DB::table('users')->where('username', 'peserta1')->count());
    }

    public function test_laporan_admin_menghitung_kotor_biaya_komisi_dan_bersih(): void
    {
        $this->agen('persen', 30);
        $oid = $this->daftar(['kode' => 'BUDI01'])->json('data.orderId');
        $this->notif($oid, 45000, 'settlement', 'qris');
        DB::table('users')->insert(['username' => 'bos', 'nama' => 'Bos', 'password_hash' => password_hash('rahasia123', PASSWORD_BCRYPT), 'role' => 'admin', 'dibuat' => now()]);
        $c = $this->loginSebagai('bos', 'rahasia123');

        $d = $this->withCredentials()->withUnencryptedCookies($c)->getJson('/api/admin/laporan')->assertOk()->json('data');
        $this->assertSame(45000, $d['kotor']);
        $this->assertSame(315, $d['biayaGateway']); // qris 0,7%
        $this->assertSame(13405, $d['komisi']);
        $this->assertSame(45000 - 315 - 13405, $d['bersih']);
        $this->assertSame(1, $d['pembeli']);
        $this->assertCount(1, $d['bulanan']);
    }

    public function test_admin_menjadikan_peserta_agen_dan_batas_menurunkannya(): void
    {
        $oid = $this->daftar()->json('data.orderId');
        $this->notif($oid, 47000, 'settlement', 'qris');
        $uid = (int) DB::table('users')->where('username', 'peserta1')->value('id');
        DB::table('users')->insert(['username' => 'bos', 'nama' => 'Bos', 'password_hash' => password_hash('rahasia123', PASSWORD_BCRYPT), 'role' => 'admin', 'dibuat' => now()]);
        $c = $this->loginSebagai('bos', 'rahasia123');
        $put = fn (array $f) => $this->withCredentials()->withUnencryptedCookies($c)->putJson("/api/admin/users/$uid", $f + ['nama' => 'Peserta Satu', 'aktif' => true]);

        $put(['role' => 'agen'])->assertStatus(400); // tanpa kode & komisi
        $put(['role' => 'agen', 'kode' => 'PES001', 'komisi_tipe' => 'nominal', 'komisi_nilai' => 5000])->assertOk();
        $this->assertSame('agen', DB::table('users')->where('id', $uid)->value('role'));
        $this->assertSame(5000, (int) DB::table('agen')->where('user_id', $uid)->value('komisi_nilai'));

        $put(['role' => 'user'])->assertOk(); // belum ada komisi: boleh turun, baris agen hilang
        $this->assertSame(0, DB::table('agen')->where('user_id', $uid)->count());

        $put(['role' => 'agen', 'kode' => 'PES001', 'komisi_tipe' => 'nominal', 'komisi_nilai' => 5000])->assertOk();
        $o2 = $this->daftar(['kode' => 'PES001'], 'pembeli2')->json('data.orderId');
        $this->notif($o2, 45000, 'settlement', 'qris');
        $put(['role' => 'user'])->assertStatus(409); // sudah punya komisi
    }

    public function test_gagal_dan_kedaluwarsa_tidak_membuat_akun(): void
    {
        $o1 = $this->daftar()->json('data.orderId');
        $o2 = $this->daftar([], 'peserta2')->json('data.orderId');
        $this->notif($o1, 47000, 'expire')->assertOk();
        $this->notif($o2, 47000, 'deny')->assertOk();
        $this->assertSame(0, DB::table('users')->where('role', 'user')->count());
        $this->assertSame('kedaluwarsa', DB::table('pesanan')->where('order_id', $o1)->value('status'));
        $this->assertSame('gagal', DB::table('pesanan')->where('order_id', $o2)->value('status'));
    }

    public function test_refund_menonaktifkan_akun_dan_membatalkan_komisi_tertahan(): void
    {
        $this->agen();
        $oid = $this->daftar(['kode' => 'BUDI01'])->json('data.orderId');
        $this->notif($oid, 45000)->assertOk();
        $this->notif($oid, 45000, 'refund')->assertOk();
        $this->assertSame(0, (int) DB::table('users')->where('username', 'peserta1')->value('aktif'));
        $this->assertSame('batal', DB::table('komisi')->value('status'));
        $this->assertSame('refund', DB::table('pesanan')->value('status'));
    }

    private function sediakanSaldo(int $agen, int $jumlah, bool $sudahLewatTahan = true): void
    {
        $pid = DB::table('pesanan')->insertGetId(['order_id' => 'X'.uniqid(), 'username' => 'u'.uniqid(), 'nama' => 'n', 'password_hash' => 'x', 'agen_id' => $agen, 'harga' => 47000, 'bayar' => 47000, 'status' => 'lunas', 'dibuat' => now()]);
        DB::table('komisi')->insert(['agen_id' => $agen, 'pesanan_id' => $pid, 'jumlah' => $jumlah, 'tersedia_pada' => $sudahLewatTahan ? now()->subDay() : now()->addDays(3), 'dibuat' => now()]);
    }

    public function test_pencairan_minimum_masa_tahan_dan_persetujuan_admin(): void
    {
        $agen = $this->agen();
        $this->sediakanSaldo($agen, 30000);
        $this->sediakanSaldo($agen, 30000, false); // belum lewat masa tahan, tidak ikut
        $c = $this->loginSebagai('agen1', 'passagen1');

        $this->withCredentials()->withUnencryptedCookies($c)->getJson('/api/agen/ringkasan')->assertOk()->assertJsonPath('data.tersedia', 30000)->assertJsonPath('data.ditahan', 30000);
        $this->withCredentials()->withUnencryptedCookies($c)->postJson('/api/agen/pencairan', ['rekening' => 'BCA 123 a.n. Agen'])->assertStatus(400); // 30rb < 50rb

        $this->sediakanSaldo($agen, 25000);
        $r = $this->withCredentials()->withUnencryptedCookies($c)->postJson('/api/agen/pencairan', ['rekening' => 'BCA 123 a.n. Agen'])->assertOk()->assertJsonPath('data.jumlah', 55000);
        $this->withCredentials()->withUnencryptedCookies($c)->postJson('/api/agen/pencairan', ['rekening' => 'BCA 123 a.n. Agen'])->assertStatus(400); // tidak bisa dua kali

        DB::table('users')->insert(['username' => 'adm', 'nama' => 'Adm', 'password_hash' => password_hash('passadmin1', PASSWORD_BCRYPT), 'role' => 'admin', 'dibuat' => now()]);
        $a = $this->loginSebagai('adm', 'passadmin1');
        $this->withCredentials()->withUnencryptedCookies($c)->getJson('/api/admin/pencairan')->assertStatus(403); // agen bukan admin
        $this->withCredentials()->withUnencryptedCookies($a)->putJson('/api/admin/pencairan/'.$r->json('data.id'), ['status' => 'dibayar'])->assertOk();
        $this->withCredentials()->withUnencryptedCookies($a)->putJson('/api/admin/pencairan/'.$r->json('data.id'), ['status' => 'ditolak'])->assertStatus(409); // sudah diproses
        $this->withCredentials()->withUnencryptedCookies($c)->getJson('/api/agen/ringkasan')->assertJsonPath('data.dibayar', 55000)->assertJsonPath('data.tersedia', 0);
    }

    public function test_pencairan_ditolak_mengembalikan_saldo(): void
    {
        $agen = $this->agen();
        $this->sediakanSaldo($agen, 60000);
        $c = $this->loginSebagai('agen1', 'passagen1');
        $pid = $this->withCredentials()->withUnencryptedCookies($c)->postJson('/api/agen/pencairan', ['rekening' => 'DANA 0812 a.n. Agen'])->json('data.id');
        DB::table('users')->insert(['username' => 'adm', 'nama' => 'Adm', 'password_hash' => password_hash('passadmin1', PASSWORD_BCRYPT), 'role' => 'admin', 'dibuat' => now()]);
        $a = $this->loginSebagai('adm', 'passadmin1');
        $this->withCredentials()->withUnencryptedCookies($a)->putJson("/api/admin/pencairan/$pid", ['status' => 'ditolak', 'catatan' => 'rekening salah'])->assertOk();
        $this->withCredentials()->withUnencryptedCookies($c)->getJson('/api/agen/ringkasan')->assertJsonPath('data.tersedia', 60000)->assertJsonPath('data.diminta', 0);
    }

    public function test_admin_tambah_peserta_manual_dengan_kode_referal_mencatat_komisi(): void
    {
        $agen = $this->agen('persen', 10, 'BUDI01');
        DB::table('users')->insert(['username' => 'adm', 'nama' => 'Adm', 'password_hash' => password_hash('passadmin1', PASSWORD_BCRYPT), 'role' => 'admin', 'dibuat' => now()]);
        $a = $this->loginSebagai('adm', 'passadmin1');
        $tambah = fn ($x) => $this->withCredentials()->withUnencryptedCookies($a)->postJson('/api/admin/users', $x + ['nama' => 'Peserta WA', 'password' => 'rahasia123', 'role' => 'user']);

        $tambah(['email' => 'salah@mail.com', 'referal' => 'NGAWUR'])->assertStatus(400)->assertJsonPath('message', 'Kode referal tidak valid');
        $this->assertFalse(DB::table('users')->where('email', 'salah@mail.com')->exists());
        $tambah(['username' => 'wa.adm', 'referal' => 'BUDI01', 'role' => 'admin'])->assertStatus(400);

        $tambah(['email' => 'biasa@mail.com'])->assertOk();
        $tambah(['email' => 'Ref.WA@Mail.com', 'referal' => 'budi01'])->assertOk()->assertJsonPath('data.username', 'ref.wa');
        $p = DB::table('pesanan')->sole();
        $this->assertSame(['ref.wa', 'ref.wa@mail.com', 'lunas', 'manual', 45000, $agen], [$p->username, $p->email, $p->status, $p->metode, (int) $p->bayar, (int) $p->agen_id]);
        $this->assertSame((int) DB::table('users')->where('email', 'ref.wa@mail.com')->value('id'), (int) $p->user_id);
        $this->assertSame(4500, (int) DB::table('komisi')->where('pesanan_id', $p->id)->value('jumlah')); // 10% dari 45.000, tanpa biaya gateway
        $this->loginSebagai('ref.wa@mail.com', 'rahasia123');
    }

    public function test_admin_tambah_peserta_wajib_email_dan_bisa_isi_email_akun_lama(): void
    {
        DB::table('users')->insert(['username' => 'adm', 'nama' => 'Adm', 'password_hash' => password_hash('passadmin1', PASSWORD_BCRYPT), 'role' => 'admin', 'dibuat' => now()]);
        $a = $this->loginSebagai('adm', 'passadmin1');
        $tambah = fn ($x) => $this->withCredentials()->withUnencryptedCookies($a)->postJson('/api/admin/users', $x + ['nama' => 'Peserta WA', 'password' => 'rahasia123', 'role' => 'user']);

        $tambah(['username' => 'tanpa.email'])->assertStatus(400);
        $tambah(['email' => 'bukan-email'])->assertStatus(400);
        $tambah(['email' => 'sama@mail.com'])->assertOk()->assertJsonPath('data.username', 'sama');
        $tambah(['email' => 'sama@mail.com'])->assertStatus(409);
        $this->assertNotSame('sama', $tambah(['email' => 'sama@lain.com'])->assertOk()->json('data.username')); // username bentrok diberi angka
        $tambah(['username' => 'adm2', 'role' => 'admin'])->assertOk(); // admin boleh tanpa email

        // akun WA lama tanpa email: admin mengisi emailnya lewat ubah, lalu bisa masuk pakai email
        DB::table('users')->insert(['username' => 'lama', 'nama' => 'Lama', 'password_hash' => password_hash('rahasia123', PASSWORD_BCRYPT), 'role' => 'user', 'dibuat' => now()]);
        $id = DB::table('users')->where('username', 'lama')->value('id');
        $ubah = fn ($x) => $this->withCredentials()->withUnencryptedCookies($a)->putJson("/api/admin/users/$id", $x + ['nama' => 'Lama', 'role' => 'user', 'aktif' => true]);
        $ubah(['email' => 'sama@mail.com'])->assertStatus(409);
        $ubah(['email' => 'lama@mail.com'])->assertOk();
        $ubah([])->assertOk(); // email kosong tidak menghapus email yang ada
        $this->assertSame('lama@mail.com', DB::table('users')->where('id', $id)->value('email'));
        $this->loginSebagai('lama@mail.com', 'rahasia123');
    }

    public function test_admin_membuat_agen_persen_dan_nominal(): void
    {
        DB::table('users')->insert(['username' => 'adm', 'nama' => 'Adm', 'password_hash' => password_hash('passadmin1', PASSWORD_BCRYPT), 'role' => 'admin', 'dibuat' => now()]);
        $a = $this->loginSebagai('adm', 'passadmin1');
        $buat = fn ($x) => $this->withCredentials()->withUnencryptedCookies($a)->postJson('/api/admin/agen', $x + ['nama' => 'Agen', 'password' => 'passagen1']);
        $buat(['username' => 'agen.x1', 'kode' => 'KODE01', 'komisi_tipe' => 'persen', 'komisi_nilai' => 12.5])->assertOk();
        $buat(['username' => 'agen.x2', 'kode' => 'KODE02', 'komisi_tipe' => 'nominal', 'komisi_nilai' => 10000])->assertOk();
        $buat(['username' => 'agen.x3', 'kode' => 'KODE01', 'komisi_tipe' => 'nominal', 'komisi_nilai' => 10000])->assertStatus(409)->assertJsonPath('message', 'Kode referal sudah dipakai');
        $buat(['username' => 'agen.x4', 'kode' => 'KODE04', 'komisi_tipe' => 'persen', 'komisi_nilai' => 150])->assertStatus(400);
        $this->assertSame(1250, (int) DB::table('agen')->where('kode', 'KODE01')->value('komisi_nilai'));
        $daftar = collect($this->withCredentials()->withUnencryptedCookies($a)->getJson('/api/admin/agen')->assertOk()->json('data'))->keyBy('kode');
        $this->assertSame(12.5, (float) $daftar['KODE01']['komisiNilai']);
        $this->assertSame(10000, $daftar['KODE02']['komisiNilai']);
    }
}
