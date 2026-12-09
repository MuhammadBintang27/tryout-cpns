<?php

namespace Tests\Feature;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;
use Tests\TestCase;

// Butuh MySQL/MariaDB. Token Google ditiru: ditandatangani kunci RSA buatan tes, sertifikat "Google" lewat Http::fake.
class GoogleTest extends TestCase
{
    use RefreshDatabase;

    private const CID = 'klien-tes.apps.googleusercontent.com';

    private $kunci;

    protected function setUp(): void
    {
        parent::setUp();
        config(['cpns.google_client_id' => self::CID, 'cpns.midtrans.server_key' => 'SB-Mid-server-tes', 'cpns.midtrans.client_key' => 'x']);
        $this->kunci = $this->buatKunci();
        if (! $this->kunci) {
            // PHP Windows tanpa openssl.cnf: jalankan dengan OPENSSL_CONF=C:/xampp/php/extras/ssl/openssl.cnf
            $this->markTestSkipped('OpenSSL tidak bisa membuat kunci RSA di lingkungan ini');
        }
        $k = $this->kunci;
        $csr = openssl_csr_new(['commonName' => 'tes'], $k);
        openssl_x509_export(openssl_csr_sign($csr, null, $k, 1), $pem);
        Http::fake([
            '*oauth2/v1/certs' => Http::response(['kid1' => $pem]),
            '*snap/v1/transactions' => Http::response(['token' => 'tok', 'redirect_url' => 'https://pay.test'], 201),
        ]);
    }

    private function buatKunci()
    {
        return openssl_pkey_new(['private_key_bits' => 2048, 'private_key_type' => OPENSSL_KEYTYPE_RSA]);
    }

    private function token(array $ubah = [], $kunci = null): string
    {
        $b64 = fn ($s) => rtrim(strtr(base64_encode($s), '+/', '-_'), '=');
        $h = $b64(json_encode(['alg' => 'RS256', 'kid' => 'kid1']));
        $p = $b64(json_encode($ubah + ['iss' => 'https://accounts.google.com', 'aud' => self::CID, 'exp' => time() + 3600, 'email' => 'budi@gmail.test', 'email_verified' => true, 'name' => 'Budi Santoso']));
        openssl_sign("$h.$p", $sig, $kunci ?? $this->kunci, OPENSSL_ALGO_SHA256);

        return "$h.$p.".$b64($sig);
    }

    private function user(string $email = 'budi@gmail.test', int $aktif = 1, string $username = 'budi'): void
    {
        DB::table('users')->insert(['username' => $username, 'email' => $email, 'nama' => 'Budi', 'password_hash' => password_hash('x', PASSWORD_BCRYPT), 'role' => 'user', 'aktif' => $aktif, 'dibuat' => now()]);
    }

    public function test_masuk_dengan_google_untuk_email_terdaftar(): void
    {
        $this->user();
        $r = $this->postJson('/api/auth/google', ['credential' => $this->token()])->assertOk()->assertJsonPath('data.username', 'budi');
        $this->assertNotNull($r->getCookie('sesi', false));
        $this->assertNotNull(DB::table('users')->where('username', 'budi')->value('session_id'));
    }

    public function test_email_google_belum_terdaftar_ditolak_dengan_arahan_daftar(): void
    {
        $this->postJson('/api/auth/google', ['credential' => $this->token()])->assertStatus(404);
    }

    public function test_akun_nonaktif_tidak_bisa_masuk(): void
    {
        $this->user(aktif: 0);
        $this->postJson('/api/auth/google', ['credential' => $this->token()])->assertStatus(403);
    }

    public function test_token_yang_tidak_sah_ditolak(): void
    {
        $this->user();
        $kasus = [
            'tanda tangan kunci lain' => $this->token([], $this->buatKunci()),
            'aud aplikasi lain' => $this->token(['aud' => 'lain.apps.googleusercontent.com']),
            'sudah kedaluwarsa' => $this->token(['exp' => time() - 10]),
            'email belum diverifikasi' => $this->token(['email_verified' => false]),
            'penerbit bukan Google' => $this->token(['iss' => 'https://evil.test']),
            'bukan jwt' => 'abc',
        ];
        foreach ($kasus as $nama => $t) {
            $this->postJson('/api/auth/google', ['credential' => $t])->assertStatus(401, $nama);
        }
        config(['cpns.google_client_id' => '']); // fitur mati: token yang sah pun ditolak
        $this->postJson('/api/auth/google', ['credential' => $this->token(['aud' => ''])])->assertStatus(401);
    }

    public function test_daftar_dengan_google_tanpa_otp_dan_password(): void
    {
        $r = $this->postJson('/api/daftar', ['google' => $this->token(), 'nama' => ''])->assertOk();
        $p = DB::table('pesanan')->where('order_id', $r->json('data.orderId'))->first();
        $this->assertSame('budi@gmail.test', $p->email);
        $this->assertSame('budi', $p->username); // dari bagian depan email
        $this->assertSame('Budi Santoso', $p->nama); // nama dari Google bila form kosong
    }

    public function test_daftar_dengan_google_menolak_email_yang_sudah_terdaftar_dan_username_bentrok_diberi_angka(): void
    {
        $this->user('lain@gmail.test'); // username "budi" sudah dipakai akun lain
        $r = $this->postJson('/api/daftar', ['google' => $this->token()])->assertOk();
        $u = DB::table('pesanan')->where('order_id', $r->json('data.orderId'))->value('username');
        $this->assertMatchesRegularExpression('/^budi\d{3,5}$/', $u);

        $this->user('budi@gmail.test', 1, 'budi2'); // sekarang emailnya sudah terdaftar
        $this->postJson('/api/daftar', ['google' => $this->token()])->assertStatus(409);
    }

    public function test_daftar_dengan_token_google_palsu_ditolak(): void
    {
        $this->postJson('/api/daftar', ['google' => $this->token(['aud' => 'lain']), 'nama' => 'X'])->assertStatus(400);
    }
}
