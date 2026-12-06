<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { errMsg, get, img } from '@/api/http'
import { KAT, URUT, katStyle } from '@/utils/kategori'
import OpsiJawaban from '@/components/OpsiJawaban.vue'
import ScoreRing from '@/components/ScoreRing.vue'

const route = useRoute()
const toast = useToast()
const r = ref(null)
const gagal = ref(false)
const idx = ref(0)
const filter = ref('semua')

const d = computed(() => r.value?.hasil.detail[idx.value])
const lulus = computed(() => r.value && URUT.every((k) => r.value.hasil.lulus[k]))
const benarDetail = (x) => (x.kategori === 'TKP' ? x.nilai >= 4 : x.nilai > 0)
const tampil = (x) => filter.value === 'semua' || (filter.value === 'salah' ? x.jawab && !benarDetail(x) : !x.jawab)
const kelas = (x, i) => [x.jawab ? (benarDetail(x) ? 'benar' : 'salah') : '', { aktif: i === idx.value }]
const jumlah = (f) => r.value?.hasil.detail.filter((x) => (f === 'salah' ? x.jawab && !benarDetail(x) : !x.jawab)).length

onMounted(async () => {
  try {
    r.value = await get(`/hasil/${route.params.id}`)
  } catch (e) {
    gagal.value = true
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
})
</script>

<template>
  <div v-if="gagal" class="card">Hasil tidak ditemukan. <RouterLink to="/" style="color: var(--primary)">Kembali ke beranda</RouterLink></div>
  <Skeleton v-else-if="!r" height="300px" border-radius="18px" />
  <template v-else>
    <section :class="['hasil-hero', lulus ? 'lulus' : 'gagal']">
      <ScoreRing :value="r.hasil.total" :max="550" warna="#fff" :size="150" class="hero-ring">
        <b style="font-size: 2.4rem; font-weight: 800">{{ r.hasil.total }}</b>
        <span style="opacity: 0.8; font-size: 0.85rem">dari 550</span>
      </ScoreRing>
      <div>
        <span class="hero-badge"><i :class="lulus ? 'pi pi-verified' : 'pi pi-exclamation-circle'" /> {{ lulus ? 'Lulus Passing Grade' : 'Belum Lulus Passing Grade' }}</span>
        <h1>{{ lulus ? 'Selamat, kamu memenuhi semua passing grade!' : 'Terus berlatih, kamu pasti bisa!' }}</h1>
        <p>{{ new Date(r.tanggal).toLocaleString('id-ID', { dateStyle: 'full', timeStyle: 'short' }) }}</p>
      </div>
    </section>

    <div class="grid-cards" style="grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); margin-top: 18px">
      <div v-for="k in URUT" :key="k" class="card skor-card" :style="katStyle(k)">
        <ScoreRing :value="r.hasil.nilai[k] || 0" :max="KAT[k].maks" :warna="KAT[k].warna" :size="96">
          <b style="font-size: 1.5rem; font-weight: 800">{{ r.hasil.nilai[k] || 0 }}</b>
          <span class="muted" style="font-size: 0.7rem">/ {{ KAT[k].maks }}</span>
        </ScoreRing>
        <div>
          <div class="row" style="gap: 8px">
            <h3>{{ k }}</h3>
            <span :class="['chip', r.hasil.lulus[k] ? 'ok' : 'bad']">{{ r.hasil.lulus[k] ? 'Lulus' : 'Belum' }}</span>
          </div>
          <div class="muted" style="font-size: 0.85rem; margin-top: 4px">Passing grade {{ r.passingGrade[k] }}</div>
          <div v-if="k !== 'TKP'" class="muted" style="font-size: 0.85rem">{{ r.hasil.benar[k] || 0 }} benar dari {{ KAT[k].jumlah }}</div>
          <div v-else class="muted" style="font-size: 0.85rem">Rata-rata skor {{ ((r.hasil.nilai.TKP || 0) / KAT.TKP.jumlah).toFixed(1) }}</div>
        </div>
      </div>
    </div>

    <div class="section-title">
      <div>
        <div class="eyebrow">Evaluasi</div>
        <h2>Pembahasan Soal</h2>
      </div>
      <span class="spacer" />
      <SelectButton
        v-model="filter"
        :options="[{ v: 'semua', l: 'Semua' }, { v: 'salah', l: `Salah (${jumlah('salah')})` }, { v: 'kosong', l: `Kosong (${jumlah('kosong')})` }]"
        option-value="v"
        option-label="l"
        :allow-empty="false"
      />
    </div>

    <div class="layout-soal" :style="katStyle(d.kategori)">
      <div class="card">
        <div class="row" style="margin-bottom: 14px">
          <span class="chip kat"><i :class="KAT[d.kategori].icon" /> {{ d.kategori }}</span>
          <b>Soal {{ idx + 1 }}</b>
          <span class="spacer" />
          <span v-if="d.kategori === 'TKP'" :class="['chip', d.nilai === 5 ? 'ok' : '']">Skor {{ d.nilai }}</span>
          <span v-else :class="['chip', d.nilai ? 'ok' : 'bad']">{{ d.nilai ? 'Benar +5' : d.jawab ? 'Salah' : 'Tidak dijawab' }}</span>
        </div>
        <div class="soal-frame"><img :src="img(d.q)" :alt="`Soal nomor ${idx + 1}`" class="soal-img" /></div>
        <div style="margin-top: 18px"><OpsiJawaban :model-value="d.jawab" :kunci="d.kunci" :skor="d.skor" tampil /></div>
        <h3 style="margin: 24px 0 12px"><i class="pi pi-lightbulb" style="color: var(--warn)" /> Pembahasan</h3>
        <div class="soal-frame"><img :src="img(d.p)" :alt="`Pembahasan soal nomor ${idx + 1}`" class="soal-img" /></div>
        <div class="row" style="margin-top: 20px">
          <button class="btn btn-ghost" :disabled="idx === 0" @click="idx--"><i class="pi pi-arrow-left" /> Sebelumnya</button>
          <span class="spacer" />
          <button class="btn btn-ghost" :disabled="idx === r.hasil.detail.length - 1" @click="idx++">Berikutnya <i class="pi pi-arrow-right" /></button>
        </div>
      </div>
      <aside class="card side">
        <div v-for="k in URUT" :key="k" :style="katStyle(k)">
          <div class="kat-label">{{ k }}</div>
          <div class="nomor-grid">
            <template v-for="(x, i) in r.hasil.detail" :key="x.id">
              <button v-if="x.kategori === k && tampil(x)" :class="kelas(x, i)" @click="idx = i">{{ i + 1 }}</button>
            </template>
          </div>
        </div>
        <div class="legend">
          <span><i style="background: #22c55e" /> Benar / skor ≥ 4</span>
          <span><i style="background: #ef4444" /> Salah</span>
          <span><i /> Kosong</span>
        </div>
        <RouterLink to="/tryout" class="btn btn-primary" style="width: 100%; margin-top: 18px"><i class="pi pi-refresh" /> Try Out Lagi</RouterLink>
      </aside>
    </div>
  </template>
</template>

<style scoped>
.hasil-hero {
  display: flex;
  align-items: center;
  gap: 32px;
  padding: 34px 40px;
  border-radius: 26px;
  color: #fff;
  flex-wrap: wrap;
}

.hasil-hero.lulus {
  background: linear-gradient(135deg, #059669, #0d9488 55%, #0284c7);
  box-shadow: 0 30px 60px -30px rgba(5, 150, 105, 0.7);
}

.hasil-hero.gagal {
  background: linear-gradient(135deg, #1d4ed8, #4338ca 55%, #6d28d9);
  box-shadow: 0 30px 60px -30px rgba(67, 56, 202, 0.7);
}

.hero-ring :deep(circle:first-child) {
  stroke: rgba(255, 255, 255, 0.2);
}

.hero-badge {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  padding: 6px 12px;
  border-radius: 99px;
  background: rgba(255, 255, 255, 0.16);
  font-size: 0.82rem;
  font-weight: 700;
}

.hasil-hero h1 {
  font-size: clamp(1.4rem, 2.6vw, 2rem);
  margin: 14px 0 6px;
}

.hasil-hero p {
  margin: 0;
  opacity: 0.8;
}

.skor-card {
  display: flex;
  align-items: center;
  gap: 18px;
}

@media (max-width: 600px) {
  .hasil-hero {
    padding: 26px 22px;
    justify-content: center;
    text-align: center;
  }
}
</style>
