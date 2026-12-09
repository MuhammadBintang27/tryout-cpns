<?php

namespace Tests\Feature;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Mail;
use Tests\TestCase;

// Butuh MySQL/MariaDB (database cpns_phpunit). Email ditangkap oleh MAIL_MAILER=array dari phpunit.xml.
class AuthEmailTest extends TestCase
{
    use RefreshDatabase;

    private function user(string $email = 'budi@tes.test'): int
    {
        return DB::table('users')->insertGetId(['username' => 'budi', 'email' => $email, 'nama' => 'Budi', 'password_hash' => password_hash('lamapass1', PASSWORD_BCRYPT), 'role' => 'user', 'dibuat' => now()]);
    }

    /** Kode 6 digit dari email terakhir yang terkirim. */
    private function kodeTerkirim(): string
    {
        $pesan = app('mailer')->getSymfonyTransport()->messages()->last();
        preg_match('/\b(\d{6})\b/', $pesan->getOriginalMessage()->getSubject(), $m);

        return $m[1];
    }

    public function test_email_kode_punya_bagian_html_dan_teks_dengan_kode_yang_sama(): void
    {
        $this->user();
        $this->postJson('/api/auth/lupa', ['email' => 'budi@tes.test'])->assertOk();
        $kode = $this->kodeTerkirim();
        $pesan = app('mailer')->getSymfonyTransport()->messages()->last()->getOriginalMessage();
        $this->assertStringContainsString("Kode kamu: $kode", $pesan->getTextBody());
        $this->assertStringContainsString($kode, $pesan->getHtmlBody());
        $this->assertStringContainsString('Reset password', $pesan->getHtmlBody());
        $this->assertSame("Kode reset password: $kode", $pesan->getSubject());
    }

    public function test_login_bisa_pakai_username_atau_email(): void
    {
        $this->user();
        $this->postJson('/api/auth/login', ['username' => 'budi', 'password' => 'lamapass1'])->assertOk();
        $this->postJson('/api/auth/login', ['username' => ' Budi@Tes.Test ', 'password' => 'lamapass1'])->assertOk();
        $this->postJson('/api/auth/login', ['username' => 'budi@tes.test', 'password' => 'salah'])->assertStatus(401);
    }

    public function test_daftar_butuh_kode_email_yang_benar(): void
    {
        Http::fake(['*snap/v1/transactions' => Http::response(['token' => 't', 'redirect_url' => 'https://pay.test'], 201)]);
        $body = ['username' => 'baru1', 'email' => 'baru@tes.test', 'nama' => 'Baru', 'password' => 'rahasia123'];

        $this->postJson('/api/daftar', $body + ['otp' => '000000'])->assertStatus(400); // belum minta kode
        $this->postJson('/api/auth/otp-daftar', ['email' => 'baru@tes.test'])->assertOk();
        $kode = $this->kodeTerkirim();
        $salah = $kode === '111111' ? '222222' : '111111';
        $this->postJson('/api/daftar', $body + ['otp' => $salah])->assertStatus(400)->assertJsonPath('message', 'Kode verifikasi email salah atau sudah kedaluwarsa');
        $this->postJson('/api/daftar', $body + ['otp' => $kode])->assertOk();
        $this->assertSame('baru@tes.test', DB::table('pesanan')->value('email'));
        // kode sekali pakai
        $this->postJson('/api/daftar', ['username' => 'baru2'] + $body + ['otp' => $kode])->assertStatus(400);
    }

    public function test_daftar_tanpa_username_membuat_username_dari_email(): void
    {
        Http::fake(['*snap/v1/transactions' => Http::response(['token' => 't', 'redirect_url' => 'https://pay.test'], 201)]);
        $this->user('lain@tes.test'); // username "budi" sudah dipakai akun lain
        $this->postJson('/api/auth/otp-daftar', ['email' => 'Budi@Tes2.test'])->assertOk();
        $this->postJson('/api/daftar', ['email' => 'Budi@Tes2.test', 'otp' => $this->kodeTerkirim(), 'nama' => 'Budi Dua', 'password' => 'rahasia123'])->assertOk();

        $p = DB::table('pesanan')->first();
        $this->assertSame('budi@tes2.test', $p->email);
        $this->assertMatchesRegularExpression('/^budi\d{3,5}$/', $p->username); // bentrok diberi angka
        // data pengguna yang dikirim saat masuk ikut membawa email (ditampilkan di sidebar)
        $this->postJson('/api/auth/login', ['username' => 'lain@tes.test', 'password' => 'lamapass1'])->assertOk()->assertJsonPath('data.email', 'lain@tes.test');
    }

    public function test_lima_kali_salah_menghanguskan_kode(): void
    {
        $this->postJson('/api/auth/otp-daftar', ['email' => 'baru@tes.test'])->assertOk();
        $kode = $this->kodeTerkirim();
        $salah = $kode === '111111' ? '222222' : '111111';
        $body = ['username' => 'baru1', 'email' => 'baru@tes.test', 'nama' => 'Baru', 'password' => 'rahasia123'];
        for ($i = 0; $i < 5; $i++) {
            $this->postJson('/api/daftar', $body + ['otp' => $salah])->assertStatus(400);
        }
        $this->postJson('/api/daftar', $body + ['otp' => $kode])->assertStatus(400); // sudah hangus walau kodenya benar
    }

    public function test_kirim_kode_dibatasi_per_email_dan_menolak_email_terdaftar(): void
    {
        $this->user();
        $this->postJson('/api/auth/otp-daftar', ['email' => 'budi@tes.test'])->assertStatus(409);
        $this->postJson('/api/auth/otp-daftar', ['email' => 'bukan-email'])->assertStatus(400);
        $this->postJson('/api/auth/otp-daftar', ['email' => 'baru@tes.test'])->assertOk();
        $this->postJson('/api/auth/otp-daftar', ['email' => 'baru@tes.test'])->assertStatus(429); // jeda 1 menit
    }

    public function test_lupa_password_mengganti_password_dan_mencabut_sesi(): void
    {
        $id = $this->user();
        DB::table('users')->where('id', $id)->update(['session_id' => 'x', 'sesi_exp' => now()->addDay()]);

        $this->postJson('/api/auth/lupa', ['email' => 'budi@tes.test'])->assertOk();
        $kode = $this->kodeTerkirim();
        $this->postJson('/api/auth/reset', ['email' => 'budi@tes.test', 'kode' => $kode, 'baru' => 'pendek'])->assertStatus(400);
        $this->postJson('/api/auth/reset', ['email' => 'budi@tes.test', 'kode' => $kode, 'baru' => 'passbaru123'])->assertOk();
        $this->assertNull(DB::table('users')->where('id', $id)->value('session_id'));
        $this->postJson('/api/auth/login', ['username' => 'budi', 'password' => 'lamapass1'])->assertStatus(401);
        $this->postJson('/api/auth/login', ['username' => 'budi', 'password' => 'passbaru123'])->assertOk();
        $this->postJson('/api/auth/reset', ['email' => 'budi@tes.test', 'kode' => $kode, 'baru' => 'passlagi123'])->assertStatus(400); // kode sekali pakai
    }

    public function test_lupa_password_tidak_membocorkan_email_terdaftar(): void
    {
        Mail::fake();
        $this->postJson('/api/auth/lupa', ['email' => 'tidakada@tes.test'])->assertOk();
        Mail::assertNothingSent();
    }
}
