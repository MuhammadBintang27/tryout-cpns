<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import { errMsg, get, put } from '@/api/http'
import { katStyle } from '@/utils/kategori'
import OpsiJawaban from '@/components/OpsiJawaban.vue'
import SoalIsi from '@/components/SoalIsi.vue'

const route = useRoute()
const toast = useToast()
const confirm = useConfirm()
const materi = ref(null)
// progres disimpan di server per materi: soal terakhir, jawaban, dan soal yang pembahasannya sudah dibuka
const st = ref({ idx: 0, jawab: {}, buka: {} })
// tab "rangkuman" dibuka dulu kalau materi belum pernah dikerjakan
const tab = ref('soal')
let tunda
const simpan = () => put(`/progres/${route.params.id}`, st.value).catch(() => {})
// dikirim 0,8 detik setelah perubahan terakhir supaya klik beruntun tidak jadi banyak request
const pantau = () => watch(st, () => (clearTimeout(tunda), (tunda = setTimeout(simpan, 800))), { deep: true })

const soal = computed(() => materi.value?.soal[st.value.idx])
const tkp = computed(() => materi.value?.kategori === 'TKP')
const dibuka = computed(() => !!st.value.buka[soal.value?.id])
const jawab = computed({
  get: () => st.value.jawab[soal.value.id] || '',
  set: (v) => (st.value.jawab[soal.value.id] = v),
})
const skor5 = computed(() => soal.value?.skor && Object.keys(soal.value.skor).find((h) => soal.value.skor[h] === 5))

const status = (s) => {
  if (!st.value.buka[s.id]) return st.value.jawab[s.id] ? 'terjawab' : ''
  if (tkp.value) return st.value.jawab[s.id] ? 'benar' : 'salah'
  return st.value.jawab[s.id] === s.kunci ? 'benar' : 'salah'
}
const ringkas = computed(() => {
  const s = materi.value?.soal.filter((x) => st.value.buka[x.id]) || []
  const benar = s.filter((x) => status(x) === 'benar').length
  return { dibuka: s.length, benar, salah: s.length - benar }
})

const ke = (i) => {
  if (i >= 0 && i < materi.value.soal.length) st.value.idx = i
}
// filter level (Mudah/Sedang/Sulit) hanya muncul bila soalnya bertanda `level`; nomor soal tetap nomor asli, progres tidak berubah
const LEVEL = ['Mudah', 'Sedang', 'Sulit']
const lv = ref('')
const jumlahLevel = computed(() => Object.fromEntries(LEVEL.map((l) => [l, materi.value?.soal.filter((x) => x.level === l).length || 0])))
const adaLevel = computed(() => LEVEL.some((l) => jumlahLevel.value[l]))
const idxTampil = computed(() => (materi.value?.soal || []).map((_, i) => i).filter((i) => !lv.value || materi.value.soal[i].level === lv.value))
const posisi = computed(() => idxTampil.value.indexOf(st.value.idx))
// kotak nomor dibagi per halaman supaya materi dengan ratusan soal tidak memanjang ke bawah; halaman ikut soal yang aktif
const UKURAN = 50
const hal = ref(0)
const jmlHal = computed(() => Math.max(1, Math.ceil(idxTampil.value.length / UKURAN)))
const idxHal = computed(() => idxTampil.value.slice(hal.value * UKURAN, (hal.value + 1) * UKURAN))
watch(
  () => [posisi.value, idxTampil.value.length],
  () => (hal.value = Math.floor(Math.max(posisi.value, 0) / UKURAN)),
  { immediate: true },
)
const pilihLevel = (l) => {
  lv.value = lv.value === l ? '' : l
  if (!idxTampil.value.includes(st.value.idx) && idxTampil.value.length) st.value.idx = idxTampil.value[0]
}
const geser = (d) => {
  const n = idxTampil.value[posisi.value + d]
  if (n !== undefined) st.value.idx = n
}
const bukaPembahasan = () => (st.value.buka[soal.value.id] = true)
const ulangi = () =>
  confirm.require({
    message: 'Hapus semua jawaban di materi ini dan mulai dari soal 1?',
    header: 'Ulangi materi',
    acceptLabel: 'Ulangi',
    rejectLabel: 'Batal',
    accept: () => (st.value = { idx: 0, jawab: {}, buka: {} }),
  })

// pintasan keyboard: A-E pilih jawaban, ← → pindah soal, Enter buka pembahasan
const tombol = (e) => {
  if (!materi.value || tab.value !== 'soal' || e.target.closest('input, textarea') || e.ctrlKey || e.metaKey || e.altKey) return
  const h = e.key.toUpperCase()
  if ('ABCDE'.includes(h) && h.length === 1 && !dibuka.value) jawab.value = h
  else if (e.key === 'ArrowRight') geser(1)
  else if (e.key === 'ArrowLeft') geser(-1)
  else if (e.key === 'Enter' && !dibuka.value) bukaPembahasan()
}

onMounted(async () => {
  window.addEventListener('keydown', tombol)
  try {
    const [m, p] = await Promise.all([get(`/materi/${route.params.id}`), get(`/progres/${route.params.id}`)])
    if (p) st.value = { idx: 0, jawab: {}, buka: {}, ...p }
    if (st.value.idx >= m.soal.length) st.value.idx = 0
    if (m.rangkuman && !Object.keys(st.value.jawab).length && !Object.keys(st.value.buka).length) tab.value = 'rangkuman'
    materi.value = m
    pantau()
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', tombol)
  // progres yang belum sempat terkirim saat pindah halaman
  if (tunda) {
    clearTimeout(tunda)
    simpan()
  }
})
</script>

<template>
  <div v-if="materi" :style="katStyle(materi.kategori)">
    <div class="crumb">
      <RouterLink to="/belajar">Belajar</RouterLink>
      <i class="pi pi-angle-right" />
      <RouterLink :to="`/belajar?kat=${materi.kategori}`">{{ materi.kategori }}</RouterLink>
      <i class="pi pi-angle-right" />
      <span>{{ materi.judul }}</span>
    </div>

    <div class="card head">
      <div style="flex: 1; min-width: 200px">
        <h1>{{ materi.judul }}</h1>
        <div class="bar" style="margin-top: 10px; max-width: 420px"><i :style="{ width: (ringkas.dibuka / materi.soal.length) * 100 + '%' }" /></div>
      </div>
      <div class="head-stats">
        <div><b class="angka">{{ ringkas.dibuka }}<small>/{{ materi.soal.length }}</small></b><span>dibahas</span></div>
        <template v-if="!tkp">
          <div><b class="angka" style="color: var(--ok)">{{ ringkas.benar }}</b><span>benar</span></div>
          <div><b class="angka" style="color: var(--bad)">{{ ringkas.salah }}</b><span>salah</span></div>
        </template>
      </div>
    </div>

    <div v-if="materi.rangkuman" class="tab" role="tablist">
      <button role="tab" :aria-selected="tab === 'rangkuman'" :class="{ on: tab === 'rangkuman' }" @click="tab = 'rangkuman'">
        <i class="pi pi-book" /> Rangkuman
      </button>
      <button role="tab" :aria-selected="tab === 'soal'" :class="{ on: tab === 'soal' }" @click="tab = 'soal'">
        <i class="pi pi-pencil" /> Latihan soal <span class="muted">{{ materi.soal.length }}</span>
      </button>
    </div>

    <div v-if="tab === 'rangkuman'" class="card rangkuman">
      <SoalIsi :teks="materi.rangkuman" />
      <div class="row" style="margin-top: 18px">
        <span class="spacer" />
        <button class="btn btn-primary" @click="tab = 'soal'">Lanjut latihan soal <i class="pi pi-arrow-right" /></button>
      </div>
    </div>

    <div v-if="tab === 'soal' && adaLevel" class="row" style="margin-top: 18px; gap: 8px; flex-wrap: wrap" role="group" aria-label="Filter tingkat kesulitan">
      <span class="muted" style="font-size: 0.85rem">Tingkat:</span>
      <button :class="['btn', lv ? 'btn-ghost' : 'btn-primary']" style="padding: 6px 14px; font-size: 0.85rem" @click="lv = ''">Semua {{ materi.soal.length }}</button>
      <button
        v-for="l in LEVEL.filter((x) => jumlahLevel[x])"
        :key="l"
        :class="['btn', lv === l ? 'btn-primary' : 'btn-ghost']"
        style="padding: 6px 14px; font-size: 0.85rem"
        :aria-pressed="lv === l"
        @click="pilihLevel(l)"
      >
        {{ l }} {{ jumlahLevel[l] }}
      </button>
    </div>

    <div v-if="tab === 'soal'" class="layout-soal" style="margin-top: 18px">
      <div>
        <div class="card">
          <div class="row" style="margin-bottom: 14px">
            <span class="chip kat">{{ materi.kategori }}</span>
            <span v-if="soal.level" class="chip">{{ soal.level }}</span>
            <b>Soal {{ st.idx + 1 }} <span class="muted" style="font-weight: 500">dari {{ materi.soal.length }}</span></b>
            <span class="spacer" />
            <span v-if="tkp" class="chip">Tiap opsi bernilai 1–5</span>
          </div>
          <SoalIsi :teks="soal.teks" :gambar="soal.q" :alt="`Soal nomor ${st.idx + 1}`" />

          <div class="label-kecil">Pilih jawaban</div>
          <OpsiJawaban v-model="jawab" :kunci="soal.kunci" :skor="soal.skor" :tampil="dibuka" />

          <div class="row actions">
            <button class="btn btn-ghost" :disabled="posisi <= 0" @click="geser(-1)"><i class="pi pi-arrow-left" /> Sebelumnya</button>
            <span class="spacer" />
            <button v-if="!dibuka" class="btn btn-primary" @click="bukaPembahasan">Lihat pembahasan</button>
            <button class="btn btn-ghost" :disabled="posisi < 0 || posisi >= idxTampil.length - 1" @click="geser(1)">Berikutnya <i class="pi pi-arrow-right" /></button>
          </div>
        </div>

        <div v-if="dibuka" class="card" style="margin-top: 16px">
          <div v-if="tkp" :class="['result-box', skor5 === jawab ? 'ok' : 'info']">
            <div>
              {{ jawab ? `Jawabanmu ${jawab} bernilai ${soal.skor[jawab]} dari 5.` : 'Kamu belum memilih jawaban.' }}
              <div style="font-weight: 500">Opsi dengan skor tertinggi (5): <b>{{ skor5 }}</b></div>
            </div>
          </div>
          <div v-else :class="['result-box', jawab === soal.kunci ? 'ok' : 'bad']">
            <div>
              {{ jawab === soal.kunci ? 'Jawabanmu benar.' : jawab ? `Jawabanmu ${jawab} kurang tepat.` : 'Kamu belum memilih jawaban.' }}
              <div style="font-weight: 500">Kunci jawaban: <b>{{ soal.kunci }}</b></div>
            </div>
          </div>
          <div class="label-kecil">Pembahasan</div>
          <SoalIsi :teks="soal.bahas" :gambar="soal.p" :alt="`Pembahasan soal nomor ${st.idx + 1}`" />
        </div>
      </div>

      <aside class="card side">
        <div class="row" style="margin-bottom: 14px">
          <b>Nomor soal</b>
          <span class="spacer" />
          <button class="btn btn-ghost" style="padding: 7px 12px; font-size: 0.82rem" @click="ulangi">Ulangi</button>
        </div>
        <div v-if="jmlHal > 1" class="row" style="margin-bottom: 10px">
          <button class="btn btn-ghost" style="padding: 5px 10px" :disabled="hal === 0" aria-label="Halaman sebelumnya" @click="hal--"><i class="pi pi-angle-left" /></button>
          <span class="spacer" />
          <span class="muted" style="font-size: 0.82rem">{{ hal * UKURAN + 1 }}–{{ Math.min((hal + 1) * UKURAN, idxTampil.length) }} dari {{ idxTampil.length }}</span>
          <span class="spacer" />
          <button class="btn btn-ghost" style="padding: 5px 10px" :disabled="hal >= jmlHal - 1" aria-label="Halaman berikutnya" @click="hal++"><i class="pi pi-angle-right" /></button>
        </div>
        <div class="nomor-grid">
          <button v-for="i in idxHal" :key="materi.soal[i].id" :class="[status(materi.soal[i]), { aktif: i === st.idx }]" @click="ke(i)">{{ i + 1 }}</button>
        </div>
        <div class="legend">
          <span><i style="background: var(--accent)" /> Dijawab</span>
          <span><i style="background: var(--ok)" /> Benar</span>
          <span v-if="!tkp"><i style="background: var(--bad)" /> Salah</span>
          <span><i /> Belum</span>
        </div>
        <div class="muted keys"><kbd>A</kbd>–<kbd>E</kbd> pilih · <kbd>←</kbd><kbd>→</kbd> pindah · <kbd>Enter</kbd> pembahasan</div>
      </aside>
    </div>
  </div>
  <div v-else>
    <Skeleton height="90px" border-radius="10px" />
    <Skeleton height="480px" border-radius="10px" style="margin-top: 18px" />
  </div>
</template>

<style scoped>
.tab {
  display: flex;
  gap: 6px;
  margin-top: 18px;
  border-bottom: 1px solid var(--line);
}

.tab button {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  margin-bottom: -1px;
  font: inherit;
  font-weight: 600;
  color: var(--muted);
  background: none;
  border: 0;
  border-bottom: 2px solid transparent;
  cursor: pointer;
}

.tab button.on {
  color: var(--ink);
  border-bottom-color: var(--kat, var(--accent));
}

.rangkuman {
  margin-top: 18px;
}

.rangkuman :deep(.soal-frame) {
  border: 0;
  padding: 0;
}

.crumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.85rem;
  color: var(--muted);
  margin-bottom: 14px;
}

.crumb a:hover {
  color: var(--accent);
}

.crumb span {
  color: var(--ink);
  font-weight: 600;
}

.crumb .pi {
  font-size: 0.7rem;
}

.head {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.head h1 {
  font-size: 1.4rem;
}

.head-stats {
  display: flex;
  gap: 26px;
}

.head-stats b {
  display: block;
  font-size: 1.3rem;
  font-weight: 700;
}

.head-stats small {
  font-size: 0.85rem;
  color: var(--muted);
}

.head-stats span {
  font-size: 0.78rem;
  color: var(--muted);
}

.actions {
  margin-top: 22px;
  padding-top: 18px;
  border-top: 1px solid var(--line);
}

.keys {
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid var(--line);
  font-size: 0.76rem;
  line-height: 2;
}

@media (max-width: 600px) {
  .actions .btn {
    flex: 1;
    padding: 12px;
  }

  .actions .spacer {
    display: none;
  }
}
</style>
