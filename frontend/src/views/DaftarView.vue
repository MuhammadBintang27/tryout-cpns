<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { errMsg, get, post } from '@/api/http'
import BrandMark from '@/components/BrandMark.vue'
import GoogleTombol from '@/components/GoogleTombol.vue'
import PublikLayout from '@/components/PublikLayout.vue'
import { BISNIS, PENDAFTARAN_BUKA, rupiah } from '@/utils/bisnis'

const wa = `https://wa.me/${BISNIS.whatsapp.replace(/\D/g, '')}?text=${encodeURIComponent('Halo, saya mau daftar MamahSuruhCPNS')}`

// link referal agen: /daftar?kode=ABC123
const route = useRoute()
const router = useRouter()
const form = ref({ nama: '', username: '', email: '', otp: '', password: '', google: '', kode: String(route.query.kode || '').toUpperCase().slice(0, 12) })
// kode verifikasi email: tombol kirim ditahan 60 detik (server juga membatasi)
const jeda = ref(0)
const kirimKode = ref(false)
let timerJeda
async function kirimOtp() {
  pesan.value = ''
  kirimKode.value = true
  try {
    await post('/auth/otp-daftar', { email: form.value.email })
    jeda.value = 60
    clearInterval(timerJeda)
    timerJeda = setInterval(() => --jeda.value <= 0 && clearInterval(timerJeda), 1000)
  } catch (e) {
    pesan.value = e.response ? errMsg(e) : e.message
  } finally {
    kirimKode.value = false
  }
}
const info = ref({ harga: 47000, hargaCoret: 0, diskonReferal: 2000, googleClientId: '', soal: null })

// daftar dengan Google: token ID dikirim ke server (yang memverifikasinya); di sini isinya hanya dibaca untuk tampilan
function dariGoogle(cred) {
  try {
    const b = cred.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    const p = JSON.parse(new TextDecoder().decode(Uint8Array.from(atob(b), (c) => c.charCodeAt(0))))
    form.value.google = cred
    form.value.email = p.email || ''
    if (!form.value.nama.trim()) form.value.nama = p.name || ''
    pesan.value = ''
  } catch {
    pesan.value = 'Login Google gagal, coba lagi'
  }
}
const lepasGoogle = () => Object.assign(form.value, { google: '', email: '', otp: '' })
const pesan = ref('')
const proses = ref(false)
// isi → bayar (popup Snap terbuka / ditutup) → cek (menunggu webhook) → lunas | gagal
const tahap = ref('isi')
const order = ref(null)
const lama = ref(false) // polling habis tapi belum ada kabar
// pesanan yang belum selesai disimpan di browser: refresh/tab tertutup tidak menghilangkan kode bayar (token Snap berlaku 24 jam)
const SIMPAN = 'cpns_pesanan'
const simpan = () => localStorage.setItem(SIMPAN, JSON.stringify({ order: order.value, username: form.value.username, waktu: Date.now() }))
const lupakan = () => localStorage.removeItem(SIMPAN)
let berhenti = false

const langkah = computed(() => ({ isi: 1, bayar: 2, cek: 2, lama: 2, gagal: 2, lunas: 3 })[tahap.value])
const siap = computed(
  () =>
    form.value.nama.trim() &&
    (form.value.google || (form.value.username.length >= 3 && form.value.email.includes('@') && /^\d{6}$/.test(form.value.otp.trim()) && form.value.password.length >= 8)),
)
const diskon = computed(() => order.value?.diskon ?? (form.value.kode.trim() ? info.value.diskonReferal : 0))
const total = computed(() => order.value?.bayar ?? info.value.harga - diskon.value)
const jumlahSoal = computed(() => (info.value.soal ? Math.floor(info.value.soal.total / 100) * 100 : 2000))

const FITUR = computed(() => [
  `${jumlahSoal.value.toLocaleString('id-ID')}+ soal TWK, TIU, TKP`,
  'Pembahasan di setiap soal',
  `${info.value.soal?.paket || 6} paket try out + paket acak tanpa batas`,
  'Nilai & riwayat langsung keluar',
  'Bayar sekali, tanpa langganan',
])

onMounted(() => {
  get('/paket').then((d) => (info.value = d)).catch(() => {})
  // kembali dari pembayaran berbasis pengalihan (e-wallet/bank): Midtrans menambahkan ?order_id=...
  const oid = route.query.order_id
  let ada = null
  try {
    ada = JSON.parse(localStorage.getItem(SIMPAN) || 'null')
  } catch {}
  if (ada && Date.now() - ada.waktu > 23 * 3600 * 1000) ada = null
  if (typeof oid === 'string' && oid.startsWith('CPNS-')) {
    order.value = ada?.order?.orderId === oid ? ada.order : { orderId: oid, diskon: null, bayar: null }
    form.value.username = ada?.username || ''
    tunggu()
  } else if (ada?.order?.snapToken) {
    order.value = ada.order
    form.value.username = ada.username || ''
    tahap.value = 'bayar'
  }
})

// berhasil bayar: langsung antar ke halaman masuk
watch(tahap, (t) => {
  if (t === 'lunas') setTimeout(() => !berhenti && router.push('/login'), 3000)
})

function muatSnap({ clientKey, production }) {
  return new Promise((ok, no) => {
    if (window.snap) return ok(window.snap)
    const s = document.createElement('script')
    s.src = `https://app${production ? '' : '.sandbox'}.midtrans.com/snap/snap.js`
    s.dataset.clientKey = clientKey
    s.onload = () => ok(window.snap)
    s.onerror = () => no(new Error('Gagal memuat halaman pembayaran. Cek koneksi lalu coba lagi.'))
    document.head.appendChild(s)
  })
}

// webhook Midtrans bisa telat beberapa detik: tunggu status pesanan berubah
// diam=true: kode bayar (VA/QRIS) sudah terbit dan pengguna masih membayar, jadi tetap di layar "bayar" dan cek pelan-pelan sampai 10 menit
let diamJalan = false
async function tunggu(diam = false) {
  if (diam) {
    if (diamJalan) return
    diamJalan = true
  } else tahap.value = 'cek'
  const kali = diam ? 120 : 10
  for (let i = 0; i < kali && !berhenti; i++) {
    const { status } = await get(`/daftar/status/${order.value.orderId}`).catch(() => ({ status: 'pending' }))
    if (status === 'lunas') return ((diamJalan = false), (tahap.value = 'lunas'), lupakan())
    if (status === 'gagal' || status === 'kedaluwarsa') return ((diamJalan = false), (tahap.value = 'gagal'), lupakan())
    if (diam && tahap.value !== 'bayar') return void (diamJalan = false) // pengguna pindah layar sendiri
    await new Promise((r) => setTimeout(r, diam ? 5000 : 3000))
  }
  if (diam) diamJalan = false
  else if (!berhenti) tahap.value = 'lama'
}

async function bayar() {
  pesan.value = ''
  try {
    const snap = await muatSnap(order.value)
    tahap.value = 'bayar'
    snap.pay(order.value.snapToken, {
      onSuccess: () => tunggu(),
      onPending: () => tunggu(true), // kode bayar terbit, belum dibayar: jangan pindah ke layar "mengecek"
      onError: () => ((tahap.value = 'gagal'), lupakan()),
    })
  } catch (e) {
    pesan.value = e.message
    tahap.value = 'bayar'
  }
}

async function daftar() {
  pesan.value = ''
  proses.value = true
  try {
    order.value = await post('/daftar', { ...form.value, kode: form.value.kode.trim() })
    simpan()
    await bayar()
  } catch (e) {
    pesan.value = e.response ? errMsg(e) : e.message
    tahap.value = 'isi'
  } finally {
    proses.value = false
  }
}

onBeforeUnmount(() => ((berhenti = true), clearInterval(timerJeda)))
</script>

<template>
  <PublikLayout>
    <main class="in utama-isi">
      <ol class="langkah" aria-label="Tahapan pendaftaran">
        <li v-for="(t, i) in ['Data akun', 'Pembayaran', 'Selesai']" :key="t" :class="{ aktif: langkah === i + 1, lewat: langkah > i + 1 }">
          <span class="no"><i v-if="langkah > i + 1" class="pi pi-check" /><template v-else>{{ i + 1 }}</template></span>
          {{ t }}
        </li>
      </ol>

      <div class="grid">
        <section class="card utama">
          <!-- 1. data akun -->
          <div v-if="!PENDAFTARAN_BUKA && tahap === 'isi'" class="form tengah">
            <i class="ikon pi pi-clock" />
            <h1 class="display">Pendaftaran online belum dibuka</h1>
            <p class="muted lead">Sistem pembayaran kami sedang dalam tahap verifikasi. Untuk sementara, daftar lewat WhatsApp dan kami bantu aktivasi akunmu.</p>
            <a v-if="wa" :href="wa" target="_blank" rel="noopener" class="btn btn-primary cta"><i class="pi pi-whatsapp" /> Daftar via WhatsApp</a>
          </div>
          <form v-else-if="tahap === 'isi'" class="form" @submit.prevent="daftar">
            <h1 class="display">Bikin akunmu</h1>
            <p class="muted lead">Akun langsung aktif begitu pembayaran masuk.</p>

            <template v-if="info.googleClientId && !form.google">
              <GoogleTombol :client-id="info.googleClientId" teks="signup_with" @credential="dariGoogle" />
              <div class="atau"><span>atau isi manual</span></div>
            </template>
            <div v-if="form.google" class="result-box ok" role="status">
              <i class="pi pi-check-circle" /> Terhubung dengan Google: <b>{{ form.email }}</b>.
              <button type="button" class="btn btn-text" @click="lepasGoogle">Pakai cara lain</button>
            </div>

            <label for="n">Nama lengkap</label>
            <InputText id="n" v-model="form.nama" maxlength="100" :autofocus="!form.google" fluid size="large" autocomplete="name" />

            <template v-if="!form.google">
            <label for="u">Username</label>
            <InputText id="u" v-model="form.username" fluid size="large" placeholder="huruf kecil, angka, titik, _" autocomplete="username" @input="form.username = form.username.toLowerCase()" />
            <small class="muted">Minimal 3 karakter. Masuk bisa pakai username atau email.</small>

            <label for="e">Email</label>
            <div class="baris">
              <InputText id="e" v-model="form.email" type="email" maxlength="190" fluid size="large" autocomplete="email" placeholder="untuk masuk &amp; pulihkan password" />
              <button type="button" class="btn btn-ghost" :disabled="kirimKode || jeda > 0 || !form.email.includes('@')" @click="kirimOtp">
                <i v-if="kirimKode" class="pi pi-spin pi-spinner" /><template v-else>{{ jeda > 0 ? `${jeda} dtk` : 'Kirim kode' }}</template>
              </button>
            </div>

            <label for="o">Kode dari email</label>
            <InputText id="o" v-model="form.otp" inputmode="numeric" maxlength="6" fluid size="large" placeholder="6 digit" autocomplete="one-time-code" />
            <small class="muted">Cek juga folder spam. Kode berlaku 10 menit.</small>

            <label for="p">Password</label>
            <Password v-model="form.password" input-id="p" :feedback="false" toggle-mask fluid autocomplete="new-password" size="large" placeholder="minimal 8 karakter" />
            </template>

            <label for="k">Kode referal <span class="muted">(kalau ada, diskon {{ rupiah(info.diskonReferal) }})</span></label>
            <InputText id="k" v-model="form.kode" fluid size="large" maxlength="12" placeholder="contoh: ABC123" @input="form.kode = form.kode.toUpperCase()" />

            <div v-if="pesan" class="result-box bad" role="alert">{{ pesan }}</div>

            <button class="btn btn-primary cta" :disabled="proses || !siap">
              <i v-if="proses" class="pi pi-spin pi-spinner" />
              <template v-else>Lanjut bayar {{ rupiah(total) }} <i class="pi pi-arrow-right" /></template>
            </button>
            <p class="muted kecil">Dengan mendaftar kamu setuju dengan <RouterLink to="/syarat">Syarat &amp; Ketentuan</RouterLink> dan <RouterLink to="/refund">Kebijakan Refund</RouterLink>.</p>
          </form>

          <!-- 2a. popup pembayaran terbuka / ditutup -->
          <div v-else-if="tahap === 'bayar'" class="form tengah">
            <i class="ikon pi pi-wallet" />
            <h1 class="display">Selesaikan pembayaran</h1>
            <p class="muted lead">
              Jendela pembayaran Midtrans terbuka di atas halaman ini. Pilih QRIS, e-wallet, transfer bank, atau kartu, lalu bayar
              <b>{{ rupiah(total) }}</b>. Kalau jendelanya tertutup, tombol di bawah menampilkan lagi kode bayar yang sama. Halaman ini berubah sendiri begitu pembayaranmu masuk.
            </p>
            <div v-if="pesan" class="result-box bad" role="alert">{{ pesan }}</div>
            <button class="btn btn-primary cta" @click="bayar"><i class="pi pi-external-link" /> Buka jendela pembayaran</button>
            <button class="btn btn-ghost" @click="tunggu()"><i class="pi pi-check" /> Saya sudah bayar</button>
            <button class="btn btn-text" @click="(tahap = 'isi'), lupakan()">Ubah data</button>
          </div>

          <!-- 2b. menunggu konfirmasi -->
          <div v-else-if="tahap === 'cek'" class="form tengah" aria-live="polite">
            <i class="ikon pi pi-spin pi-spinner" />
            <h1 class="display">Mengecek pembayaranmu…</h1>
            <p class="muted lead">Biasanya beberapa detik. Halaman ini berubah sendiri, jangan ditutup dulu.</p>
          </div>

          <div v-else-if="tahap === 'lama'" class="form tengah">
            <i class="ikon pi pi-clock" />
            <h1 class="display">Belum ada konfirmasi</h1>
            <p class="muted lead">
              Kami belum menerima pembayaran untuk pesanan ini. Kalau belum bayar, buka lagi jendela pembayarannya. Kalau tadi bayar lewat transfer bank,
              konfirmasinya bisa makin lama dan akunmu aktif otomatis setelah dana masuk. Tidak perlu daftar ulang, coba <RouterLink to="/login">masuk</RouterLink> nanti.
            </p>
            <button class="btn btn-primary cta" @click="bayar"><i class="pi pi-external-link" /> Buka jendela pembayaran</button>
            <button class="btn btn-ghost" @click="tunggu()"><i class="pi pi-refresh" /> Cek lagi</button>
            <RouterLink to="/kontak" class="btn btn-text">Butuh bantuan? Hubungi kami</RouterLink>
          </div>

          <!-- 3. berhasil / gagal -->
          <div v-else-if="tahap === 'lunas'" class="form tengah" aria-live="polite">
            <i class="ikon pi pi-check-circle sukses" />
            <h1 class="display">Pembayaran berhasil 🎉</h1>
            <p class="muted lead">Akun <b v-if="form.username">@{{ form.username }}</b><template v-else>kamu</template> sudah aktif. Kamu akan diarahkan ke halaman masuk, pakai username dan password yang tadi diisi.</p>
            <RouterLink to="/login" class="btn btn-primary cta">Masuk sekarang <i class="pi pi-arrow-right" /></RouterLink>
            <small class="muted">Mengarahkan otomatis dalam 3 detik…</small>
          </div>

          <div v-else class="form tengah">
            <i class="ikon pi pi-times-circle gagal" />
            <h1 class="display">Pembayaran tidak berhasil</h1>
            <p class="muted lead">Pembayaran ditolak atau sudah kedaluwarsa. Tidak ada uang yang terpotong untuk pembayaran yang gagal.</p>
            <button class="btn btn-primary cta" @click="(tahap = 'isi'), lupakan()">Coba lagi</button>
          </div>
        </section>

        <aside class="card ringkas">
          <h2>Ringkasan pesanan</h2>
          <div class="produk">
            <BrandMark :slogan="false" class="mini" />
            <div>
              <b>Akses penuh MamahSuruhCPNS</b>
              <small class="muted">Sekali bayar, berlaku seterusnya</small>
            </div>
          </div>
          <ul class="fitur">
            <li v-for="f in FITUR" :key="f"><i class="pi pi-check" /> {{ f }}</li>
          </ul>
          <dl>
            <div><dt>Harga</dt><dd><s v-if="info.hargaCoret > info.harga" class="muted" style="margin-right: 8px">{{ rupiah(info.hargaCoret) }}</s>{{ rupiah(info.harga) }}</dd></div>
            <div v-if="diskon" class="hemat"><dt>Diskon referal</dt><dd>−{{ rupiah(diskon) }}</dd></div>
            <div class="total"><dt>Total bayar</dt><dd>{{ rupiah(total) }}</dd></div>
          </dl>
          <p class="aman"><i class="pi pi-lock" /> Pembayaran diproses Midtrans. Kami tidak menyimpan data kartu atau e-wallet kamu.</p>
        </aside>
      </div>
    </main>
  </PublikLayout>
</template>

<style scoped>




.utama-isi {
  padding-top: 28px;
  padding-bottom: 32px;
}

/* ---------- langkah ---------- */
.langkah {
  list-style: none;
  display: flex;
  gap: 8px;
  margin: 0 0 22px;
  padding: 0;
  font-weight: 600;
  font-size: 0.9rem;
  color: var(--muted);
}

.langkah li {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 10px;
  padding-bottom: 10px;
  border-bottom: 3px solid var(--line);
}

.langkah .no {
  width: 26px;
  height: 26px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  background: var(--line);
  color: var(--ink-2);
  font-size: 0.8rem;
}

.langkah .aktif {
  color: var(--ink);
  border-bottom-color: var(--accent);
}

.langkah .aktif .no {
  background: var(--accent);
  color: var(--accent-ink);
}

.langkah .lewat {
  color: var(--ink-2);
  border-bottom-color: var(--ok);
}

.langkah .lewat .no {
  background: var(--ok);
  color: #fff;
}

/* ---------- isi ---------- */
.grid {
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr);
  gap: 22px;
  align-items: start;
}

.utama {
  padding: 32px 34px;
}

.form {
  display: grid;
  gap: 8px;
  max-width: 440px;
}

.form h1 {
  margin: 0;
  font-size: 2rem;
  font-weight: 600;
}

.lead {
  margin: 0 0 8px;
  line-height: 1.6;
}

.form label {
  margin-top: 10px;
  font-weight: 600;
  font-size: 0.86rem;
}

.form small {
  font-size: 0.8rem;
}

.baris {
  display: flex;
  gap: 8px;
}

.atau {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 8px 0 0;
  font-size: 0.84rem;
  color: var(--muted);
}

.atau::before,
.atau::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--line);
}

.baris .btn {
  white-space: nowrap;
}

.cta {
  margin-top: 14px;
  padding: 14px;
  font-size: 1rem;
  text-align: center;
  justify-content: center;
  text-decoration: none;
}

.kecil {
  margin: 4px 0 0;
  font-size: 0.82rem;
  line-height: 1.5;
}

.result-box {
  padding: 10px 14px;
  font-size: 0.9rem;
}

.tengah {
  justify-items: center;
  text-align: center;
  margin: 0 auto;
  padding: 10px 0;
}

.ikon {
  font-size: 2.6rem;
  color: var(--accent);
  margin-bottom: 4px;
}

.ikon.sukses {
  color: var(--ok);
}

.ikon.gagal {
  color: var(--bad);
}

.tengah .btn,
.tengah .btn-text {
  width: 100%;
  max-width: 320px;
}

/* ---------- ringkasan ---------- */
.ringkas {
  padding: 24px 24px 20px;
  position: sticky;
  top: 92px;
}

.ringkas h2 {
  margin: 0 0 14px;
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
}

.produk {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 14px;
  border-bottom: 1px solid var(--line);
}

.produk .mini {
  zoom: 0.7;
}

.produk small {
  display: block;
}

.fitur {
  list-style: none;
  margin: 14px 0;
  padding: 0;
  display: grid;
  gap: 8px;
  font-size: 0.92rem;
}

.fitur i {
  color: var(--ok);
  margin-right: 6px;
  font-size: 0.8rem;
}

dl {
  margin: 0;
  padding-top: 12px;
  border-top: 1px solid var(--line);
  display: grid;
  gap: 8px;
}

dl div {
  display: flex;
  justify-content: space-between;
}

dt,
dd {
  margin: 0;
}

.hemat {
  color: var(--ok);
}

.total {
  padding-top: 10px;
  border-top: 1px dashed var(--line-2);
  font-weight: 800;
  font-size: 1.2rem;
}

.aman {
  margin: 14px 0 0;
  font-size: 0.8rem;
  line-height: 1.5;
  color: var(--muted);
}


@media (max-width: 860px) {
  .grid {
    grid-template-columns: 1fr;
  }

  .ringkas {
    position: static;
  }

  .utama {
    padding: 24px 20px;
  }

  .langkah {
    font-size: 0.78rem;
  }

  .langkah li {
    gap: 6px;
  }
}
</style>
