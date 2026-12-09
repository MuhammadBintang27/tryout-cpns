<script setup>
import { computed, onMounted, onUnmounted, ref } from 'vue'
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

// timer layar contoh benar-benar berjalan mundur, biar terasa seperti CAT sungguhan
const sisa = ref(87 * 60 + 42)
const timer = computed(() => `${String(Math.floor(sisa.value / 60)).padStart(2, '0')}:${String(sisa.value % 60).padStart(2, '0')}`)
let jalan
onMounted(() => (jalan = setInterval(() => (sisa.value = sisa.value > 0 ? sisa.value - 1 : 100 * 60), 1000)))
onUnmounted(() => clearInterval(jalan))

// elemen muncul halus saat masuk layar; dilewati kalau pengguna minta gerak dikurangi
const vMuncul = {
  mounted(el) {
    if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return
    el.classList.add('muncul')
    el._io = new IntersectionObserver(([e]) => e.isIntersecting && (el.classList.add('tampak'), el._io.disconnect()), { rootMargin: '0px 0px -8% 0px' })
    el._io.observe(el)
  },
  unmounted: (el) => el._io?.disconnect(),
}

// peta nomor di layar contoh: j = sudah dijawab, c = sedang dibuka, sisanya belum
const nomor = Array.from({ length: 35 }, (_, i) => ({ n: i + 1, s: i === 11 ? 'c' : i < 11 || [13, 14, 17, 20].includes(i) ? 'j' : '' }))

// judul materi asli dari bank soal
const MATERI = [
  ['TIU', 'Silogisme'], ['TWK', 'Pilar Negara'], ['TKP', 'Pelayanan Publik'], ['TIU', 'Deret Tabel'], ['TWK', 'Integritas'],
  ['TIU', 'Figural 9 Kotak'], ['TKP', 'Jejaring Kerja'], ['TIU', 'Kecukupan Data'], ['TWK', 'Bela Negara'], ['TIU', 'Analogi Gambar'],
  ['TKP', 'Anti Radikalisme'], ['TIU', 'Persamaan Nilai'], ['TWK', 'Nasionalisme'], ['TIU', 'Soal Cerita Usia'], ['TKP', 'Profesionalisme'],
  ['TIU', 'Optimasi Biaya'], ['TWK', 'Bahasa Indonesia'], ['TIU', 'Penalaran Analitis'], ['TKP', 'Sosial Budaya'], ['TIU', 'Pola Bilangan'],
]

// contoh hasil di bento fitur
const NILAI = { TWK: 95, TIU: 120, TKP: 197 }
const RIWAYAT = [318, 334, 329, 356, 371, 398, 412]
const titik = RIWAYAT.map((v, i) => [10 + i * 33, 72 - ((v - 300) / 120) * 60])
const garis = titik.map((p) => p.join(',')).join(' ')
const PROGRES = [['Silogisme', 100, 'TIU'], ['Pilar Negara', 80, 'TWK'], ['Deret Tabel', 55, 'TIU'], ['Pelayanan Publik', 30, 'TKP']]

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
        <div class="hero-teks">
          <p class="sapa"><i class="hidup" /> Latihan SKD CPNS · format CAT BKN</p>
          <h1>
            Kata Mamah<br />harus
            <em class="coret-tangan">CPNS.<svg viewBox="0 0 200 20" preserveAspectRatio="none" aria-hidden="true"><path d="M3 14 C 40 6, 90 4, 130 8 S 185 13, 197 6" /></svg></em>
          </h1>
          <p class="lead">
            Ya udah, latihan dulu yang santuy. <b>{{ jumlahSoal }} soal SKD</b> lengkap dengan pembahasan, try out ala CAT, dan nilai langsung keluar.
          </p>
          <div class="cta">
            <RouterLink to="/daftar" class="btn btn-primary besar">Daftar &amp; mulai latihan <span class="pisah" /> {{ harga }}</RouterLink>
            <a href="#contoh" class="btn btn-ghost besar">Coba contoh soal <i class="pi pi-arrow-down" /></a>
          </div>
          <ul class="jaminan">
            <li><i class="pi pi-check" /> Bayar sekali, tanpa langganan</li>
            <li><i class="pi pi-bolt" /> Akun aktif otomatis</li>
            <li><i class="pi pi-lock" /> QRIS, e-wallet, transfer via Midtrans</li>
          </ul>
        </div>

        <!-- tampilan contoh layar try out -->
        <div class="mock-wrap" aria-hidden="true">
          <div class="chat chat-mamah">
            <b>Mamah</b>
            <p>Nak, udah latihan SKD hari ini? 🙏</p>
            <small>06.12 <i class="pi pi-check" /><i class="pi pi-check" /></small>
          </div>
          <div class="mock">
            <div class="m-bar">
              <span><i class="m-lampu" /><i class="m-lampu" /><i class="m-lampu" /> Try Out SKD · Paket 1</span>
              <b class="m-timer" :class="{ tipis: sisa < 300 }"><i class="pi pi-stopwatch" /> {{ timer }}</b>
            </div>
            <div class="m-prog"><span :style="{ width: '34%' }" /></div>
            <div class="m-body">
              <div class="m-soal">
                <div class="m-head"><span class="chip kat" :style="katStyle('TIU')">TIU · Silogisme</span><small>Soal 12 / 110</small></div>
                <p>Semua guru yang disiplin adalah guru yang dihormati. Sebagian wali kelas adalah guru yang disiplin. Kesimpulan yang tepat adalah ...</p>
                <div class="m-o"><b>A</b> Semua wali kelas adalah guru yang dihormati.</div>
                <div class="m-o pilih"><b>B</b> Sebagian wali kelas adalah guru yang dihormati.</div>
                <div class="m-o"><b>C</b> Tidak ada wali kelas yang dihormati.</div>
              </div>
              <div class="m-nomor">
                <span v-for="x in nomor" :key="x.n" :class="['n', x.s]">{{ x.n }}</span>
              </div>
            </div>
          </div>
          <CapLulus class="stempel" />
        </div>
      </div>

      <div v-muncul class="in stat">
        <div><b>{{ jumlahSoal }}</b><span>soal SKD dengan pembahasan</span></div>
        <div><b>110</b><span>soal · 100 menit per try out</span></div>
        <div><b>{{ info ? info.soal.paket : 6 }}<small> + acak</small></b><span>paket try out</span></div>
        <div><b>{{ harga }}</b><span>sekali bayar</span></div>
      </div>
    </section>

    <!-- PITA MATERI -->
    <div class="pita" aria-label="Contoh materi">
      <div class="pita-jalan">
        <ul v-for="salinan in 2" :key="salinan" :aria-hidden="salinan === 2">
          <li v-for="[k, m] in MATERI" :key="m" :style="katStyle(k)"><i class="dot" />{{ m }}</li>
        </ul>
      </div>
    </div>

    <!-- CONTOH SOAL -->
    <section id="contoh" class="sek">
      <div class="in">
        <div v-muncul class="judul">
          <span class="label"><b>01</b>Coba dulu, gratis</span>
          <h2 class="display">Beginilah rasanya latihan di sini</h2>
          <p class="muted">Tiga soal asli dari bank soal kami, satu untuk tiap jenis tes. Pilih jawabanmu, lalu lihat pembahasannya.</p>
        </div>
        <div v-muncul><ContohSoal /></div>
        <p class="tengah muted">Itu baru 3 dari {{ jumlahSoal }} soal. <RouterLink to="/daftar"><b>Buka semuanya</b></RouterLink></p>
      </div>
    </section>

    <!-- PASSING GRADE -->
    <section class="sek sunken">
      <div class="in">
        <div v-muncul class="judul">
          <span class="label"><b>02</b>Tahu targetmu</span>
          <h2 class="display">Latihan dengan standar yang sama seperti SKD</h2>
          <p class="muted">Nilai tiap bagian dibandingkan dengan passing grade, jadi kamu tahu persis bagian mana yang masih perlu dikejar.</p>
        </div>
        <div class="kat3">
          <article v-for="(k, i) in URUT" :key="k" v-muncul class="card kat" :style="[katStyle(k), { '--tunda': i * 80 + 'ms' }]">
            <header><b>{{ k }}</b><span>{{ KAT[k].jumlah }} soal</span></header>
            <h3>{{ KAT[k].nama }}</h3>
            <div class="pg">
              <b class="angka">{{ KAT[k].pg }}</b><small>/ {{ KAT[k].maks }}</small>
              <span>passing grade</span>
            </div>
            <div class="bar"><span :style="{ width: (KAT[k].pg / KAT[k].maks) * 100 + '%' }" /></div>
          </article>
        </div>
      </div>
    </section>

    <!-- FITUR (bento: cuplikan tampilan asli aplikasi) -->
    <section id="fitur" class="sek">
      <div class="in">
        <div v-muncul class="judul">
          <span class="label"><b>03</b>Yang kamu dapat</span>
          <h2 class="display">Semua yang perlu untuk latihan serius</h2>
        </div>
        <div class="bento">
          <article v-muncul class="card b b-nilai">
            <h3>Nilai &amp; status lulus langsung</h3>
            <p>Selesai try out, nilai TWK, TIU, TKP muncul bersama status lulus passing grade per bagian.</p>
            <CapLulus class="b-cap" />
            <div class="hasil">
              <div v-for="k in URUT" :key="k" class="h-baris-nilai" :style="katStyle(k)">
                <span class="h-kat">{{ k }}</span>
                <div class="h-bar">
                  <span :style="{ width: (NILAI[k] / KAT[k].maks) * 100 + '%' }" />
                  <i :style="{ left: (KAT[k].pg / KAT[k].maks) * 100 + '%' }" />
                </div>
                <b class="angka">{{ NILAI[k] }}</b>
                <i class="pi pi-check-circle ok" />
              </div>
              <div class="h-total"><span>Total</span><b class="angka">412</b></div>
            </div>
          </article>

          <article v-muncul class="card b b-bahas" style="--tunda: 80ms">
            <h3>Pembahasan di setiap soal</h3>
            <p>Bukan cuma kunci jawaban. Ada konsepnya, alasan jawaban benar, dan kenapa pilihan lain salah.</p>
            <dl class="mini-bahas">
              <div><dt>Konsep</dt><dd>“Semua” + “sebagian” → kesimpulannya ikut “sebagian”.</dd></div>
              <div><dt>Alasan</dt><dd>Wali kelas yang disiplin pasti termasuk guru yang dihormati.</dd></div>
              <div><dt>Kenapa A salah</dt><dd>Premis hanya bicara sebagian wali kelas, bukan semuanya.</dd></div>
            </dl>
          </article>

          <article v-muncul class="card b b-riwayat" style="--tunda: 160ms">
            <h3>Riwayat nilai</h3>
            <p>Semua hasil tersimpan, lengkap dengan grafik perkembanganmu.</p>
            <svg viewBox="0 0 220 84" class="grafik" aria-hidden="true">
              <line v-for="y in [12, 42, 72]" :key="y" x1="0" x2="220" :y1="y" :y2="y" class="g-grid" />
              <polyline :points="`10,80 ${garis} 208,80`" class="g-isi" />
              <polyline :points="garis" class="g-garis" />
              <circle v-for="([x, y], i) in titik" :key="i" :cx="x" :cy="y" :r="i === titik.length - 1 ? 4 : 2.2" class="g-titik" />
            </svg>
            <div class="g-ket"><span>TO 1 · 318</span><b>TO 7 · 412 <i class="pi pi-arrow-up-right" /></b></div>
          </article>

          <article v-muncul class="card b b-materi">
            <h3>Belajar per materi</h3>
            <p>Rangkuman singkat dan latihan per topik, progresnya tersimpan.</p>
            <ul class="progres">
              <li v-for="[m, p, k] in PROGRES" :key="m" :style="katStyle(k)">
                <span>{{ m }}</span><small>{{ p === 100 ? 'Selesai' : p + '%' }}</small>
                <div class="bar"><span :style="{ width: p + '%' }" /></div>
              </li>
            </ul>
          </article>

          <article v-muncul class="card b b-cat" style="--tunda: 80ms">
            <div>
              <h3>Try out ala CAT</h3>
              <p>110 soal dalam 100 menit, komposisi sama seperti SKD asli. Biasakan ritme dan waktumu.</p>
            </div>
            <div class="komposisi">
              <b class="angka besar-timer">100:00</b>
              <div class="susun">
                <span v-for="k in URUT" :key="k" :style="[katStyle(k), { flex: KAT[k].jumlah }]">{{ k }} {{ KAT[k].jumlah }}</span>
              </div>
            </div>
          </article>

          <article v-muncul class="card b b-paket" style="--tunda: 160ms">
            <h3>{{ info ? info.soal.paket : 6 }} paket tetap + paket acak</h3>
            <p>Paket tetap untuk mengukur kemajuan, paket acak supaya soal selalu terasa baru.</p>
            <div class="kotak-paket">
              <span v-for="p in 6" :key="p">{{ p }}</span>
              <span class="acak"><i class="pi pi-sync" /></span>
            </div>
          </article>
        </div>
      </div>
    </section>

    <!-- CARA KERJA -->
    <section class="sek sunken">
      <div class="in">
        <div v-muncul class="judul">
          <span class="label"><b>04</b>Mulai dalam 3 langkah</span>
          <h2 class="display">Dari daftar sampai latihan, cuma sebentar</h2>
        </div>
        <ol class="langkah">
          <li v-for="(l, i) in LANGKAH" :key="l.judul" v-muncul :style="{ '--tunda': i * 100 + 'ms' }">
            <b class="no">0{{ i + 1 }}</b>
            <h3>{{ l.judul }}</h3>
            <p>{{ l.isi }}</p>
          </li>
        </ol>
      </div>
    </section>

    <!-- HARGA (bentuk tiket) -->
    <section id="harga" class="sek">
      <div class="in">
        <div v-muncul class="tiket">
          <div class="t-kiri">
            <span class="label"><b>05</b>Paket Try Out CPNS</span>
            <div class="h-baris"><s v-if="hargaCoret" class="coret">{{ hargaCoret }}</s><b class="angka h-angka">{{ harga }}</b></div>
            <p class="muted">Bayar sekali. Tanpa langganan, tanpa biaya tersembunyi. Dalam Rupiah.</p>
            <RouterLink to="/daftar" class="btn btn-primary besar">Daftar &amp; beli sekarang <i class="pi pi-arrow-right" /></RouterLink>
            <p v-if="info" class="kecil muted">Punya kode referal dari agen? Dapat potongan {{ rupiah(info.diskonReferal) }} saat daftar.</p>
          </div>
          <ul class="h-isi">
            <li v-for="x in DAFTAR_ISI" :key="x"><i class="pi pi-check" /> {{ x }}</li>
          </ul>
        </div>
        <p class="tengah muted kecil">Produk digital berupa akses akun, tanpa pengiriman fisik. Baca <RouterLink to="/syarat">Syarat &amp; Privasi</RouterLink> dan <RouterLink to="/refund">Kebijakan Pengembalian Dana</RouterLink>.</p>
      </div>
    </section>

    <!-- FAQ -->
    <section id="faq" class="sek sunken">
      <div class="in sempit">
        <div v-muncul class="judul">
          <span class="label"><b>06</b>Pertanyaan umum</span>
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
      <div class="in p-grid">
        <div>
          <h2 class="display">Mamah udah nunggu kabar baiknya.</h2>
          <p class="p-lead">Mulai latihan hari ini, satu try out lebih dekat ke formasi impianmu.</p>
          <RouterLink to="/daftar" class="btn besar btn-terang">Daftar sekarang · {{ harga }}</RouterLink>
        </div>
        <div v-muncul class="obrolan" aria-hidden="true">
          <div class="chat chat-mamah"><b>Mamah</b><p>Gimana nak, hasil SKD-nya?</p><small>19.40</small></div>
          <div class="chat chat-kamu"><p>LULUS, Mah! Semua bagian lewat passing grade 🎉</p><small>19.41 <i class="pi pi-check" /><i class="pi pi-check" /></small></div>
          <div class="chat chat-mamah"><b>Mamah</b><p>Alhamdulillah. Mamah bilang juga apa 🥹</p><small>19.41</small></div>
        </div>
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

/* ---------- muncul saat discroll ---------- */
.muncul {
  opacity: 0;
  transform: translateY(14px);
  transition:
    opacity 0.6s ease var(--tunda, 0ms),
    transform 0.6s cubic-bezier(0.2, 0.7, 0.2, 1) var(--tunda, 0ms);
}

.muncul.tampak {
  opacity: 1;
  transform: none;
}

/* ---------- hero ---------- */
.hero {
  position: relative;
  padding: 64px 0 0;
  overflow-x: clip;
}

/* kertas berpetak seperti lembar jawaban, memudar ke tepi */
.hero::before {
  content: '';
  position: absolute;
  inset: 0 0 80px;
  background-image:
    linear-gradient(var(--line) 1px, transparent 1px),
    linear-gradient(90deg, var(--line) 1px, transparent 1px);
  background-size: 32px 32px;
  mask-image: radial-gradient(ellipse 70% 75% at 72% 35%, #000 10%, transparent 72%);
  -webkit-mask-image: radial-gradient(ellipse 70% 75% at 72% 35%, #000 10%, transparent 72%);
  opacity: 0.7;
  pointer-events: none;
}

.hero-grid {
  position: relative;
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  gap: 40px;
  align-items: center;
}

.sapa {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  margin: 0;
  padding: 6px 12px 6px 10px;
  border: 1px solid var(--line-2);
  border-radius: 999px;
  background: var(--card);
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--ink-2);
}

.hidup {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--ok);
  box-shadow: 0 0 0 0 color-mix(in srgb, var(--ok) 50%, transparent);
  animation: denyut 2s infinite;
}

@keyframes denyut {
  70% {
    box-shadow: 0 0 0 7px transparent;
  }
}

.hero h1 {
  font-size: clamp(2.8rem, 6.4vw, 4.8rem);
  line-height: 1;
  letter-spacing: -0.035em;
  margin: 22px 0 20px;
}

.coret-tangan {
  position: relative;
  display: inline-block;
  font-style: italic;
  color: var(--accent);
}

.coret-tangan svg {
  position: absolute;
  left: -2%;
  bottom: -0.12em;
  width: 100%;
  height: 0.22em;
  overflow: visible;
}

.coret-tangan path {
  fill: none;
  stroke: currentColor;
  stroke-width: 5;
  stroke-linecap: round;
  stroke-dasharray: 220;
  stroke-dashoffset: 220;
  animation: gores 0.9s 0.4s cubic-bezier(0.6, 0, 0.3, 1) forwards;
  opacity: 0.55;
}

@keyframes gores {
  to {
    stroke-dashoffset: 0;
  }
}

.lead {
  font-size: 1.15rem;
  line-height: 1.65;
  color: var(--ink-2);
  max-width: 500px;
  margin: 0 0 28px;
}

.cta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.besar {
  padding: 14px 22px;
  font-size: 1rem;
  border-radius: 10px;
}

.btn-primary.besar {
  box-shadow:
    0 1px 0 rgba(255, 255, 255, 0.18) inset,
    0 10px 24px -12px var(--accent);
  transition:
    transform 0.15s,
    box-shadow 0.15s,
    filter 0.15s;
}

.btn-primary.besar:hover {
  transform: translateY(-1px);
  box-shadow:
    0 1px 0 rgba(255, 255, 255, 0.18) inset,
    0 14px 28px -12px var(--accent);
}

.pisah {
  width: 1px;
  height: 1.1em;
  background: currentColor;
  opacity: 0.35;
}

.btn .pi-arrow-down,
.btn .pi-arrow-right {
  font-size: 0.8rem;
  transition: transform 0.2s;
}

.btn:hover .pi-arrow-down {
  transform: translateY(2px);
}

.btn:hover .pi-arrow-right {
  transform: translateX(3px);
}

.jaminan {
  list-style: none;
  margin: 22px 0 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 8px 18px;
  font-size: 0.84rem;
  color: var(--muted);
}

.jaminan i {
  font-size: 0.75rem;
  color: var(--ok);
  margin-right: 4px;
}

/* layar contoh try out */
.mock-wrap {
  position: relative;
  padding: 58px 0 0;
}

.mock {
  position: relative;
  border-radius: 16px;
  background: var(--card);
  border: 1px solid var(--line);
  box-shadow:
    0 1px 2px rgba(0, 0, 0, 0.04),
    0 40px 70px -30px rgba(40, 20, 10, 0.35);
  transform: perspective(1400px) rotateY(-3deg) rotateX(1deg);
  overflow: hidden;
}

.m-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 11px 16px;
  background: var(--panel);
  color: #fff;
  font-size: 0.8rem;
  font-weight: 600;
}

.m-lampu {
  display: inline-block;
  width: 7px;
  height: 7px;
  margin-right: 4px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.28);
}

.m-lampu:last-of-type {
  margin-right: 10px;
}

.m-timer {
  font-variant-numeric: tabular-nums;
  display: inline-flex;
  gap: 6px;
  align-items: center;
  padding: 3px 9px;
  border-radius: 6px;
  background: rgba(255, 255, 255, 0.12);
}

.m-timer.tipis {
  background: var(--bad);
}

.m-prog {
  height: 3px;
  background: var(--sunken);
}

.m-prog span {
  display: block;
  height: 100%;
  background: var(--accent);
}

.m-body {
  display: grid;
  grid-template-columns: 1fr 156px;
}

.m-soal {
  padding: 16px 18px 18px;
  display: grid;
  gap: 8px;
  align-content: start;
  font-size: 0.84rem;
  line-height: 1.55;
}

.m-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.m-head small {
  color: var(--muted);
  font-weight: 600;
  font-size: 0.72rem;
}

.m-soal p {
  margin: 4px 0 2px;
}

.m-o {
  display: flex;
  gap: 9px;
  align-items: center;
  padding: 7px 10px;
  border: 1.5px solid var(--line);
  border-radius: 9px;
  font-size: 0.78rem;
}

.m-o b {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  display: grid;
  place-items: center;
  border-radius: 5px;
  background: var(--sunken);
  font-size: 0.7rem;
}

.m-o.pilih {
  border-color: var(--accent);
  background: var(--accent-soft);
  font-weight: 600;
}

.m-o.pilih b {
  background: var(--accent);
  color: var(--accent-ink);
}

.m-nomor {
  padding: 16px 12px;
  border-left: 1px solid var(--line);
  background: var(--sunken);
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 5px;
  align-content: start;
}

.n {
  aspect-ratio: 1;
  display: grid;
  place-items: center;
  font-size: 0.64rem;
  font-weight: 700;
  border-radius: 5px;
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

.stempel {
  position: absolute;
  right: -22px;
  bottom: -38px;
  z-index: 2;
  width: 118px;
  color: var(--accent);
  pointer-events: none;
  animation: cap 0.5s 1.1s cubic-bezier(0.3, 1.6, 0.5, 1) both;
}

@keyframes cap {
  from {
    opacity: 0;
    transform: scale(1.6) rotate(-4deg);
  }
  to {
    opacity: 0.92;
    transform: scale(1) rotate(-12deg);
  }
}

/* gelembung chat ala WhatsApp */
.chat {
  position: relative;
  max-width: 260px;
  padding: 8px 12px 6px;
  border-radius: 12px;
  background: var(--card);
  border: 1px solid var(--line);
  box-shadow: 0 10px 24px -14px rgba(0, 0, 0, 0.35);
  font-size: 0.84rem;
  line-height: 1.4;
}

.chat b {
  display: block;
  font-size: 0.74rem;
  color: var(--accent);
}

.chat p {
  margin: 2px 0 0;
  color: var(--ink);
}

.chat small {
  display: block;
  text-align: right;
  font-size: 0.66rem;
  color: var(--muted);
}

.chat small i {
  font-size: 0.55rem;
  color: #3b82c4;
}

.chat small i + i {
  margin-left: -4px;
}

.chat-mamah {
  border-top-left-radius: 3px;
}

.chat-kamu {
  margin-left: auto;
  border-top-right-radius: 3px;
  background: color-mix(in srgb, var(--ok) 14%, var(--card));
  border-color: color-mix(in srgb, var(--ok) 22%, var(--card));
}

.mock-wrap > .chat {
  position: absolute;
  top: 0;
  left: -34px;
  z-index: 3;
  animation:
    masuk 0.5s 0.7s cubic-bezier(0.2, 0.8, 0.3, 1.2) both,
    melayang 5s 1.2s ease-in-out infinite;
}

@keyframes masuk {
  from {
    opacity: 0;
    transform: translateY(10px) scale(0.92);
  }
}

@keyframes melayang {
  50% {
    transform: translateY(-5px);
  }
}

/* angka ringkas */
.stat {
  position: relative;
  width: calc(100% - 48px);
  max-width: calc(var(--maks) - 48px);
  margin-top: 72px;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  border: 1px solid var(--line);
  border-radius: 14px;
  background: var(--card);
  box-shadow: 0 18px 40px -30px rgba(0, 0, 0, 0.3);
  translate: 0 32px;
  padding: 0;
}

.stat > div {
  padding: 20px 24px;
  display: grid;
  gap: 4px;
}

.stat > div + div {
  border-left: 1px dashed var(--line-2);
}

.stat b {
  font: 600 1.75rem/1.1 var(--font-display);
  letter-spacing: -0.02em;
  font-variant-numeric: tabular-nums;
}

.stat b small {
  font-size: 0.6em;
  color: var(--muted);
}

.stat span {
  font-size: 0.82rem;
  color: var(--muted);
}

/* ---------- pita materi ---------- */
.pita {
  margin-top: 32px;
  padding: 64px 0 18px;
  overflow: hidden;
  mask-image: linear-gradient(90deg, transparent, #000 8%, #000 92%, transparent);
  -webkit-mask-image: linear-gradient(90deg, transparent, #000 8%, #000 92%, transparent);
}

.pita-jalan {
  display: flex;
  width: max-content;
  animation: geser 60s linear infinite;
}

.pita:hover .pita-jalan {
  animation-play-state: paused;
}

.pita ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  gap: 10px;
  padding-right: 10px;
}

.pita li {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 7px 14px;
  border: 1px solid var(--line);
  border-radius: 999px;
  background: var(--card);
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--ink-2);
  white-space: nowrap;
}

@keyframes geser {
  to {
    transform: translateX(-50%);
  }
}

.dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--kat);
}

/* ---------- seksi ---------- */
.sek {
  padding: 88px 0;
}

.sunken {
  background: var(--sunken);
  border-block: 1px solid var(--line);
}

.judul {
  max-width: 640px;
  margin: 0 0 36px;
}

.label {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}

.label b {
  font: italic 600 0.95rem var(--font-display);
  letter-spacing: 0;
  color: var(--accent);
}

.label b::after {
  content: '';
  display: inline-block;
  width: 22px;
  height: 1px;
  margin-left: 10px;
  vertical-align: middle;
  background: var(--line-2);
}

.judul h2 {
  font-size: clamp(1.8rem, 3.6vw, 2.6rem);
  line-height: 1.1;
  margin: 12px 0 12px;
  text-wrap: balance;
}

.judul p {
  margin: 0;
  line-height: 1.65;
  text-wrap: pretty;
}

.tengah {
  text-align: center;
  margin: 24px 0 0;
}

.tengah a {
  color: var(--accent);
  text-decoration: underline;
  text-underline-offset: 3px;
}

.kecil {
  font-size: 0.86rem;
  margin: 14px 0 0;
}

/* passing grade */
.kat3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.card.kat {
  position: relative;
  padding: 24px;
  border-radius: 14px;
  overflow: hidden;
}

.card.kat::before {
  content: '';
  position: absolute;
  inset: 0 0 auto;
  height: 3px;
  background: var(--kat);
}

.card.kat header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
}

.card.kat header b {
  font: 600 1.6rem var(--font-display);
  color: var(--kat);
}

.card.kat header span {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--muted);
}

.card.kat h3 {
  margin: 2px 0 22px;
  font-size: 0.92rem;
  font-weight: 500;
  color: var(--ink-2);
}

.pg {
  display: flex;
  align-items: baseline;
  gap: 6px;
  margin-bottom: 10px;
}

.pg b {
  font-size: 2rem;
  line-height: 1;
}

.pg small {
  color: var(--muted);
  font-weight: 600;
}

.pg span {
  margin-left: auto;
  font-size: 0.78rem;
  color: var(--muted);
}

.bar {
  height: 6px;
  border-radius: 6px;
  background: var(--sunken);
  overflow: hidden;
}

.bar span {
  display: block;
  height: 100%;
  background: var(--kat, var(--accent));
  border-radius: 6px;
}

/* ---------- bento fitur ---------- */
.bento {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  grid-template-areas:
    'nilai bahas bahas'
    'nilai riwayat materi'
    'cat cat paket';
  gap: 16px;
}

.b {
  position: relative;
  padding: 24px;
  border-radius: 16px;
  overflow: hidden;
  transition:
    border-color 0.2s,
    box-shadow 0.2s,
    opacity 0.6s ease var(--tunda, 0ms),
    transform 0.6s cubic-bezier(0.2, 0.7, 0.2, 1) var(--tunda, 0ms);
}

.b:hover {
  border-color: var(--line-2);
  box-shadow: 0 18px 40px -28px rgba(0, 0, 0, 0.35);
}

.b h3 {
  margin: 0 0 6px;
  font-size: 1.05rem;
}

.b p {
  margin: 0;
  line-height: 1.6;
  color: var(--muted);
  font-size: 0.9rem;
}

.b-nilai {
  grid-area: nilai;
}

.b-bahas {
  grid-area: bahas;
}

.b-riwayat {
  grid-area: riwayat;
}

.b-materi {
  grid-area: materi;
}

.b-cat {
  grid-area: cat;
  display: grid;
  grid-template-columns: 1fr 1.2fr;
  gap: 24px;
  align-items: center;
}

.b-paket {
  grid-area: paket;
}

/* nilai */
.hasil {
  margin-top: 22px;
  padding: 16px;
  border-radius: 12px;
  background: var(--sunken);
  display: grid;
  gap: 12px;
}

.h-baris-nilai {
  display: grid;
  grid-template-columns: 34px 1fr 34px 16px;
  align-items: center;
  gap: 10px;
}

.h-kat {
  font-size: 0.74rem;
  font-weight: 800;
  color: var(--kat);
}

.h-bar {
  position: relative;
  height: 8px;
  border-radius: 8px;
  background: var(--card);
}

.h-bar span {
  display: block;
  height: 100%;
  border-radius: 8px;
  background: var(--kat);
}

/* garis passing grade */
.h-bar i {
  position: absolute;
  top: -3px;
  bottom: -3px;
  width: 2px;
  border-radius: 2px;
  background: var(--ink);
}

.h-baris-nilai b {
  text-align: right;
  font-size: 0.92rem;
}

.ok {
  color: var(--ok);
  font-size: 0.9rem;
}

.h-total {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding-top: 10px;
  border-top: 1px dashed var(--line-2);
  font-size: 0.82rem;
  font-weight: 600;
  color: var(--muted);
}

.h-total b {
  font: 600 1.7rem var(--font-display);
  color: var(--ink);
}

.b-nilai {
  display: flex;
  flex-direction: column;
}

/* cap mengisi ruang di antara teks dan kartu nilai */
.b-cap {
  align-self: center;
  width: 132px;
  margin: auto;
  padding: 18px 0;
  color: var(--ok);
  opacity: 0.85;
  pointer-events: none;
}

/* pembahasan */
.mini-bahas {
  margin: 18px 0 0;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.mini-bahas div {
  padding: 12px 14px;
  border-radius: 10px;
  background: var(--sunken);
  border-left: 3px solid var(--accent);
}

.mini-bahas div:last-child {
  border-left-color: var(--bad);
}

.mini-bahas dt {
  font-size: 0.7rem;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--muted);
}

.mini-bahas dd {
  margin: 4px 0 0;
  font-size: 0.84rem;
  line-height: 1.5;
  color: var(--ink-2);
}

/* grafik riwayat */
.grafik {
  display: block;
  width: 100%;
  margin-top: 16px;
}

.g-grid {
  stroke: var(--line);
  stroke-dasharray: 3 4;
}

.g-isi {
  fill: var(--accent-soft);
  stroke: none;
}

.g-garis {
  fill: none;
  stroke: var(--accent);
  stroke-width: 2.2;
  stroke-linejoin: round;
}

.g-titik {
  fill: var(--card);
  stroke: var(--accent);
  stroke-width: 2;
}

.g-ket {
  display: flex;
  justify-content: space-between;
  margin-top: 6px;
  font-size: 0.75rem;
  color: var(--muted);
}

.g-ket b {
  color: var(--ok);
}

/* progres materi */
.progres {
  list-style: none;
  margin: 18px 0 0;
  padding: 0;
  display: grid;
  gap: 12px;
}

.progres li {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 5px;
  font-size: 0.84rem;
  font-weight: 600;
}

.progres small {
  color: var(--muted);
}

.progres .bar {
  grid-column: 1 / -1;
}

/* komposisi try out */
.komposisi {
  display: grid;
  gap: 14px;
}

.besar-timer {
  font: 600 3.4rem/1 var(--font-display);
  letter-spacing: -0.03em;
  font-variant-numeric: tabular-nums;
}

.susun {
  display: flex;
  gap: 4px;
}

.susun span {
  padding: 9px 10px;
  border-radius: 8px;
  background: color-mix(in srgb, var(--kat) 14%, var(--card));
  color: var(--kat);
  font-size: 0.76rem;
  font-weight: 800;
}

/* paket */
.kotak-paket {
  margin-top: 18px;
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 6px;
}

.kotak-paket span {
  aspect-ratio: 1;
  display: grid;
  place-items: center;
  border-radius: 8px;
  border: 1px solid var(--line-2);
  font: 600 1rem var(--font-display);
  color: var(--ink-2);
  transition:
    background 0.2s,
    color 0.2s;
}

.kotak-paket span:hover {
  background: var(--accent);
  border-color: var(--accent);
  color: var(--accent-ink);
}

.kotak-paket .acak {
  border-style: dashed;
  color: var(--accent);
}

.b-paket:hover .acak i {
  animation: putar 1s ease;
}

@keyframes putar {
  to {
    transform: rotate(360deg);
  }
}

/* ---------- langkah ---------- */
.langkah {
  position: relative;
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 32px;
}

/* garis putus-putus yang menyambung ketiga nomor */
.langkah::before {
  content: '';
  position: absolute;
  top: 26px;
  left: 56px;
  right: calc(33.33% - 24px);
  border-top: 1.5px dashed var(--line-2);
}

.langkah li {
  position: relative;
}

.no {
  position: relative;
  width: 52px;
  height: 52px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: var(--card);
  border: 1.5px solid var(--accent);
  color: var(--accent);
  font: italic 600 1.15rem var(--font-display);
  box-shadow: 0 0 0 6px var(--sunken);
}

.langkah li:last-child .no {
  background: var(--accent);
  color: var(--accent-ink);
}

.langkah h3 {
  margin: 18px 0 6px;
  font-size: 1.1rem;
}

.langkah p {
  margin: 0;
  line-height: 1.65;
  color: var(--ink-2);
  max-width: 320px;
}

/* ---------- harga: tiket berlubang ---------- */
.tiket {
  --lubang: 14px;
  position: relative;
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  border-radius: 20px;
  background: var(--card);
  border: 1px solid var(--line);
  box-shadow: 0 30px 60px -40px rgba(0, 0, 0, 0.4);
  /* dua lubang setengah lingkaran di garis sobek */
  mask-image:
    radial-gradient(circle var(--lubang) at 52.4% 0, transparent 98%, #000),
    radial-gradient(circle var(--lubang) at 52.4% 100%, transparent 98%, #000);
  mask-composite: intersect;
  -webkit-mask-image:
    radial-gradient(circle var(--lubang) at 52.4% 0, transparent 98%, #000),
    radial-gradient(circle var(--lubang) at 52.4% 100%, transparent 98%, #000);
  -webkit-mask-composite: source-in;
}

.t-kiri {
  display: grid;
  gap: 12px;
  align-content: start;
  justify-items: start;
  padding: 40px;
  border-right: 2px dashed var(--line-2);
}

.t-kiri p {
  margin: 0;
}

.h-baris {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6px 14px;
}

.coret {
  font-size: 1.25rem;
  font-weight: 700;
  color: var(--muted);
  text-decoration-thickness: 2px;
  text-decoration-color: var(--accent);
}

.h-angka {
  font: 600 clamp(2.8rem, 6vw, 3.8rem) / 1 var(--font-display);
  letter-spacing: -0.03em;
}

.h-isi {
  list-style: none;
  margin: 0;
  padding: 40px;
  display: grid;
  gap: 14px;
  align-content: center;
  background: color-mix(in srgb, var(--accent) 4%, var(--card));
}

.h-isi li {
  display: flex;
  gap: 12px;
  align-items: flex-start;
  line-height: 1.5;
}

.h-isi i {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  display: grid;
  place-items: center;
  margin-top: 1px;
  border-radius: 50%;
  background: color-mix(in srgb, var(--ok) 15%, var(--card));
  color: var(--ok);
  font-size: 0.62rem;
  font-weight: 800;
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

/* ---------- penutup ---------- */
.penutup {
  position: relative;
  padding: 96px 0;
  background: var(--panel);
  color: #fff;
  overflow: hidden;
}

.penutup::before {
  content: '';
  position: absolute;
  inset: 0;
  background-image: radial-gradient(rgba(255, 255, 255, 0.08) 1px, transparent 1px);
  background-size: 22px 22px;
  pointer-events: none;
}

/* blok gelap penutup langsung menempel ke footer, tanpa jarak bawaan footer */
:global(.penutup + .pf) {
  margin-top: 0;
}

.p-grid {
  position: relative;
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  gap: 48px;
  align-items: center;
}

.penutup h2 {
  font-size: clamp(2rem, 4.2vw, 3rem);
  line-height: 1.08;
  color: #fff;
  text-wrap: balance;
}

.p-lead {
  margin: 14px 0 28px;
  color: rgba(255, 255, 255, 0.75);
  font-size: 1.05rem;
}

.btn-terang {
  background: #fff;
  color: #1b1a17;
  border: 0;
  font-weight: 700;
  transition: transform 0.15s;
}

.btn-terang:hover {
  transform: translateY(-1px);
}

.obrolan {
  display: grid;
  gap: 10px;
  padding: 22px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.06);
  border: 1px solid rgba(255, 255, 255, 0.1);
}

.obrolan .chat {
  max-width: 82%;
  box-shadow: none;
}

.obrolan.tampak .chat {
  animation: masuk 0.45s cubic-bezier(0.2, 0.8, 0.3, 1.2) both;
}

.obrolan.tampak .chat:nth-child(2) {
  animation-delay: 0.5s;
}

.obrolan.tampak .chat:nth-child(3) {
  animation-delay: 1.1s;
}

/* ---------- gerak dikurangi ---------- */
@media (prefers-reduced-motion: reduce) {
  .pita-jalan,
  .hidup,
  .mock-wrap > .chat,
  .stempel,
  .coret-tangan path {
    animation: none;
  }

  .coret-tangan path {
    stroke-dashoffset: 0;
  }

  .pita {
    overflow-x: auto;
  }
}

/* ---------- tablet & ponsel ---------- */
@media (max-width: 960px) {
  .hero-grid,
  .p-grid {
    grid-template-columns: 1fr;
  }

  .mock {
    transform: none;
  }

  .mock-wrap > .chat {
    left: 8px;
  }

  .stat {
    grid-template-columns: 1fr 1fr;
  }

  .stat > div:nth-child(3) {
    border-left: 0;
  }

  .stat > div:nth-child(n + 3) {
    border-top: 1px dashed var(--line-2);
  }

  .bento {
    grid-template-columns: 1fr 1fr;
    grid-template-areas:
      'nilai nilai'
      'bahas bahas'
      'riwayat materi'
      'cat cat'
      'paket paket';
  }

  .kat3,
  .langkah {
    grid-template-columns: 1fr;
  }

  .langkah::before {
    top: 26px;
    bottom: 26px;
    left: 26px;
    right: auto;
    border-top: 0;
    border-left: 1.5px dashed var(--line-2);
  }

  .langkah li {
    padding-left: 72px;
  }

  .langkah .no {
    position: absolute;
    left: 0;
    top: 0;
  }

  .langkah h3 {
    margin-top: 12px;
  }

  .sek {
    padding: 64px 0;
  }
}

@media (max-width: 640px) {
  .bento {
    grid-template-columns: 1fr;
    grid-template-areas: 'nilai' 'bahas' 'riwayat' 'materi' 'cat' 'paket';
  }

  .mini-bahas,
  .b-cat {
    grid-template-columns: 1fr;
  }

  .tiket {
    grid-template-columns: 1fr;
    mask-image: none;
    -webkit-mask-image: none;
  }

  .t-kiri {
    padding: 26px;
    border-right: 0;
    border-bottom: 2px dashed var(--line-2);
  }

  .h-isi {
    padding: 26px;
  }

  .m-body {
    grid-template-columns: 1fr;
  }

  .m-nomor {
    border-left: 0;
    border-top: 1px solid var(--line);
    grid-template-columns: repeat(10, 1fr);
  }

  .mock-wrap {
    padding: 44px 0 0;
  }

  .stempel {
    width: 92px;
    right: -6px;
    bottom: -30px;
  }

  .besar {
    width: 100%;
  }
}
</style>
