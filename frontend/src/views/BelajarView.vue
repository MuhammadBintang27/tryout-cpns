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
  <div class="eyebrow">Mode Belajar</div>
  <h1 style="font-size: 1.8rem; margin: 4px 0 6px">Pilih materi yang mau kamu kuasai</h1>
  <p class="muted" style="margin: 0 0 22px">Kerjakan soal satu per satu, lalu buka pembahasannya. Progresmu tersimpan otomatis.</p>

  <div class="kat-pilih" role="tablist">
    <button
      v-for="k in URUT"
      :key="k"
      role="tab"
      :aria-selected="tab === k"
      :class="['kat-btn', { on: tab === k }]"
      :style="katStyle(k)"
      @click="pilihTab(k)"
    >
      <span class="icon-box"><i :class="KAT[k].icon" /></span>
      <span class="kat-btn-text">
        <b>{{ k }}</b>
        <small>{{ KAT[k].nama }}</small>
      </span>
      <span class="kat-btn-count">{{ materi ? materi[k].length : '–' }} materi · {{ total(k) ?? '–' }} soal</span>
    </button>
  </div>

  <div class="row" style="margin: 22px 0 14px">
    <h2 style="font-size: 1.15rem">Materi {{ tab }}</h2>
    <span class="spacer" />
    <IconField>
      <InputIcon class="pi pi-search" />
      <InputText v-model="cari" placeholder="Cari materi..." aria-label="Cari materi" style="border-radius: 12px" />
    </IconField>
  </div>

  <div v-if="materi" class="grid-cards" :style="katStyle(tab)">
    <RouterLink v-for="m in daftar" :key="m.id" :to="`/belajar/${m.id}`" class="card hover materi">
      <div class="row" style="align-items: start; flex-wrap: nowrap">
        <span class="materi-no">{{ String(m.no).padStart(2, '0') }}</span>
        <div style="min-width: 0">
          <h3>{{ m.judul }}</h3>
          <span class="muted" style="font-size: 0.85rem">{{ m.jumlah }} soal</span>
        </div>
      </div>
      <div class="bar" style="margin: 18px 0 10px"><i :style="{ width: (m.dibuka / m.jumlah) * 100 + '%' }" /></div>
      <div class="row" style="font-size: 0.82rem">
        <span class="muted">{{ m.dibuka }}/{{ m.jumlah }} dibahas</span>
        <span class="spacer" />
        <span v-if="m.dibuka === m.jumlah" class="chip ok"><i class="pi pi-check" /> Selesai</span>
        <span v-else-if="m.mulai" class="chip kat">Lanjutkan <i class="pi pi-arrow-right" /></span>
        <span v-else class="chip">Mulai</span>
      </div>
    </RouterLink>
    <p v-if="!daftar.length" class="muted">Tidak ada materi yang cocok dengan "{{ cari }}".</p>
  </div>
  <div v-else class="grid-cards">
    <Skeleton v-for="i in 8" :key="i" height="140px" border-radius="18px" />
  </div>
</template>

<style scoped>
.kat-pilih {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

.kat-btn {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 4px 14px;
  align-items: center;
  text-align: left;
  padding: 18px;
  border-radius: var(--radius);
  border: 1.5px solid var(--line);
  background: #fff;
  font-family: var(--font);
  color: var(--ink);
  cursor: pointer;
  transition: 0.15s;
  box-shadow: var(--shadow);
}

.kat-btn:hover {
  border-color: var(--kat);
}

.kat-btn.on {
  border-color: var(--kat);
  background: linear-gradient(180deg, var(--kat-bg), #fff);
  box-shadow: 0 0 0 4px var(--kat-bg), var(--shadow);
}

.kat-btn .icon-box {
  grid-row: span 2;
}

.kat-btn-text b {
  display: block;
  font-size: 1.15rem;
  font-weight: 800;
}

.kat-btn-text small {
  color: var(--muted);
  font-size: 0.8rem;
}

.kat-btn-count {
  grid-column: 2;
  font-size: 0.78rem;
  font-weight: 700;
  color: var(--kat);
}

.materi h3 {
  font-size: 1.02rem;
  line-height: 1.3;
}

.materi-no {
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  font-weight: 800;
  font-size: 0.85rem;
  background: var(--kat-bg);
  color: var(--kat);
}

@media (max-width: 760px) {
  .kat-pilih {
    grid-template-columns: 1fr;
  }
}
</style>
