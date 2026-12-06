<script setup>
import { computed, onMounted, ref } from 'vue'
import { get } from '@/api/http'
import { load } from '@/api/storage'
import { auth } from '@/stores/auth'
import { KAT, URUT, katStyle } from '@/utils/kategori'
import RiwayatList from '@/components/RiwayatList.vue'

const aktif = load(`tryout:aktif:${auth.user.id}`, null)
const riwayat = ref([])
const materi = ref(null)

const jumlahSoal = (k) => materi.value?.[k].reduce((a, m) => a + m.jumlah, 0)
const totalSoal = computed(() => materi.value && URUT.reduce((a, k) => a + jumlahSoal(k), 0))
const statistik = computed(() => {
  const t = riwayat.value.map((r) => r.total)
  return [
    { label: 'Try out selesai', nilai: t.length },
    { label: 'Nilai terbaik', nilai: t.length ? Math.max(...t) : '–' },
    { label: 'Rata-rata', nilai: t.length ? Math.round(t.reduce((a, b) => a + b) / t.length) : '–' },
    { label: 'Lulus passing grade', nilai: riwayat.value.filter((r) => URUT.every((k) => r.lulus?.[k])).length },
  ]
})
const tanggal = new Date().toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })

onMounted(() => {
  // angka bank soal & riwayat: gagal dimuat cukup tampil kosong
  get('/materi').then((m) => (materi.value = m)).catch(() => {})
  get('/hasil').then((h) => (riwayat.value = h)).catch(() => {})
})
</script>

<template>
  <div class="page-head">
    <div class="eyebrow">{{ tanggal }}</div>
    <h1>Halo, {{ auth.user.nama.split(' ')[0] }}.</h1>
    <p>Latihan rutin dengan simulasi CAT, lalu perkuat materi yang masih lemah lewat mode belajar.</p>
  </div>

  <div class="atas">
    <div class="card mulai">
      <div class="label-kecil" style="margin-top: 0">{{ aktif ? 'Sedang berjalan' : 'Simulasi CAT' }}</div>
      <template v-if="aktif">
        <h2>Try out kamu belum selesai</h2>
        <p class="muted">{{ Object.values(aktif.jawab).filter(Boolean).length }} dari {{ aktif.soal.length }} soal sudah dijawab. Waktu tetap berjalan.</p>
      </template>
      <template v-else>
        <h2>Try Out SKD</h2>
        <p class="muted">110 soal dalam 100 menit, dinilai sesuai aturan dan passing grade SKD CPNS.</p>
      </template>
      <div class="komposisi">
        <div v-for="k in URUT" :key="k" :style="katStyle(k)">
          <span class="kat-label">{{ k }}</span>
          <b class="angka">{{ KAT[k].jumlah }}</b> <span class="muted">soal</span>
        </div>
      </div>
      <RouterLink to="/tryout" class="btn btn-primary">{{ aktif ? 'Lanjutkan try out' : 'Mulai try out' }} <i class="pi pi-arrow-right" /></RouterLink>
    </div>

    <div class="card stats">
      <div v-for="s in statistik" :key="s.label">
        <b class="angka">{{ s.nilai }}</b>
        <span>{{ s.label }}</span>
      </div>
    </div>
  </div>

  <div class="section-title">
    <h2>Materi belajar</h2>
    <span class="spacer" />
    <span class="muted" style="font-size: 0.85rem">{{ totalSoal ? totalSoal.toLocaleString('id-ID') + ' soal dengan pembahasan' : '' }}</span>
  </div>
  <div class="card daftar-kat">
    <RouterLink v-for="k in URUT" :key="k" :to="`/belajar?kat=${k}`" class="kat-row" :style="katStyle(k)">
      <span class="kat-label" style="margin: 0; width: 64px">{{ k }}</span>
      <span class="kat-nama">{{ KAT[k].nama }}</span>
      <span class="muted angka">{{ materi ? materi[k].length + ' materi' : '' }}</span>
      <span class="muted angka">{{ jumlahSoal(k) ?? '' }} soal</span>
      <span class="muted angka">PG {{ KAT[k].pg }}</span>
      <i class="pi pi-arrow-right muted" />
    </RouterLink>
  </div>

  <div class="section-title">
    <h2>Riwayat try out</h2>
    <span class="spacer" />
    <RouterLink v-if="riwayat.length > 5" to="/riwayat" class="btn btn-text" style="padding: 0">Lihat semua</RouterLink>
  </div>
  <div v-if="!riwayat.length" class="card muted">Belum ada try out yang selesai. Nilai dan perkembanganmu akan muncul di sini.</div>
  <RiwayatList v-else :items="riwayat.slice(0, 5)" :nomor-awal="riwayat.length" />
</template>

<style scoped>
.atas {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 16px;
}

.mulai h2 {
  font-size: 1.4rem;
}

.mulai p {
  margin: 8px 0 22px;
  line-height: 1.55;
}

.komposisi {
  display: flex;
  gap: 28px;
  margin-bottom: 24px;
  padding: 16px 0;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
}

.komposisi b {
  font-size: 1.5rem;
}

.stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 0;
}

.stats > div {
  padding: 22px;
  display: flex;
  flex-direction: column;
  justify-content: end;
  gap: 4px;
}

.stats > div:nth-child(odd) {
  border-right: 1px solid var(--line);
}

.stats > div:nth-child(-n + 2) {
  border-bottom: 1px solid var(--line);
}

.stats b {
  font-size: 1.9rem;
  font-weight: 700;
  letter-spacing: -0.02em;
}

.stats span {
  font-size: 0.82rem;
  color: var(--muted);
}

.daftar-kat {
  padding: 0;
}

.kat-row {
  display: grid;
  grid-template-columns: 64px 1fr 90px 80px 60px 16px;
  gap: 16px;
  align-items: center;
  padding: 16px 20px;
  font-size: 0.9rem;
}

.kat-row + .kat-row {
  border-top: 1px solid var(--line);
}

.kat-row:hover {
  background: var(--sunken);
}

.kat-nama {
  font-weight: 600;
}

@media (max-width: 900px) {
  .atas {
    grid-template-columns: 1fr;
  }

  .kat-row {
    grid-template-columns: 64px 1fr 16px;
  }

  .kat-row > .muted:not(.pi) {
    display: none;
  }
}
</style>
