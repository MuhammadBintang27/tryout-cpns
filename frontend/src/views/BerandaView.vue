<script setup>
import { computed, onMounted, ref } from 'vue'
import { get } from '@/api/http'
import { load } from '@/api/storage'
import { auth } from '@/stores/auth'
import { KAT, URUT, katStyle } from '@/utils/kategori'
import RiwayatList from '@/components/RiwayatList.vue'
import CapLulus from '@/components/CapLulus.vue'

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
// nilai terbaik per kategori dari semua try out, dibandingkan dengan passing grade
const kesiapan = computed(() =>
  URUT.map((k) => {
    const n = riwayat.value.length ? Math.max(...riwayat.value.map((r) => r.nilai?.[k] || 0)) : null
    return { k, n, persen: ((n || 0) / KAT[k].maks) * 100, pg: (KAT[k].pg / KAT[k].maks) * 100, lulus: n >= KAT[k].pg }
  }),
)
const tanggal = new Date().toLocaleDateString('id-ID', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })

onMounted(() => {
  // angka bank soal & riwayat: gagal dimuat cukup tampil kosong
  get('/materi').then((m) => (materi.value = m)).catch(() => {})
  get('/hasil').then((h) => (riwayat.value = h)).catch(() => {})
})
</script>

<template>
  <section class="card hero">
    <div class="hero-isi">
      <div class="eyebrow">{{ tanggal }}</div>
      <h1>Halo, {{ auth.user.nama.split(' ')[0] }}.<br /><em>Kata Mamah harus CPNS</em>, jadi yuk nyicil latihan.</h1>
      <p v-if="aktif" class="muted">
        Try out kamu masih jalan: {{ Object.values(aktif.jawab).filter(Boolean).length }} dari {{ aktif.soal.length }} soal sudah dijawab, dan waktunya terus berjalan.
      </p>
      <p v-else class="muted">110 soal, 100 menit, dinilai pakai passing grade asli. Atau pemanasan dulu lewat mode belajar.</p>
      <div class="row" style="gap: 10px; margin-top: 22px">
        <RouterLink to="/tryout" class="btn btn-primary">{{ aktif ? 'Lanjutkan try out' : 'Mulai try out' }} <i class="pi pi-arrow-right" /></RouterLink>
        <RouterLink to="/belajar" class="btn btn-ghost">Belajar dulu</RouterLink>
      </div>
    </div>
    <CapLulus class="hero-cap" />
  </section>

  <div class="dua">
    <div class="card">
      <div class="row" style="margin-bottom: 18px">
        <h2 style="font-size: 1.05rem">Kesiapan kamu</h2>
        <span class="spacer" />
        <span class="muted" style="font-size: 0.8rem">nilai terbaik vs passing grade</span>
      </div>
      <div v-for="x in kesiapan" :key="x.k" class="siap" :style="katStyle(x.k)">
        <span class="kat-label" style="margin: 0">{{ x.k }}</span>
        <div class="siap-bar">
          <i :style="{ width: x.persen + '%' }" />
          <span class="pg" :style="{ left: x.pg + '%' }" :title="`Passing grade ${KAT[x.k].pg}`" />
        </div>
        <b :class="['angka', x.n == null ? 'muted' : x.lulus ? 'ok' : 'kurang']">{{ x.n ?? '–' }}</b>
        <span class="muted angka maks">/ {{ KAT[x.k].maks }}</span>
      </div>
      <p class="muted catatan">
        {{ riwayat.length ? 'Garis tegak = passing grade. Hijau artinya sudah tembus.' : 'Belum ada data. Kerjain try out pertama biar kelihatan posisimu.' }}
      </p>
    </div>

    <div class="card stats">
      <div v-for="s in statistik" :key="s.label">
        <b class="display">{{ s.nilai }}</b>
        <span>{{ s.label }}</span>
      </div>
    </div>
  </div>

  <div class="section-title">
    <h2>Materi belajar</h2>
    <span class="spacer" />
    <span class="muted" style="font-size: 0.85rem">{{ totalSoal ? totalSoal.toLocaleString('id-ID') + ' soal plus pembahasan' : '' }}</span>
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
  <div v-if="!riwayat.length" class="card muted">Belum ada try out yang selesai. Nilai dan perkembanganmu bakal muncul di sini.</div>
  <RiwayatList v-else :items="riwayat.slice(0, 5)" :nomor-awal="riwayat.length" />
</template>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  padding: 36px 40px;
}

.hero-isi {
  position: relative;
  z-index: 1;
  max-width: 640px;
}

.hero h1 {
  font-size: clamp(1.8rem, 3vw, 2.5rem);
  line-height: 1.12;
  margin-top: 10px;
}

.hero h1 em {
  color: var(--accent);
}

.hero p {
  margin: 14px 0 0;
  max-width: 520px;
  line-height: 1.6;
}

.hero-cap {
  position: absolute;
  right: -30px;
  top: 50%;
  width: 270px;
  transform: translateY(-50%);
  color: var(--accent);
  opacity: 0.9;
}

.dua {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 16px;
  margin-top: 16px;
}

.siap {
  display: grid;
  grid-template-columns: 56px 1fr 40px 38px;
  gap: 12px;
  align-items: center;
  padding: 9px 0;
}

.siap-bar {
  position: relative;
  height: 10px;
  border-radius: 5px;
  background: var(--sunken);
}

.siap-bar i {
  display: block;
  height: 100%;
  border-radius: 5px;
  background: var(--kat);
  transition: width 0.6s ease;
}

.pg {
  position: absolute;
  top: -5px;
  bottom: -5px;
  width: 2px;
  background: var(--ink);
}

.siap b {
  text-align: right;
  font-size: 1.05rem;
}

.siap .ok {
  color: var(--ok);
}

.siap .kurang {
  color: var(--bad);
}

.maks {
  font-size: 0.78rem;
}

.catatan {
  margin: 12px 0 0;
  font-size: 0.8rem;
}

.stats {
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 0;
}

.stats > div {
  padding: 20px 22px;
  display: flex;
  flex-direction: column;
  justify-content: end;
  gap: 2px;
}

.stats > div:nth-child(odd) {
  border-right: 1px solid var(--line);
}

.stats > div:nth-child(-n + 2) {
  border-bottom: 1px solid var(--line);
}

.stats b {
  font-size: 2.1rem;
  line-height: 1.1;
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
  .dua {
    grid-template-columns: 1fr;
  }

  .hero {
    padding: 26px 22px 120px;
  }

  .hero-cap {
    top: auto;
    bottom: -70px;
    right: -30px;
    width: 190px;
    transform: none;
  }

  .kat-row {
    grid-template-columns: 64px 1fr 16px;
  }

  .kat-row > .muted:not(.pi) {
    display: none;
  }
}
</style>
