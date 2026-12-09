<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import { del, errMsg, get, img, post } from '@/api/http'
import { load, remove, save } from '@/api/storage'
import { KAT, URUT, katStyle } from '@/utils/kategori'
import { auth } from '@/stores/auth'
import OpsiJawaban from '@/components/OpsiJawaban.vue'
import SoalIsi from '@/components/SoalIsi.vue'
import CapLulus from '@/components/CapLulus.vue'

const router = useRouter()
const toast = useToast()
const confirm = useConfirm()
// sesi try out disimpan supaya tidak hilang saat halaman ter-refresh; waktu tetap berjalan dari jam selesai
const KUNCI = `tryout:aktif:${auth.user.id}`
const to = ref(load(KUNCI, null))
const sekarang = ref(Date.now())
const kirim = ref(false)
const jumlahPaket = ref(0)
const riwayat = ref([])
const pilihan = ref(1)
let timer

// rekap per paket dari riwayat: berapa kali dikerjakan & nilai terbaik (0 = paket acak)
const rekap = (p) => {
  const t = riwayat.value.filter((r) => (r.paket ?? 0) === p).map((r) => r.total)
  return t.length ? `${t.length}× · terbaik ${Math.max(...t)}` : 'Belum dikerjakan'
}

watch(to, (v) => v && save(KUNCI, v), { deep: true })

const soal = computed(() => to.value?.soal[to.value.idx])
const jawab = computed({
  get: () => to.value.jawab[soal.value.id] || '',
  set: (v) => (to.value.jawab[soal.value.id] = v),
})
const sisa = computed(() => Math.max(0, Math.floor((to.value?.selesaiPada - sekarang.value) / 1000)))
const jam = computed(() => {
  const s = sisa.value
  return [Math.floor(s / 3600), Math.floor((s % 3600) / 60), s % 60].map((n) => String(n).padStart(2, '0')).join(':')
})
const terjawab = computed(() => to.value?.soal.filter((s) => to.value.jawab[s.id]).length || 0)
const ragu = computed(() => to.value?.soal.filter((s) => to.value.ragu[s.id]).length || 0)

const ke = (i) => {
  if (i >= 0 && i < to.value.soal.length) to.value.idx = i
}
const kelas = (s, i) => [to.value.ragu[s.id] ? 'ragu' : to.value.jawab[s.id] ? 'terjawab' : '', { aktif: i === to.value.idx }]

async function selesai() {
  if (kirim.value) return
  kirim.value = true
  try {
    const r = await post('/tryout/nilai', { soal: to.value.soal.map((s) => s.id), jawab: to.value.jawab, paket: to.value.paket || 0 })
    remove(KUNCI)
    to.value = null
    router.replace(`/hasil/${r.id}`)
  } catch (e) {
    toast.add({ severity: 'error', summary: 'Gagal mengirim jawaban', detail: errMsg(e) + '. Jawaban tetap tersimpan, coba lagi.', life: 6000 })
  } finally {
    kirim.value = false
  }
}

const tanyaSelesai = () =>
  confirm.require({
    header: 'Selesaikan try out?',
    message: `${terjawab.value} dari ${to.value.soal.length} soal sudah dijawab${ragu.value ? `, ${ragu.value} masih ragu-ragu` : ''}. Jawaban tidak bisa diubah lagi setelah ini.`,
    acceptLabel: 'Selesai & Nilai',
    rejectLabel: 'Kembali',
    accept: selesai,
  })

const batalkan = () =>
  confirm.require({
    header: 'Batalkan try out?',
    message: 'Semua jawaban try out ini akan dihapus.',
    acceptLabel: 'Batalkan',
    rejectLabel: 'Tidak',
    acceptProps: { severity: 'danger' },
    accept: () => {
      remove(KUNCI)
      to.value = null
      router.push('/beranda')
    },
  })

const adaRiwayat = computed(() => riwayat.value.some((r) => (r.paket ?? 0) === pilihan.value))
const namaPaket = computed(() => (pilihan.value ? `Paket ${pilihan.value}` : 'paket Acak'))
const resetPaket = () =>
  confirm.require({
    header: `Reset ${namaPaket.value}?`,
    message: `Semua riwayat dan nilai ${namaPaket.value} akan dihapus permanen, jadi paket ini kembali "Belum dikerjakan".`,
    acceptLabel: 'Reset',
    rejectLabel: 'Batal',
    acceptProps: { severity: 'danger' },
    accept: async () => {
      try {
        await del(`/hasil?paket=${pilihan.value}`)
        riwayat.value = riwayat.value.filter((r) => (r.paket ?? 0) !== pilihan.value)
        toast.add({ severity: 'success', summary: `Riwayat ${namaPaket.value} direset`, life: 3000 })
      } catch (e) {
        toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
      }
    },
  })

async function mulai() {
  try {
    const r = await post('/tryout', { paket: pilihan.value })
    to.value = { soal: r.soal, paket: r.paket, jawab: {}, ragu: {}, idx: 0, selesaiPada: Date.now() + r.durasiMenit * 60000 }
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
}

// gambar soal berikutnya dimuat lebih dulu supaya pindah soal terasa instan
watch(
  () => to.value?.idx,
  (i) => {
    const n = to.value?.soal[i + 1]
    if (n?.q) new Image().src = img(n.q)
  },
)

watch(sisa, (s) => {
  if (s === 0 && to.value && !kirim.value) {
    toast.add({ severity: 'warn', summary: 'Waktu habis', detail: 'Jawaban dikirim otomatis.', life: 5000 })
    selesai()
  }
})

// pintasan keyboard: A-E pilih jawaban, ← → pindah soal
const tombol = (e) => {
  if (!to.value || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('.p-dialog')) return
  const h = e.key.toUpperCase()
  if (h.length === 1 && 'ABCDE'.includes(h)) jawab.value = h
  else if (e.key === 'ArrowRight') ke(to.value.idx + 1)
  else if (e.key === 'ArrowLeft') ke(to.value.idx - 1)
}

onMounted(() => {
  if (!to.value) {
    get('/tryout/paket').then((r) => (jumlahPaket.value = r.jumlah)).catch(() => {})
    get('/hasil').then((h) => (riwayat.value = h)).catch(() => {})
  }
  timer = setInterval(() => (sekarang.value = Date.now()), 1000)
  window.addEventListener('keydown', tombol)
})
onBeforeUnmount(() => {
  clearInterval(timer)
  window.removeEventListener('keydown', tombol)
})
</script>

<template>
  <!-- layar pembuka -->
  <div v-if="!to" class="split split-tryout">
    <section class="panel-gelap">
      <RouterLink to="/beranda" class="kembali"><i class="pi pi-arrow-left" /> Balik ke beranda</RouterLink>
      <div>
        <div class="eyebrow">Simulasi CAT · SKD CPNS</div>
        <h1>Siap ngegas,<br /><em>calon ASN?</em></h1>
        <p>Anggap aja ini ujian beneran: waktunya jalan terus dan nilainya dihitung pakai passing grade asli. Tapi santai, namanya juga latihan.</p>
      </div>
      <div class="jam">
        <span class="display">100:00</span>
        <small>menit buat 110 soal</small>
      </div>
      <CapLulus class="panel-cap" />
    </section>

    <section class="split-isi">
      <div class="intro">
        <h2>Komposisi soal</h2>
        <div class="komposisi-bar" aria-hidden="true">
          <i v-for="k in URUT" :key="k" :style="{ flex: KAT[k].jumlah, background: KAT[k].warna }" />
        </div>
        <div class="komposisi">
          <div v-for="k in URUT" :key="k" :style="katStyle(k)">
            <span class="kat-label" style="margin: 0">{{ k }}</span>
            <b class="display">{{ KAT[k].jumlah }}</b>
            <span>soal · PG {{ KAT[k].pg }}</span>
          </div>
        </div>

        <h2 style="margin-top: 34px">Pilih paket</h2>
        <div class="paket" role="radiogroup" aria-label="Paket try out">
          <button
            v-for="p in [...Array.from({ length: jumlahPaket }, (_, i) => i + 1), 0]"
            :key="p"
            role="radio"
            :aria-checked="pilihan === p"
            :class="{ on: pilihan === p }"
            @click="pilihan = p"
          >
            <b>{{ p ? `Paket ${p}` : 'Acak' }}</b>
            <small>{{ p ? rekap(p) : 'Soal beda tiap kali' }}</small>
          </button>
        </div>
        <button v-if="adaRiwayat" class="btn btn-text reset" @click="resetPaket"><i class="pi pi-refresh" /> Reset riwayat {{ namaPaket }}</button>

        <h2 style="margin-top: 34px">Aturan main</h2>
        <ol class="aturan">
          <li><span><b>Waktu habis = kumpul otomatis.</b> Jawaban yang sudah diisi tetap dinilai.</span></li>
          <li><span><b>TWK & TIU:</b> benar dapat +5, salah atau kosong 0. <b>TKP:</b> tiap opsi bernilai 1–5.</span></li>
          <li><span><b>Ragu?</b> Tandai dulu, cek lagi sebelum selesai.</span></li>
          <li><span><b>Pakai keyboard:</b> <kbd>A</kbd>–<kbd>E</kbd> buat jawab, <kbd>←</kbd> <kbd>→</kbd> pindah soal.</span></li>
        </ol>

        <div class="aksi">
        <button class="btn btn-primary mulai" @click="mulai">Mulai {{ pilihan ? `paket ${pilihan}` : 'paket acak' }} <i class="pi pi-arrow-right" /></button>
        <p class="muted catatan">Progres tersimpan di perangkat ini, jadi aman kalau halaman ke-refresh.</p>
        </div>
      </div>
    </section>
  </div>

  <!-- ujian berjalan -->
  <template v-else>
    <header class="exam-bar">
      <div class="exam-bar-in">
        <div class="exam-title">
          <b>Try Out SKD · {{ to.paket ? `Paket ${to.paket}` : 'Acak' }}</b>
          <span class="angka">{{ terjawab }}/{{ to.soal.length }} terjawab</span>
        </div>
        <div class="exam-progress"><div class="bar"><i :style="{ width: (terjawab / to.soal.length) * 100 + '%' }" /></div></div>
        <div :class="['timer', { kritis: sisa < 300 }]" role="timer" :aria-label="`Sisa waktu ${jam}`">{{ jam }}</div>
      </div>
    </header>

    <div class="wrap layout-soal" :style="katStyle(soal.kategori)">
      <div class="card">
        <div class="row" style="margin-bottom: 14px">
          <span class="chip kat">{{ soal.kategori }}</span>
          <b>Soal {{ to.idx + 1 }} <span class="muted" style="font-weight: 500">dari {{ to.soal.length }}</span></b>
          <span class="spacer" />
          <span v-if="to.ragu[soal.id]" class="chip ragu">Ragu-ragu</span>
        </div>
        <SoalIsi :teks="soal.teks" :gambar="soal.q" :alt="`Soal nomor ${to.idx + 1}`" />
        <div class="label-kecil">Pilih jawaban</div>
        <OpsiJawaban v-model="jawab" />
        <div class="row actions">
          <button class="btn btn-ghost" :disabled="to.idx === 0" @click="ke(to.idx - 1)"><i class="pi pi-arrow-left" /> Sebelumnya</button>
          <button :class="['btn btn-warn', { on: to.ragu[soal.id] }]" @click="to.ragu[soal.id] = !to.ragu[soal.id]">Ragu-ragu</button>
          <span class="spacer" />
          <button v-if="to.idx < to.soal.length - 1" class="btn btn-primary" @click="ke(to.idx + 1)">Berikutnya <i class="pi pi-arrow-right" /></button>
          <button v-else class="btn btn-success" @click="tanyaSelesai">Selesai</button>
        </div>
      </div>

      <aside class="card side">
        <div v-for="k in URUT" :key="k" :style="katStyle(k)">
          <div class="kat-label">{{ k }} · {{ KAT[k].nama }}</div>
          <div class="nomor-grid">
            <template v-for="(s, i) in to.soal" :key="s.id">
              <button v-if="s.kategori === k" :class="kelas(s, i)" @click="ke(i)">{{ i + 1 }}</button>
            </template>
          </div>
        </div>
        <div class="legend">
          <span><i style="background: var(--accent)" /> Dijawab</span>
          <span><i style="background: var(--warn)" /> Ragu-ragu</span>
          <span><i /> Belum</span>
        </div>
        <button class="btn btn-success" style="width: 100%; margin-top: 18px" :disabled="kirim" @click="tanyaSelesai">
          <i v-if="kirim" class="pi pi-spin pi-spinner" /> Selesai & nilai
        </button>
        <button class="btn btn-text" style="width: 100%; margin-top: 6px; color: var(--bad)" @click="batalkan">Batalkan try out</button>
      </aside>
    </div>
  </template>
</template>

<style scoped>
.kembali {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 0.88rem;
  font-weight: 600;
  color: #b9b4aa;
}

.kembali:hover {
  color: #fff;
}

.jam span {
  display: block;
  font-size: clamp(3rem, 6vw, 4.6rem);
  line-height: 1;
  font-variant-numeric: tabular-nums;
}

.jam small {
  color: #8f8b82;
  font-size: 0.88rem;
}

.intro {
  width: 100%;
  max-width: 480px;
}

.reset {
  margin-top: 8px;
  padding: 6px 0;
  font-size: 0.84rem;
  color: var(--bad);
}

.intro h2 {
  font-size: 0.78rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  color: var(--muted);
  margin-bottom: 14px;
}

.komposisi-bar {
  display: flex;
  gap: 3px;
  height: 10px;
  border-radius: 5px;
  overflow: hidden;
}

.komposisi {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-top: 16px;
}

.komposisi > div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.komposisi b {
  font-size: 2.2rem;
  line-height: 1.1;
  margin-top: 6px;
}

.komposisi span:last-child {
  font-size: 0.82rem;
  color: var(--muted);
}

.aturan {
  list-style: none;
  counter-reset: n;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 2px;
}

.aturan li {
  counter-increment: n;
  display: grid;
  grid-template-columns: 34px 1fr;
  padding: 12px 0;
  border-top: 1px solid var(--line);
  line-height: 1.55;
  color: var(--ink-2);
  font-size: 0.93rem;
}

.aturan li::before {
  content: counter(n, decimal-leading-zero);
  font: 600 0.95rem var(--font-display);
  color: var(--accent);
  padding-top: 1px;
}

.paket {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(130px, 1fr));
  gap: 8px;
}

.paket button {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 10px 12px;
  text-align: left;
  font: inherit;
  color: var(--ink-2);
  background: var(--card);
  border: 1px solid var(--line-2);
  border-radius: 8px;
  cursor: pointer;
}

.paket button.on {
  border-color: var(--accent);
  box-shadow: inset 0 0 0 1px var(--accent);
  color: var(--ink);
}

.paket small {
  font-size: 0.76rem;
  color: var(--muted);
}

.aksi {
  position: sticky;
  bottom: 0;
  margin-top: 20px;
  padding: 14px 0 16px;
  background: var(--bg);
  box-shadow: 0 -14px 14px -6px var(--bg);
}

.mulai {
  width: 100%;
  padding: 15px;
  font-size: 1rem;
}

.catatan {
  margin: 12px 0 0;
  font-size: 0.8rem;
  text-align: center;
}

.exam-bar {
  position: sticky;
  top: 0;
  z-index: 20;
  background: var(--card);
  border-bottom: 1px solid var(--line);
}

.exam-bar-in {
  max-width: 1180px;
  margin: 0 auto;
  padding: 12px 32px;
  display: flex;
  align-items: center;
  gap: 20px;
}

.exam-title b {
  display: block;
}

.exam-title span {
  font-size: 0.8rem;
  color: var(--muted);
}

.exam-progress {
  flex: 1;
  max-width: 420px;
  margin-left: auto;
}

.timer {
  padding: 8px 14px;
  border-radius: 8px;
  border: 1px solid var(--line-2);
  font-weight: 700;
  font-size: 1.1rem;
  font-variant-numeric: tabular-nums;
}

.timer.kritis {
  color: #fff;
  background: var(--bad);
  border-color: var(--bad);
}

.chip.ragu {
  background: color-mix(in srgb, var(--warn) 14%, var(--card));
  color: var(--warn);
}

.side {
  top: 80px;
}

.actions {
  margin-top: 22px;
  padding-top: 18px;
  border-top: 1px solid var(--line);
}

@media (max-width: 600px) {
  .exam-bar-in {
    padding: 10px 14px;
  }

  .exam-progress {
    display: none;
  }

  .timer {
    margin-left: auto;
  }

  .actions .btn {
    flex: 1;
    padding: 12px 10px;
  }

  .actions .spacer {
    display: none;
  }
}
</style>
