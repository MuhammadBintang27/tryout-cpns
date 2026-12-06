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
  if (!riwayat.value.length) return null
  const t = riwayat.value.map((r) => r.total)
  return {
    jumlah: t.length,
    terbaik: Math.max(...t),
    rata: Math.round(t.reduce((a, b) => a + b) / t.length),
    lulus: riwayat.value.filter((r) => URUT.every((k) => r.lulus?.[k])).length,
  }
})
const sapaan = computed(() => {
  const j = new Date().getHours()
  return j < 11 ? 'Selamat pagi' : j < 15 ? 'Selamat siang' : j < 19 ? 'Selamat sore' : 'Selamat malam'
})

onMounted(() => {
  // angka bank soal & riwayat: gagal dimuat cukup tampil kosong
  get('/materi').then((m) => (materi.value = m)).catch(() => {})
  get('/hasil').then((h) => (riwayat.value = h)).catch(() => {})
})
</script>

<template>
  <section class="hero">
    <div class="hero-text">
      <span class="hero-eyebrow"><i class="pi pi-sparkles" /> {{ sapaan }}, {{ auth.user.nama.split(' ')[0] }}!</span>
      <h1>Latihan seperti ujian aslinya, lolos passing grade dengan percaya diri.</h1>
      <p>Simulasi CAT 110 soal dalam 100 menit, lengkap dengan penilaian otomatis dan pembahasan setiap soal.</p>
      <div class="row" style="gap: 12px; margin-top: 22px">
        <RouterLink to="/tryout" class="btn hero-btn"><i class="pi pi-play" /> {{ aktif ? 'Lanjutkan Try Out' : 'Mulai Try Out' }}</RouterLink>
        <RouterLink to="/belajar" class="btn hero-btn-outline"><i class="pi pi-book" /> Belajar per Materi</RouterLink>
      </div>
    </div>
    <div class="hero-stats">
      <div><b>{{ totalSoal ? totalSoal.toLocaleString('id-ID') : '—' }}</b><span>soal + pembahasan</span></div>
      <div><b>{{ materi ? URUT.reduce((a, k) => a + materi[k].length, 0) : '—' }}</b><span>materi</span></div>
      <div><b>110</b><span>soal per try out</span></div>
      <div><b>100'</b><span>durasi ujian</span></div>
    </div>
  </section>

  <RouterLink v-if="aktif" to="/tryout" class="card hover resume">
    <span class="icon-box" style="--kat: #d97706; --kat-bg: #fef3c7"><i class="pi pi-clock" /></span>
    <div>
      <b>Try out kamu masih berjalan</b>
      <div class="muted">{{ Object.values(aktif.jawab).filter(Boolean).length }} dari {{ aktif.soal.length }} soal sudah dijawab. Waktu tetap berjalan.</div>
    </div>
    <span class="spacer" />
    <span class="btn btn-primary">Lanjutkan <i class="pi pi-arrow-right" /></span>
  </RouterLink>

  <div v-if="statistik" class="stats">
    <div class="card stat"><span class="icon-box"><i class="pi pi-history" /></span><div><b>{{ statistik.jumlah }}</b><span>Try out selesai</span></div></div>
    <div class="card stat"><span class="icon-box" style="--kat: #d97706; --kat-bg: #fef3c7"><i class="pi pi-trophy" /></span><div><b>{{ statistik.terbaik }}</b><span>Nilai terbaik</span></div></div>
    <div class="card stat"><span class="icon-box" style="--kat: #7c3aed; --kat-bg: #f3e8ff"><i class="pi pi-chart-line" /></span><div><b>{{ statistik.rata }}</b><span>Rata-rata nilai</span></div></div>
    <div class="card stat"><span class="icon-box" style="--kat: #059669; --kat-bg: #ecfdf5"><i class="pi pi-check-circle" /></span><div><b>{{ statistik.lulus }}</b><span>Lulus passing grade</span></div></div>
  </div>

  <div class="section-title">
    <div>
      <div class="eyebrow">Komposisi SKD</div>
      <h2>Tiga tes, tiga passing grade</h2>
    </div>
  </div>
  <div class="grid-cards" style="grid-template-columns: repeat(auto-fit, minmax(280px, 1fr))">
    <RouterLink v-for="k in URUT" :key="k" :to="`/belajar?kat=${k}`" class="card hover kat-card" :style="katStyle(k)">
      <div class="row" style="align-items: start">
        <span class="icon-box"><i :class="KAT[k].icon" /></span>
        <div>
          <h3>{{ k }}</h3>
          <div class="muted" style="font-size: 0.88rem">{{ KAT[k].nama }}</div>
        </div>
      </div>
      <div class="kat-facts">
        <div><b>{{ KAT[k].jumlah }}</b><span>soal</span></div>
        <div><b>{{ KAT[k].pg }}</b><span>passing grade</span></div>
        <div><b>{{ jumlahSoal(k) ?? '—' }}</b><span>bank soal</span></div>
      </div>
      <div class="kat-link">Pelajari materi {{ k }} <i class="pi pi-arrow-right" /></div>
    </RouterLink>
  </div>

  <div class="section-title">
    <div>
      <div class="eyebrow">Progres</div>
      <h2>Riwayat Try Out</h2>
    </div>
    <span class="spacer" />
    <RouterLink v-if="riwayat.length > 5" to="/riwayat" class="btn btn-ghost" style="padding: 8px 14px">Lihat semua <i class="pi pi-arrow-right" /></RouterLink>
  </div>
  <div v-if="!riwayat.length" class="card empty">
    <span class="icon-box"><i class="pi pi-chart-line" /></span>
    <div>
      <b>Belum ada try out</b>
      <div class="muted">Selesaikan try out pertamamu untuk melihat nilai dan perkembanganmu di sini.</div>
    </div>
  </div>
  <RiwayatList v-else :items="riwayat.slice(0, 5)" :nomor-awal="riwayat.length" />
</template>

<style scoped>
.hero {
  position: relative;
  overflow: hidden;
  display: grid;
  grid-template-columns: 1.5fr 1fr;
  gap: 28px;
  align-items: center;
  padding: 40px;
  border-radius: 26px;
  color: #fff;
  background:
    radial-gradient(500px 300px at 100% 0%, rgba(255, 255, 255, 0.16), transparent 60%),
    linear-gradient(135deg, #1d4ed8 0%, #4338ca 55%, #6d28d9 100%);
  box-shadow: 0 30px 60px -30px rgba(67, 56, 202, 0.7);
}

.hero::after {
  content: '';
  position: absolute;
  right: -80px;
  bottom: -120px;
  width: 320px;
  height: 320px;
  border-radius: 50%;
  border: 50px solid rgba(255, 255, 255, 0.06);
}

.hero-eyebrow {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  padding: 6px 12px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.14);
  font-size: 0.8rem;
  font-weight: 600;
}

.hero h1 {
  font-size: clamp(1.6rem, 3vw, 2.3rem);
  line-height: 1.18;
  margin: 16px 0 12px;
  font-weight: 800;
}

.hero p {
  margin: 0;
  opacity: 0.85;
  max-width: 520px;
  line-height: 1.6;
}

.hero-btn {
  background: #fff;
  color: #3730a3;
  box-shadow: 0 10px 24px -10px rgba(0, 0, 0, 0.4);
}

.hero-btn:hover {
  transform: translateY(-1px);
}

.hero-btn-outline {
  color: #fff;
  border-color: rgba(255, 255, 255, 0.4);
  background: rgba(255, 255, 255, 0.06);
}

.hero-btn-outline:hover {
  background: rgba(255, 255, 255, 0.14);
}

.hero-stats {
  position: relative;
  z-index: 1;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.hero-stats div {
  padding: 18px;
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.16);
  backdrop-filter: blur(6px);
}

.hero-stats b {
  display: block;
  font-size: 1.6rem;
  font-weight: 800;
}

.hero-stats span {
  font-size: 0.82rem;
  opacity: 0.8;
}

.resume {
  display: flex;
  align-items: center;
  gap: 14px;
  margin-top: 18px;
  border-color: #fde68a;
  background: linear-gradient(90deg, #fffbeb, #fff);
}

.stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
  margin-top: 18px;
}

.stat {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px;
}

.stat b {
  display: block;
  font-size: 1.45rem;
  font-weight: 800;
}

.stat span:not(.icon-box) {
  font-size: 0.82rem;
  color: var(--muted);
}

.kat-card {
  position: relative;
  overflow: hidden;
}

.kat-card::before {
  content: '';
  position: absolute;
  inset: 0 0 auto;
  height: 4px;
  background: var(--kat);
}

.kat-facts {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin: 18px 0 16px;
  padding: 14px 0;
  border-top: 1px dashed var(--line);
  border-bottom: 1px dashed var(--line);
}

.kat-facts b {
  display: block;
  font-size: 1.3rem;
  font-weight: 800;
}

.kat-facts span {
  font-size: 0.75rem;
  color: var(--muted);
}

.kat-link {
  font-weight: 700;
  font-size: 0.9rem;
  color: var(--kat);
  display: flex;
  align-items: center;
  gap: 8px;
}

.empty {
  display: flex;
  align-items: center;
  gap: 16px;
}

@media (max-width: 900px) {
  .hero {
    grid-template-columns: 1fr;
    padding: 28px 22px;
  }

  .stats {
    grid-template-columns: 1fr 1fr;
  }
}
</style>
