<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { errMsg, get } from '@/api/http'
import { load, save } from '@/api/storage'
import { KAT, URUT, katStyle } from '@/utils/kategori'

const route = useRoute()
const router = useRouter()
const toast = useToast()
const materi = ref(null)
const semuaProgres = ref({})
// kategori ikut alamat (?kat=) supaya link di sidebar dan tombol kembali browser konsisten
const tab = computed(() => (URUT.includes(route.query.kat) ? route.query.kat : load('belajar:tab', 'TWK')))
const cari = ref('')

const pilihTab = (k) => {
  save('belajar:tab', k)
  router.replace({ query: { kat: k } })
}
const progres = (m) => {
  const st = semuaProgres.value[m.id] || {}
  return { dibuka: Object.keys(st.buka || {}).length, mulai: st.idx > 0 || Object.keys(st.jawab || {}).length > 0 }
}
const daftar = computed(() =>
  (materi.value?.[tab.value] || [])
    .map((m, i) => ({ ...m, no: i + 1, ...progres(m) }))
    .filter((m) => m.judul.toLowerCase().includes(cari.value.toLowerCase())),
)
// urutan tampil TIU: kemampuan, lalu subkategori (yang tidak terdaftar di sini ikut di belakang)
const URUT_SUB = {
  Verbal: ['Analitik', 'Silogisme', 'Penalaran Induktif', 'Analogi'],
  Numerik: ['Perbandingan Kuantitatif', 'Berhitung', 'Soal Cerita', 'Deret Angka'],
  Figural: ['Serial', 'Penalaran Matriks', 'Analogi', 'Ketidaksamaan'],
}
const LEVEL = ['Mudah', 'Sedang', 'Sulit']
const rank = (arr, v) => (arr.includes(v) ? arr.indexOf(v) : arr.length)
// materi yang punya `kelompok` (TIU) tampil per kemampuan > subkategori; yang tidak punya satu daftar tanpa judul
const grup = computed(() => {
  const g = []
  for (const m of daftar.value) {
    let x = g.find((y) => y.nama === (m.kelompok || ''))
    if (!x) g.push((x = { nama: m.kelompok || '', subs: [] }))
    let s = x.subs.find((y) => y.nama === (m.sub || ''))
    if (!s) x.subs.push((s = { nama: m.sub || '', items: [] }))
    s.items.push(m)
  }
  for (const x of g)
    for (const s of x.subs) {
      s.jumlah = s.items.reduce((a, m) => a + m.jumlah, 0)
      s.dibuka = s.items.reduce((a, m) => a + m.dibuka, 0)
      s.mulai = s.items.some((m) => m.mulai)
    }
  const k = Object.keys(URUT_SUB)
  g.sort((a, b) => rank(k, a.nama) - rank(k, b.nama))
  for (const x of g) x.subs.sort((a, b) => rank(URUT_SUB[x.nama] || [], a.nama) - rank(URUT_SUB[x.nama] || [], b.nama))
  return g
})
// drill-down TIU: kemampuan > kartu subkategori > paket/part (?sub=Kemampuan|Subkategori); pencarian menampilkan daftar paket datar
const kunciSub = (g, s) => `${g.nama}|${s.nama}`
const subAktif = computed(() => {
  const k = route.query.sub
  for (const g of grup.value) for (const s of g.subs) if (k && kunciSub(g, s) === k) return { ...s, kelompok: g.nama }
  return null
})
const modeSub = computed(() => grup.value.some((g) => g.nama) && !cari.value && !subAktif.value)
const kartu = computed(() => (subAktif.value && !cari.value ? subAktif.value.items : daftar.value))
// subkategori yang hanya punya satu paket langsung masuk ke paketnya
const linkSub = (g, s) => (s.items.length === 1 ? `/belajar/${s.items[0].id}` : { query: { kat: tab.value, sub: kunciSub(g, s) } })
const total = (k) => materi.value?.[k].reduce((a, m) => a + m.jumlah, 0)

onMounted(async () => {
  try {
    ;[materi.value, semuaProgres.value] = await Promise.all([get('/materi'), get('/progres')])
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
})
</script>

<template>
  <div class="page-head">
    <div class="eyebrow">Mode belajar</div>
    <h1>Belajar per materi</h1>
    <p>Kerjakan soal satu per satu, lalu buka pembahasannya. Progres tersimpan otomatis.</p>
  </div>

  <div class="tabs" role="tablist">
    <button
      v-for="k in URUT"
      :key="k"
      role="tab"
      :aria-selected="tab === k"
      :class="['tab', { on: tab === k }]"
      :style="katStyle(k)"
      @click="pilihTab(k)"
    >
      <span class="kat-label" style="margin: 0">{{ k }}</span>
      <span class="tab-nama">{{ KAT[k].nama }}</span>
      <span class="tab-count angka">{{ materi ? materi[k].length : '–' }} materi · {{ total(k) ?? '–' }} soal</span>
    </button>
  </div>

  <div class="row" style="margin: 24px 0 14px">
    <h2 style="font-size: 1.05rem">Materi {{ tab }}</h2>
    <span class="spacer" />
    <IconField>
      <InputIcon class="pi pi-search" />
      <InputText v-model="cari" placeholder="Cari materi" aria-label="Cari materi" />
    </IconField>
  </div>

  <template v-if="materi">
    <template v-if="modeSub">
      <div v-for="g in grup" :key="g.nama" :style="katStyle(tab)">
        <h3 class="kelompok">Kemampuan {{ g.nama }}</h3>
        <div class="grid-cards">
          <div v-for="s in g.subs" :key="s.nama" class="sub-wrap">
          <RouterLink :to="linkSub(g, s)" class="card hover materi">
            <h3>{{ s.nama }}</h3>
            <span class="muted" style="font-size: 0.8rem">{{ s.items.length }} paket · {{ s.jumlah }} soal</span>
            <div class="bar" style="margin: 16px 0 10px"><i :style="{ width: (s.dibuka / s.jumlah) * 100 + '%' }" /></div>
            <div class="row" style="font-size: 0.82rem">
              <span class="muted angka">{{ s.dibuka }}/{{ s.jumlah }} dibahas</span>
              <span class="spacer" />
              <span v-if="s.dibuka === s.jumlah" class="chip ok">Selesai</span>
              <span v-else-if="s.mulai" class="chip kat">Lanjutkan</span>
            </div>
          </RouterLink>
          <!-- pratinjau isi subkategori saat di-hover atau difokus; hanya hiasan (isi yang sama terlihat setelah klik) -->
          <div class="pop" aria-hidden="true">
            <b class="pop-judul">{{ s.items.length > 1 ? `Isi: ${s.items.length} paket` : 'Isi paket' }}</b>
            <ul>
              <li v-for="m in s.items.slice(0, 7)" :key="m.id">
                <span class="pn">{{ m.judul }}</span>
                <span class="muted angka">{{ m.jumlah }} soal</span>
                <span v-if="m.level" class="muted pl">{{ LEVEL.filter((l) => m.level[l]).map((l) => `${l} ${m.level[l]}`).join(' · ') }}</span>
              </li>
            </ul>
            <span v-if="s.items.length > 7" class="muted">+{{ s.items.length - 7 }} paket lagi</span>
            <span class="pop-aksi">{{ s.items.length > 1 ? 'Klik untuk memilih part' : 'Klik untuk mulai' }} <i class="pi pi-arrow-right" /></span>
          </div>
          </div>
        </div>
      </div>
    </template>
    <div v-else :style="katStyle(tab)">
      <template v-if="subAktif && !cari">
        <RouterLink :to="{ query: { kat: tab } }" class="muted kembali">‹ Semua subkategori</RouterLink>
        <h3 class="kelompok">Kemampuan {{ subAktif.kelompok }} › {{ subAktif.nama }}</h3>
      </template>
      <div class="grid-cards">
        <RouterLink v-for="m in kartu" :key="m.id" :to="`/belajar/${m.id}`" class="card hover materi">
          <span class="materi-no angka">{{ String(m.no).padStart(2, '0') }}</span>
          <h3>{{ m.judul }}</h3>
          <div class="bar" style="margin: 16px 0 10px"><i :style="{ width: (m.dibuka / m.jumlah) * 100 + '%' }" /></div>
          <div class="row" style="font-size: 0.82rem">
            <span class="muted angka">{{ m.dibuka }}/{{ m.jumlah }} dibahas</span>
            <span class="spacer" />
            <span v-if="m.dibuka === m.jumlah" class="chip ok">Selesai</span>
            <span v-else-if="m.mulai" class="chip kat">Lanjutkan</span>
          </div>
        </RouterLink>
      </div>
      <p v-if="!kartu.length" class="muted">Tidak ada materi yang cocok dengan "{{ cari }}".</p>
    </div>
  </template>
  <div v-else class="grid-cards">
    <Skeleton v-for="i in 8" :key="i" height="130px" border-radius="10px" />
  </div>
</template>

<style scoped>
.kelompok {
  margin: 22px 0 10px;
  font-size: 0.95rem;
}

.sub-wrap {
  position: relative;
}

.sub-wrap > .card {
  display: block; /* <a> bawaan inline; tanpa ini border dan latar kartu terpecah per baris teks */
  height: 100%;
}

/* panel pratinjau: selebar kartu, muncul di bawahnya; tidak menangkap klik supaya kartu tetap bisa diklik */
.pop {
  position: absolute;
  left: 0;
  right: 0;
  top: calc(100% + 6px);
  z-index: 20;
  display: grid;
  gap: 8px;
  padding: 12px 14px;
  background: var(--card);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  box-shadow: 0 10px 28px rgb(0 0 0 / 14%);
  font-size: 0.82rem;
  opacity: 0;
  visibility: hidden;
  transform: translateY(-4px);
  transition:
    opacity 0.15s ease,
    transform 0.15s ease,
    visibility 0.15s;
  pointer-events: none;
}

.sub-wrap:hover .pop,
.sub-wrap:focus-within .pop {
  opacity: 1;
  visibility: visible;
  transform: none;
  transition-delay: 0.12s; /* tidak berkedip saat kursor hanya lewat */
}

.pop-judul {
  font-size: 0.78rem;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--muted);
}

.pop ul {
  display: grid;
  gap: 7px;
  margin: 0;
  padding: 0;
  list-style: none;
}

.pop li {
  display: grid;
  grid-template-columns: 1fr auto;
  column-gap: 8px;
}

.pn {
  font-weight: 600;
}

.pl {
  grid-column: 1 / -1;
  font-size: 0.75rem;
}

.pop-aksi {
  padding-top: 8px;
  border-top: 1px solid var(--line);
  font-weight: 600;
  color: var(--kat);
}

@media (hover: none), (prefers-reduced-motion: reduce) {
  .pop {
    transition: none;
  }
}

@media (hover: none) {
  .pop {
    display: none; /* layar sentuh tidak punya hover; kartu langsung diklik */
  }
}

.kembali {
  display: inline-block;
  margin-top: 6px;
  font-size: 0.85rem;
}

.tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
  overflow: hidden;
}

.tab {
  display: grid;
  gap: 4px;
  text-align: left;
  padding: 16px 20px;
  border: 0;
  border-bottom: 3px solid transparent;
  background: none;
  font-family: var(--font);
  color: var(--ink);
  cursor: pointer;
}

.tab + .tab {
  border-left: 1px solid var(--line);
}

.tab:hover {
  background: var(--sunken);
}

.tab.on {
  border-bottom-color: var(--kat);
  background: color-mix(in srgb, var(--kat) 6%, var(--card));
}

.tab-nama {
  font-weight: 600;
  font-size: 0.95rem;
}

.tab-count {
  font-size: 0.8rem;
  color: var(--muted);
}

.materi-no {
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--muted);
}

.materi h3 {
  font-size: 1rem;
  line-height: 1.35;
  margin-top: 4px;
}

@media (max-width: 760px) {
  .tabs {
    grid-template-columns: 1fr;
  }

  .tab + .tab {
    border-left: 0;
    border-top: 1px solid var(--line);
  }
}
</style>
