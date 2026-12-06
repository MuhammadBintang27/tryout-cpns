<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import { errMsg, get, img, put } from '@/api/http'
import { katStyle } from '@/utils/kategori'
import OpsiJawaban from '@/components/OpsiJawaban.vue'

const route = useRoute()
const toast = useToast()
const confirm = useConfirm()
const materi = ref(null)
// progres disimpan di server per materi: soal terakhir, jawaban, dan soal yang pembahasannya sudah dibuka
const st = ref({ idx: 0, jawab: {}, buka: {} })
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
  if (!materi.value || e.target.closest('input, textarea') || e.ctrlKey || e.metaKey || e.altKey) return
  const h = e.key.toUpperCase()
  if ('ABCDE'.includes(h) && h.length === 1 && !dibuka.value) jawab.value = h
  else if (e.key === 'ArrowRight') ke(st.value.idx + 1)
  else if (e.key === 'ArrowLeft') ke(st.value.idx - 1)
  else if (e.key === 'Enter' && !dibuka.value) bukaPembahasan()
}

onMounted(async () => {
  window.addEventListener('keydown', tombol)
  try {
    const [m, p] = await Promise.all([get(`/materi/${route.params.id}`), get(`/progres/${route.params.id}`)])
    if (p) st.value = { idx: 0, jawab: {}, buka: {}, ...p }
    if (st.value.idx >= m.soal.length) st.value.idx = 0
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
      <span class="icon-box"><i class="pi pi-book" /></span>
      <div style="flex: 1; min-width: 200px">
        <h1>{{ materi.judul }}</h1>
        <div class="bar" style="margin-top: 10px; max-width: 420px"><i :style="{ width: (ringkas.dibuka / materi.soal.length) * 100 + '%' }" /></div>
      </div>
      <div class="head-stats">
        <div><b>{{ ringkas.dibuka }}<small>/{{ materi.soal.length }}</small></b><span>dibahas</span></div>
        <template v-if="!tkp">
          <div><b style="color: var(--ok)">{{ ringkas.benar }}</b><span>benar</span></div>
          <div><b style="color: var(--bad)">{{ ringkas.salah }}</b><span>salah</span></div>
        </template>
      </div>
    </div>

    <div class="layout-soal" style="margin-top: 18px">
      <div>
        <div class="card">
          <div class="row" style="margin-bottom: 14px">
            <span class="chip kat">{{ materi.kategori }}</span>
            <b>Soal {{ st.idx + 1 }} <span class="muted" style="font-weight: 500">dari {{ materi.soal.length }}</span></b>
            <span class="spacer" />
            <span v-if="tkp" class="chip"><i class="pi pi-info-circle" /> Tiap opsi bernilai 1–5</span>
          </div>
          <div class="soal-frame"><img :src="img(soal.q)" :alt="`Soal nomor ${st.idx + 1}`" class="soal-img" /></div>

          <div class="muted" style="margin: 18px 0 10px; font-size: 0.85rem; font-weight: 600">Pilih jawaban</div>
          <OpsiJawaban v-model="jawab" :kunci="soal.kunci" :skor="soal.skor" :tampil="dibuka" />

          <div class="row actions">
            <button class="btn btn-ghost" :disabled="st.idx === 0" @click="ke(st.idx - 1)"><i class="pi pi-arrow-left" /> Sebelumnya</button>
            <span class="spacer" />
            <button v-if="!dibuka" class="btn btn-primary" @click="bukaPembahasan"><i class="pi pi-eye" /> Lihat Pembahasan</button>
            <button class="btn btn-ghost" :disabled="st.idx === materi.soal.length - 1" @click="ke(st.idx + 1)">Berikutnya <i class="pi pi-arrow-right" /></button>
          </div>
        </div>

        <div v-if="dibuka" class="card" style="margin-top: 16px">
          <div v-if="tkp" :class="['result-box', skor5 === jawab ? 'ok' : 'info']">
            <i :class="skor5 === jawab ? 'pi pi-check-circle' : 'pi pi-info-circle'" />
            <div>
              {{ jawab ? `Jawabanmu ${jawab} bernilai ${soal.skor[jawab]} dari 5.` : 'Kamu belum memilih jawaban.' }}
              <div style="font-weight: 500">Opsi dengan skor tertinggi (5): <b>{{ skor5 }}</b></div>
            </div>
          </div>
          <div v-else :class="['result-box', jawab === soal.kunci ? 'ok' : 'bad']">
            <i :class="jawab === soal.kunci ? 'pi pi-check-circle' : 'pi pi-times-circle'" />
            <div>
              {{ jawab === soal.kunci ? 'Mantap, jawabanmu benar!' : jawab ? `Jawabanmu ${jawab} kurang tepat.` : 'Kamu belum memilih jawaban.' }}
              <div style="font-weight: 500">Kunci jawaban: <b>{{ soal.kunci }}</b></div>
            </div>
          </div>
          <h3 style="margin: 20px 0 12px"><i class="pi pi-lightbulb" style="color: var(--warn)" /> Pembahasan</h3>
          <div class="soal-frame"><img :src="img(soal.p)" :alt="`Pembahasan soal nomor ${st.idx + 1}`" class="soal-img" /></div>
        </div>
      </div>

      <aside class="card side">
        <div class="row" style="margin-bottom: 14px">
          <b>Nomor Soal</b>
          <span class="spacer" />
          <button class="btn btn-ghost" style="padding: 7px 12px; font-size: 0.82rem" @click="ulangi"><i class="pi pi-refresh" /> Ulangi</button>
        </div>
        <div class="nomor-grid">
          <button v-for="(s, i) in materi.soal" :key="s.id" :class="[status(s), { aktif: i === st.idx }]" @click="ke(i)">{{ i + 1 }}</button>
        </div>
        <div class="legend">
          <span><i style="background: var(--primary)" /> Dijawab</span>
          <span><i style="background: #22c55e" /> Benar</span>
          <span v-if="!tkp"><i style="background: #ef4444" /> Salah</span>
          <span><i /> Belum</span>
        </div>
        <div class="muted keys"><kbd>A</kbd>–<kbd>E</kbd> pilih · <kbd>←</kbd><kbd>→</kbd> pindah · <kbd>Enter</kbd> pembahasan</div>
      </aside>
    </div>
  </div>
  <div v-else>
    <Skeleton height="90px" border-radius="18px" />
    <Skeleton height="480px" border-radius="18px" style="margin-top: 18px" />
  </div>
</template>

<style scoped>
.crumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 0.85rem;
  color: var(--muted);
  margin-bottom: 14px;
}

.crumb a:hover {
  color: var(--primary);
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
  font-size: 1.35rem;
  font-weight: 800;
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
  border-top: 1px solid #f0f2f7;
}

.keys {
  margin-top: 16px;
  padding-top: 14px;
  border-top: 1px solid #f0f2f7;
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
