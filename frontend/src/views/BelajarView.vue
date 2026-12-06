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

  <div v-if="materi" class="grid-cards" :style="katStyle(tab)">
    <RouterLink v-for="m in daftar" :key="m.id" :to="`/belajar/${m.id}`" class="card hover materi">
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
    <p v-if="!daftar.length" class="muted">Tidak ada materi yang cocok dengan "{{ cari }}".</p>
  </div>
  <div v-else class="grid-cards">
    <Skeleton v-for="i in 8" :key="i" height="130px" border-radius="10px" />
  </div>
</template>

<style scoped>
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
