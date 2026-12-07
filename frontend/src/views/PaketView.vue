<script setup>
import { computed, onMounted, ref } from 'vue'
import { get } from '@/api/http'
import { rupiah } from '@/utils/bisnis'
import { KAT, URUT, katStyle } from '@/utils/kategori'
import CapLulus from '@/components/CapLulus.vue'
import ContohSoal from '@/components/ContohSoal.vue'
import PublikLayout from '@/components/PublikLayout.vue'

const info = ref(null)
onMounted(async () => (info.value = await get('/paket').catch(() => null)))

const id = (n) => Number(n).toLocaleString('id-ID')
const harga = computed(() => (info.value ? rupiah(info.value.harga) : 'Rp47.000'))
const hargaCoret = computed(() => (info.value?.hargaCoret > info.value?.harga ? rupiah(info.value.hargaCoret) : ''))
// dibulatkan ke bawah per 100 supaya tetap benar saat soal bertambah
const jumlahSoal = computed(() => (info.value ? id(Math.floor(info.value.soal.total / 100) * 100) + '+' : 'Ribuan'))

// peta nomor di layar contoh: j = sudah dijawab, c = sedang dibuka, sisanya belum
const nomor = Array.from({ length: 35 }, (_, i) => ({ n: i + 1, s: i === 11 ? 'c' : i < 11 || [13, 14, 17, 20].includes(i) ? 'j' : '' }))

const FITUR = [
  { ikon: 'pi-stopwatch', judul: 'Try out ala CAT', isi: '110 soal dalam 100 menit dengan komposisi sama seperti SKD asli: 30 TWK, 35 TIU, dan 45 TKP. Biasakan ritme dan waktumu.' },
  { ikon: 'pi-book', judul: 'Pembahasan di setiap soal', isi: 'Bukan cuma kunci jawaban. Ada konsepnya, alasan jawaban benar, dan kenapa pilihan lain salah.' },
  { ikon: 'pi-chart-bar', judul: 'Nilai & status lulus langsung', isi: 'Selesai try out, nilai TWK, TIU, TKP muncul bersama status lulus passing grade per bagian.' },
  { ikon: 'pi-graduation-cap', judul: 'Belajar per materi', isi: 'Latihan dikelompokkan per topik dengan rangkuman singkat, dan progres belajarmu tersimpan.' },
  { ikon: 'pi-th-large', judul: '6 paket tetap + paket acak', isi: 'Paket tetap untuk membandingkan kemajuanmu dari waktu ke waktu, paket acak supaya soal selalu terasa baru.' },
  { ikon: 'pi-chart-line', judul: 'Riwayat nilai', isi: 'Semua hasil try out tersimpan. Lihat grafik perkembanganmu dan buka lagi pembahasannya kapan pun.' },
]

const LANGKAH = [
  { judul: 'Daftar', isi: 'Isi nama, username, dan password. Punya kode referal dari agen? Masukkan di sini untuk potongan harga.' },
  { judul: 'Bayar', isi: 'Bayar lewat halaman pembayaran Midtrans yang terbuka langsung di situs ini.' },
  { judul: 'Latihan', isi: 'Akun aktif otomatis setelah pembayaran terkonfirmasi. Masuk, pilih materi atau langsung try out.' },
]

const DAFTAR_ISI = [
  'Soal TWK, TIU, dan TKP lengkap dengan pembahasan',
  'Try out 110 soal / 100 menit, nilai langsung keluar',
  '6 paket tetap + paket acak',
  'Rangkuman dan latihan per materi',
  'Riwayat nilai dan progres belajar tersimpan',
  'Bayar sekali, tanpa langganan',
]

const FAQ = [
  ['Bayarnya sekali atau langganan?', 'Sekali bayar, tanpa langganan. Akses berlaku selama layanan beroperasi.'],
  ['Ini soal asli CPNS?', 'Bukan soal resmi. Soal disusun mengikuti format, komposisi, dan passing grade SKD, untuk latihan. Kami tidak menjamin kelulusan, yang menentukan tetap usaha dan persiapanmu.'],
  ['Bisa dipakai di beberapa perangkat?', 'Satu akun hanya bisa aktif di satu perangkat dalam satu waktu. Kalau kamu masuk di perangkat baru, perangkat sebelumnya otomatis keluar.'],
  ['Bayarnya pakai apa?', 'Lewat Midtrans, di halaman pembayaran yang terbuka di situs ini. Metode yang tersedia (misalnya QRIS, e-wallet, atau transfer bank) tampil di halaman pembayaran.'],
  ['Kapan akunku aktif?', 'Otomatis setelah pembayaran terkonfirmasi, biasanya dalam hitungan detik sampai beberapa menit. Halaman daftar berubah sendiri begitu akunmu siap.'],
  ['Bagaimana kalau mau refund?', 'Ada kebijakan pengembalian dana yang jelas. Baca selengkapnya di halaman Kebijakan Pengembalian Dana.'],
]
</script>

<template>
  <PublikLayout class="lp">
    <!-- HERO -->
    <section class="hero">
      <div class="in hero-grid">
        <div>
          <span class="chip aksen">Latihan SKD CPNS</span>
          <h1>Kata Mamah<br />harus <em>CPNS.</em></h1>
          <p class="lead">
            Ya udah, latihan dulu yang santuy. <b>{{ jumlahSoal }} soal SKD</b> lengkap dengan pembahasan, try out ala CAT, dan nilai langsung keluar.
          </p>
          <div class="cta">
            <RouterLink to="/daftar" class="btn btn-primary besar">Daftar &amp; mulai latihan · {{ harga }}</RouterLink>
            <a href="#contoh" class="btn btn-ghost besar">Coba contoh soal <i class="pi pi-arrow-down" /></a>
          </div>
          <p class="kecil muted">Bayar sekali, tanpa langganan. Akun aktif otomatis setelah pembayaran.</p>
        </div>

        <!-- tampilan contoh layar try out -->
        <div class="mock" aria-hidden="true">
          <CapLulus class="stempel" />
          <div class="m-bar"><span>Try Out SKD · Paket 1</span><b class="m-timer"><i class="pi pi-stopwatch" /> 87:42</b></div>
          <div class="m-body">
            <div class="m-soal">
              <span class="chip kat" :style="katStyle('TIU')">TIU · Silogisme</span>
              <p>Semua guru yang disiplin adalah guru yang dihormati. Sebagian wali kelas adalah guru yang disiplin. Kesimpulan yang tepat adalah ...</p>
              <div class="m-o">Semua wali kelas adalah guru yang dihormati.</div>
              <div class="m-o pilih">Sebagian wali kelas adalah guru yang dihormati.</div>
              <div class="m-o">Tidak ada wali kelas yang dihormati.</div>
            </div>
            <div class="m-nomor">
              <span v-for="x in nomor" :key="x.n" :class="['n', x.s]">{{ x.n }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="in stat">
        <div><b class="angka">{{ jumlahSoal }}</b><span>soal SKD dengan pembahasan</span></div>
        <div><b class="angka">110</b><span>soal · 100 menit per try out</span></div>
        <div><b class="angka">{{ info ? info.soal.paket : 6 }} + acak</b><span>paket try out</span></div>
        <div><b class="angka">{{ harga }}</b><span>sekali bayar</span></div>
      </div>
    </section>

    <!-- CONTOH SOAL -->
    <section id="contoh" class="sek">
      <div class="in">
        <div class="judul">
          <span class="eyebrow">Coba dulu, gratis</span>
          <h2 class="display">Beginilah rasanya latihan di sini</h2>
          <p class="muted">Tiga soal asli dari bank soal kami, satu untuk tiap jenis tes. Pilih jawabanmu, lalu lihat pembahasannya.</p>
        </div>
        <ContohSoal />
        <p class="tengah muted">Itu baru 3 dari {{ jumlahSoal }} soal. <RouterLink to="/daftar"><b>Buka semuanya</b></RouterLink></p>
      </div>
    </section>

    <!-- PASSING GRADE -->
    <section class="sek sunken">
      <div class="in">
        <div class="judul">
          <span class="eyebrow">Tahu targetmu</span>
          <h2 class="display">Latihan dengan standar yang sama seperti SKD</h2>
          <p class="muted">Nilai tiap bagian dibandingkan dengan passing grade, jadi kamu tahu persis bagian mana yang masih perlu dikejar.</p>
        </div>
        <div class="kat3">
          <article v-for="k in URUT" :key="k" class="card kat" :style="katStyle(k)">
            <header><i class="dot" /><b>{{ k }}</b></header>
            <h3>{{ KAT[k].nama }}</h3>
            <dl>
              <div><dt>Jumlah soal</dt><dd>{{ KAT[k].jumlah }}</dd></div>
              <div><dt>Passing grade</dt><dd>{{ KAT[k].pg }} <small>dari {{ KAT[k].maks }}</small></dd></div>
            </dl>
            <div class="bar"><span :style="{ width: (KAT[k].pg / KAT[k].maks) * 100 + '%' }" /></div>
          </article>
        </div>
      </div>
    </section>

    <!-- FITUR -->
    <section id="fitur" class="sek">
      <div class="in">
        <div class="judul">
          <span class="eyebrow">Yang kamu dapat</span>
          <h2 class="display">Semua yang perlu untuk latihan serius</h2>
        </div>
        <div class="fitur">
          <article v-for="f in FITUR" :key="f.judul" class="card">
            <span class="ikon"><i :class="['pi', f.ikon]" /></span>
            <h3>{{ f.judul }}</h3>
            <p>{{ f.isi }}</p>
          </article>
        </div>
      </div>
    </section>

    <!-- CARA KERJA -->
    <section class="sek sunken">
      <div class="in">
        <div class="judul">
          <span class="eyebrow">Mulai dalam 3 langkah</span>
          <h2 class="display">Dari daftar sampai latihan, cuma sebentar</h2>
        </div>
        <ol class="langkah">
          <li v-for="(l, i) in LANGKAH" :key="l.judul">
            <b class="no">{{ i + 1 }}</b>
            <h3>{{ l.judul }}</h3>
            <p>{{ l.isi }}</p>
          </li>
        </ol>
      </div>
    </section>

    <!-- HARGA -->
    <section id="harga" class="sek">
      <div class="in">
        <div class="harga card">
          <div class="h-kiri">
            <span class="eyebrow">Paket Try Out CPNS</span>
            <div class="h-baris"><s v-if="hargaCoret" class="coret">{{ hargaCoret }}</s><b class="angka h-angka">{{ harga }}</b></div>
            <p class="muted">Bayar sekali. Tanpa langganan, tanpa biaya tersembunyi. Dalam Rupiah.</p>
            <RouterLink to="/daftar" class="btn btn-primary besar">Daftar &amp; beli sekarang</RouterLink>
            <p v-if="info" class="kecil muted">Punya kode referal dari agen? Dapat potongan {{ rupiah(info.diskonReferal) }} saat daftar.</p>
          </div>
          <ul class="h-isi">
            <li v-for="x in DAFTAR_ISI" :key="x"><i class="pi pi-check-circle" /> {{ x }}</li>
          </ul>
        </div>
        <p class="tengah muted kecil">Produk digital berupa akses akun, tanpa pengiriman fisik. Baca <RouterLink to="/syarat">Syarat &amp; Privasi</RouterLink> dan <RouterLink to="/refund">Kebijakan Pengembalian Dana</RouterLink>.</p>
      </div>
    </section>

    <!-- FAQ -->
    <section id="faq" class="sek sunken">
      <div class="in sempit">
        <div class="judul">
          <span class="eyebrow">Pertanyaan umum</span>
          <h2 class="display">Masih ragu? Cek dulu di sini</h2>
        </div>
        <Accordion value="0">
          <AccordionPanel v-for="([q, a], i) in FAQ" :key="q" :value="String(i)">
            <AccordionHeader>{{ q }}</AccordionHeader>
            <AccordionContent><p class="jawab">{{ a }}<template v-if="i === 5"> <RouterLink to="/refund">Lihat kebijakannya</RouterLink>.</template></p></AccordionContent>
          </AccordionPanel>
        </Accordion>
        <p class="tengah muted">Pertanyaan lain? Hubungi kami lewat halaman <RouterLink to="/kontak">Kontak</RouterLink>.</p>
      </div>
    </section>

    <!-- CTA PENUTUP -->
    <section class="penutup">
      <div class="in">
        <h2 class="display">Mamah udah nunggu kabar baiknya.</h2>
        <p>Mulai latihan hari ini, satu try out lebih dekat ke formasi impianmu.</p>
        <RouterLink to="/daftar" class="btn besar btn-terang">Daftar sekarang · {{ harga }}</RouterLink>
      </div>
    </section>

  </PublikLayout>
</template>

<style scoped>
.lp {
  --maks: 1120px;
}

.in {
  max-width: var(--maks);
  margin: 0 auto;
  padding: 0 24px;
}

.in.sempit {
  max-width: 760px;
}

:global(html) {
  scroll-behavior: smooth;
}

/* ---------- header ---------- */
.top {
  position: sticky;
  top: 0;
  z-index: 20;
  background: color-mix(in srgb, var(--bg) 88%, transparent);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--line);
}

.top .in {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 66px;
}

.menu {
  display: flex;
  gap: 22px;
  margin: 0 auto;
  font-weight: 600;
  font-size: 0.9rem;
  color: var(--ink-2);
}

.menu a:hover {
  color: var(--accent);
}

/* ---------- hero ---------- */
.hero {
  padding: 56px 0 0;
  background:
    radial-gradient(900px 380px at 85% -10%, color-mix(in srgb, var(--accent) 14%, transparent), transparent 70%),
    var(--bg);
}

.hero-grid {
  display: grid;
  grid-template-columns: 1.05fr 1fr;
  gap: 48px;
  align-items: center;
}

.hero h1 {
  font-size: clamp(2.6rem, 6vw, 4.4rem);
  line-height: 1.02;
  margin: 18px 0 16px;
}

.hero h1 em {
  font-style: italic;
  color: var(--accent);
}

.lead {
  font-size: 1.15rem;
  line-height: 1.65;
  color: var(--ink-2);
  max-width: 520px;
  margin: 0 0 24px;
}

.cta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.besar {
  padding: 14px 24px;
  font-size: 1rem;
}

.kecil {
  font-size: 0.86rem;
  margin: 14px 0 0;
}

/* layar contoh try out */
.mock {
  position: relative;
  border-radius: 18px;
  background: var(--card);
  border: 1px solid var(--line);
  box-shadow: 0 30px 60px -28px rgba(0, 0, 0, 0.35);
  transform: rotate(1.2deg);
}

.stempel {
  position: absolute;
  right: -26px;
  bottom: -34px;
  z-index: 2;
  width: 120px;
  opacity: 0.92;
  transform: rotate(-12deg);
  color: var(--accent);
  pointer-events: none;
}

.m-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  background: var(--panel);
  color: #fff;
  font-size: 0.85rem;
  font-weight: 600;
  border-radius: 17px 17px 0 0;
}

.m-timer {
  font-variant-numeric: tabular-nums;
  display: inline-flex;
  gap: 6px;
  align-items: center;
}

.m-body {
  display: grid;
  grid-template-columns: 1fr 150px;
}

.m-soal {
  border-radius: 0 0 0 17px;
  padding: 16px;
  display: grid;
  gap: 8px;
  align-content: start;
  font-size: 0.85rem;
  line-height: 1.5;
}

.m-soal p {
  margin: 4px 0;
}

.m-o {
  padding: 8px 10px;
  border: 1.5px solid var(--line);
  border-radius: 9px;
  font-size: 0.8rem;
}

.m-o.pilih {
  border-color: var(--accent);
  background: var(--accent-soft);
  font-weight: 600;
}

.m-nomor {
  padding: 16px 12px;
  border-left: 1px solid var(--line);
  background: var(--sunken);
  border-radius: 0 0 17px 0;
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 5px;
  align-content: start;
}

.n {
  aspect-ratio: 1;
  display: grid;
  place-items: center;
  font-size: 0.66rem;
  font-weight: 700;
  border-radius: 6px;
  background: var(--card);
  border: 1px solid var(--line);
  color: var(--muted);
}

.n.j {
  background: var(--accent);
  border-color: var(--accent);
  color: var(--accent-ink);
}

.n.c {
  border: 2px solid var(--accent);
  color: var(--accent);
}

.stat {
  width: calc(100% - 48px);
  max-width: calc(var(--maks) - 48px);
  margin-top: 56px;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  border: 1px solid var(--line);
  border-radius: 16px;
  background: var(--card);
  transform: translateY(32px);
  padding: 0;
}

.stat > div {
  padding: 20px 22px;
  display: grid;
  gap: 2px;
}

.stat > div + div {
  border-left: 1px solid var(--line);
}

.stat b {
  font-size: 1.7rem;
  font-weight: 700;
}

.stat span {
  font-size: 0.84rem;
  color: var(--muted);
}

/* ---------- seksi ---------- */
.sek {
  padding: 84px 0;
}

.sunken {
  background: var(--sunken);
}

.judul {
  max-width: 640px;
  margin: 0 0 32px;
}

.judul h2 {
  font-size: clamp(1.8rem, 3.6vw, 2.6rem);
  line-height: 1.12;
  margin: 8px 0 10px;
}

.judul p {
  margin: 0;
  line-height: 1.65;
}

.tengah {
  text-align: center;
  margin: 22px 0 0;
}

.tengah a {
  color: var(--accent);
  text-decoration: underline;
  text-underline-offset: 3px;
}

/* passing grade */
.kat3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.card.kat {
  padding: 22px;
  border-top: 4px solid var(--kat);
}

.card.kat header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 1.3rem;
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--kat);
}

.card.kat h3 {
  margin: 4px 0 14px;
  font-size: 0.95rem;
  font-weight: 500;
  color: var(--muted);
}

.card.kat dl {
  margin: 0 0 14px;
  display: grid;
  gap: 8px;
}

.card.kat dl div {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
}

.card.kat dt {
  color: var(--muted);
  font-size: 0.88rem;
}

.card.kat dd {
  margin: 0;
  font-weight: 700;
  font-size: 1.15rem;
}

.card.kat dd small {
  font-weight: 500;
  color: var(--muted);
}

.bar {
  height: 8px;
  border-radius: 8px;
  background: var(--sunken);
  overflow: hidden;
}

.bar span {
  display: block;
  height: 100%;
  background: var(--kat);
  border-radius: 8px;
}

/* fitur */
.fitur {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.fitur .card {
  padding: 24px;
}

.ikon {
  width: 44px;
  height: 44px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  background: var(--accent-soft);
  color: var(--accent);
  font-size: 1.2rem;
}

.fitur h3 {
  margin: 16px 0 6px;
  font-size: 1.05rem;
}

.fitur p {
  margin: 0;
  line-height: 1.65;
  color: var(--ink-2);
  font-size: 0.93rem;
}

/* langkah */
.langkah {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 28px;
}

.no {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: var(--accent);
  color: var(--accent-ink);
  font: 600 1.2rem var(--font-display);
}

.langkah h3 {
  margin: 14px 0 6px;
}

.langkah p {
  margin: 0;
  line-height: 1.65;
  color: var(--ink-2);
}

/* harga */
.h-baris {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6px 14px;
}

.coret {
  font-size: 1.3rem;
  font-weight: 700;
  color: var(--muted);
  text-decoration-thickness: 2px;
  text-decoration-color: var(--accent);
}

.harga {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 32px;
  padding: 36px;
  border-radius: 20px;
  border: 2px solid var(--accent);
}

.h-kiri {
  display: grid;
  gap: 10px;
  align-content: start;
  justify-items: start;
}

.h-angka {
  font-size: clamp(2.6rem, 6vw, 3.6rem);
  line-height: 1;
}

.h-kiri p {
  margin: 0;
}

.h-isi {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 14px;
  align-content: center;
}

.h-isi li {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  line-height: 1.5;
}

.h-isi i {
  color: var(--ok);
  margin-top: 3px;
}

/* faq */
.jawab {
  margin: 0;
  line-height: 1.7;
  color: var(--ink-2);
}

.jawab a {
  color: var(--accent);
  text-decoration: underline;
}

/* penutup */
.penutup {
  padding: 84px 0;
  text-align: center;
  background: var(--panel);
  color: #fff;
}

.penutup h2 {
  font-size: clamp(1.9rem, 4vw, 2.8rem);
  color: #fff;
}

.penutup p {
  margin: 12px 0 26px;
  color: rgba(255, 255, 255, 0.78);
  font-size: 1.05rem;
}

.btn-terang {
  background: #fff;
  color: #1b1a17;
  border: 0;
  font-weight: 700;
}

.foot {
  padding-bottom: 36px;
}

/* ---------- ponsel ---------- */
@media (max-width: 900px) {
  .hero-grid,
  .harga {
    grid-template-columns: 1fr;
  }

  .menu {
    display: none;
  }

  .top .in {
    justify-content: space-between;
  }

  .top .logo {
    margin-right: auto;
  }

  .mock {
    transform: none;
  }

  .stat {
    grid-template-columns: 1fr 1fr;
  }

  .stat > div:nth-child(3) {
    border-left: 0;
  }

  .stat > div:nth-child(n + 3) {
    border-top: 1px solid var(--line);
  }

  .fitur,
  .kat3,
  .langkah {
    grid-template-columns: 1fr;
  }

  .sek {
    padding: 60px 0;
  }

  .harga {
    padding: 24px;
  }
}

@media (max-width: 520px) {
  .m-body {
    grid-template-columns: 1fr;
  }

  .m-nomor {
    border-left: 0;
    border-top: 1px solid var(--line);
    grid-template-columns: repeat(10, 1fr);
  }

  .stempel {
    display: none;
  }
}
</style>
