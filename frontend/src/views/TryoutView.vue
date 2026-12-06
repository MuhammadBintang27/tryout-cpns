<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import { errMsg, img, post } from '@/api/http'
import { load, remove, save } from '@/api/storage'
import { KAT, URUT, katStyle } from '@/utils/kategori'
import { auth } from '@/stores/auth'
import OpsiJawaban from '@/components/OpsiJawaban.vue'

const router = useRouter()
const toast = useToast()
const confirm = useConfirm()
// sesi try out disimpan supaya tidak hilang saat halaman ter-refresh; waktu tetap berjalan dari jam selesai
const KUNCI = `tryout:aktif:${auth.user.id}`
const to = ref(load(KUNCI, null))
const sekarang = ref(Date.now())
const kirim = ref(false)
let timer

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
    const r = await post('/tryout/nilai', { soal: to.value.soal.map((s) => s.id), jawab: to.value.jawab })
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
      router.push('/')
    },
  })

async function mulai() {
  try {
    const r = await post('/tryout')
    to.value = { soal: r.soal, jawab: {}, ragu: {}, idx: 0, selesaiPada: Date.now() + r.durasiMenit * 60000 }
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
}

// gambar soal berikutnya dimuat lebih dulu supaya pindah soal terasa instan
watch(
  () => to.value?.idx,
  (i) => {
    const n = to.value?.soal[i + 1]
    if (n) new Image().src = img(n.q)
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
  <div v-if="!to" class="wrap">
    <div class="intro card">
      <div class="intro-head">
        <span class="logo" style="width: 52px; height: 52px; border-radius: 16px; font-size: 1.4rem"><i class="pi pi-stopwatch" /></span>
        <div>
          <div class="eyebrow">Simulasi CAT</div>
          <h1>Try Out SKD CPNS</h1>
        </div>
      </div>
      <div class="intro-kat">
        <div v-for="k in URUT" :key="k" :style="katStyle(k)">
          <span class="icon-box"><i :class="KAT[k].icon" /></span>
          <b>{{ k }}</b>
          <span>{{ KAT[k].jumlah }} soal · PG {{ KAT[k].pg }}</span>
        </div>
      </div>
      <ul class="intro-rules">
        <li><i class="pi pi-clock" /> Waktu <b>100 menit</b> untuk 110 soal. Saat waktu habis, jawaban dikirim otomatis.</li>
        <li><i class="pi pi-check-square" /> TWK & TIU: benar <b>+5</b>, salah/kosong 0. TKP: skor <b>1–5</b> per opsi.</li>
        <li><i class="pi pi-flag" /> Tandai <b>ragu-ragu</b> untuk soal yang mau dicek ulang.</li>
        <li><i class="pi pi-desktop" /> Pakai keyboard: <kbd>A</kbd>–<kbd>E</kbd> memilih, <kbd>←</kbd> <kbd>→</kbd> pindah soal.</li>
      </ul>
      <div class="row" style="gap: 12px">
        <RouterLink to="/" class="btn btn-ghost">Kembali</RouterLink>
        <button class="btn btn-primary" style="flex: 1" @click="mulai"><i class="pi pi-play" /> Mulai Sekarang</button>
      </div>
    </div>
  </div>

  <!-- ujian berjalan -->
  <template v-else>
    <header class="exam-bar">
      <div class="exam-bar-in">
        <span class="logo"><i class="pi pi-graduation-cap" /></span>
        <div class="exam-title">
          <b>Try Out SKD</b>
          <span>{{ terjawab }}/{{ to.soal.length }} terjawab</span>
        </div>
        <div class="exam-progress"><div class="bar"><i :style="{ width: (terjawab / to.soal.length) * 100 + '%' }" /></div></div>
        <div :class="['timer', { kritis: sisa < 300 }]" role="timer" :aria-label="`Sisa waktu ${jam}`"><i class="pi pi-clock" /> {{ jam }}</div>
      </div>
    </header>

    <div class="wrap layout-soal" :style="katStyle(soal.kategori)">
      <div class="card">
        <div class="row" style="margin-bottom: 14px">
          <span class="chip kat"><i :class="KAT[soal.kategori].icon" /> {{ soal.kategori }}</span>
          <b>Soal {{ to.idx + 1 }} <span class="muted" style="font-weight: 500">dari {{ to.soal.length }}</span></b>
          <span class="spacer" />
          <span v-if="to.ragu[soal.id]" class="chip" style="background: #fef3c7; color: #b45309"><i class="pi pi-flag-fill" /> Ragu-ragu</span>
        </div>
        <div class="soal-frame"><img :src="img(soal.q)" :alt="`Soal nomor ${to.idx + 1}`" class="soal-img" /></div>
        <div class="muted" style="margin: 18px 0 10px; font-size: 0.85rem; font-weight: 600">Pilih jawaban</div>
        <OpsiJawaban v-model="jawab" />
        <div class="row actions">
          <button class="btn btn-ghost" :disabled="to.idx === 0" @click="ke(to.idx - 1)"><i class="pi pi-arrow-left" /> Sebelumnya</button>
          <button :class="['btn btn-warn', { on: to.ragu[soal.id] }]" @click="to.ragu[soal.id] = !to.ragu[soal.id]"><i class="pi pi-flag" /> Ragu-ragu</button>
          <span class="spacer" />
          <button v-if="to.idx < to.soal.length - 1" class="btn btn-primary" @click="ke(to.idx + 1)">Berikutnya <i class="pi pi-arrow-right" /></button>
          <button v-else class="btn btn-success" @click="tanyaSelesai"><i class="pi pi-check" /> Selesai</button>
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
          <span><i style="background: var(--primary)" /> Dijawab</span>
          <span><i style="background: var(--warn)" /> Ragu-ragu</span>
          <span><i /> Belum</span>
        </div>
        <button class="btn btn-success" style="width: 100%; margin-top: 18px" :disabled="kirim" @click="tanyaSelesai">
          <i :class="kirim ? 'pi pi-spin pi-spinner' : 'pi pi-check'" /> Selesai & Nilai
        </button>
        <button class="btn" style="width: 100%; margin-top: 8px; color: var(--bad); background: none" @click="batalkan"><i class="pi pi-trash" /> Batalkan try out</button>
      </aside>
    </div>
  </template>
</template>

<style scoped>
.intro {
  max-width: 680px;
  margin: 30px auto;
  padding: 32px;
}

.intro-head {
  display: flex;
  align-items: center;
  gap: 16px;
}

.intro-head h1 {
  font-size: 1.7rem;
}

.intro-kat {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin: 26px 0;
}

.intro-kat > div {
  padding: 16px;
  border-radius: 16px;
  background: var(--kat-bg);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.intro-kat .icon-box {
  background: #fff;
  margin-bottom: 8px;
  width: 40px;
  height: 40px;
}

.intro-kat b {
  font-size: 1.15rem;
  color: var(--kat);
}

.intro-kat span:last-child {
  font-size: 0.8rem;
  color: var(--muted);
}

.intro-rules {
  list-style: none;
  padding: 0;
  margin: 0 0 26px;
  display: grid;
  gap: 12px;
  color: #334155;
}

.intro-rules li {
  display: flex;
  gap: 12px;
  align-items: baseline;
  line-height: 1.5;
}

.intro-rules .pi {
  color: var(--primary);
}

.exam-bar {
  position: sticky;
  top: 0;
  z-index: 20;
  background: #0f172a;
  color: #fff;
}

.exam-bar-in {
  max-width: 1160px;
  margin: 0 auto;
  padding: 12px 20px;
  display: flex;
  align-items: center;
  gap: 16px;
}

.exam-title b {
  display: block;
}

.exam-title span {
  font-size: 0.8rem;
  opacity: 0.7;
}

.exam-progress {
  flex: 1;
  max-width: 420px;
  margin-left: auto;
}

.exam-progress .bar {
  background: rgba(255, 255, 255, 0.14);
}

.exam-progress .bar i {
  background: linear-gradient(90deg, #60a5fa, #a78bfa);
}

.timer {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 9px 16px;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.1);
  font-weight: 800;
  font-size: 1.1rem;
  font-variant-numeric: tabular-nums;
}

.timer.kritis {
  background: #dc2626;
  animation: kedip 1s infinite;
}

@keyframes kedip {
  50% {
    opacity: 0.75;
  }
}

.side {
  top: 80px;
}

.actions {
  margin-top: 22px;
  padding-top: 18px;
  border-top: 1px solid #f0f2f7;
}

@media (max-width: 600px) {
  .intro {
    padding: 22px;
  }

  .intro-kat {
    grid-template-columns: 1fr;
  }

  .exam-progress,
  .exam-bar .logo {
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
