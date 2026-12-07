<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { errMsg, get, img } from '@/api/http'
import { KAT, URUT, katStyle } from '@/utils/kategori'
import OpsiJawaban from '@/components/OpsiJawaban.vue'
import ScoreRing from '@/components/ScoreRing.vue'
import CapLulus from '@/components/CapLulus.vue'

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
  <div v-if="gagal" class="card">Hasil tidak ditemukan. <RouterLink to="/" style="color: var(--accent)">Kembali ke beranda</RouterLink></div>
  <Skeleton v-else-if="!r" height="300px" border-radius="10px" />
  <template v-else>
    <section class="card hasil-total">
      <div class="hasil-teks">
        <div class="eyebrow">Hasil try out{{ r.paket != null ? (r.paket ? ` paket ${r.paket}` : ' acak') : '' }} · {{ new Date(r.tanggal).toLocaleString('id-ID', { dateStyle: 'long', timeStyle: 'short' }) }}</div>
        <h1>{{ lulus ? 'Mamah bangga!' : 'Belum tembus, santai dulu.' }}</h1>
        <p class="muted">
          {{ lulus ? 'Semua kategori sudah lewat passing grade. Pertahankan, jangan kendor latihannya.' : 'Ada kategori yang belum lewat passing grade (yang merah di bawah). Cek pembahasannya, terus gas lagi.' }}
        </p>
        <div class="total">
          <b class="display">{{ r.hasil.total }}</b>
          <span class="muted">/ 550<br />total nilai</span>
        </div>
      </div>
      <CapLulus :teks="lulus ? 'LULUS' : 'BELUM'" :class="['cap-hasil', { belum: !lulus }]" />
    </section>

    <div class="grid-cards" style="grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); margin-top: 16px">
      <div v-for="k in URUT" :key="k" class="card skor-card" :style="katStyle(k)">
        <ScoreRing :value="r.hasil.nilai[k] || 0" :max="KAT[k].maks" warna="var(--kat)" :size="96">
          <b class="angka" style="font-size: 1.5rem">{{ r.hasil.nilai[k] || 0 }}</b>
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
      <h2>Pembahasan soal</h2>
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
          <span class="chip kat">{{ d.kategori }}</span>
          <b>Soal {{ idx + 1 }}</b>
          <span class="spacer" />
          <span v-if="d.kategori === 'TKP'" :class="['chip', d.nilai === 5 ? 'ok' : '']">Skor {{ d.nilai }}</span>
          <span v-else :class="['chip', d.nilai ? 'ok' : 'bad']">{{ d.nilai ? 'Benar +5' : d.jawab ? 'Salah' : 'Tidak dijawab' }}</span>
        </div>
        <div class="soal-frame"><img :src="img(d.q)" :alt="`Soal nomor ${idx + 1}`" class="soal-img" /></div>
        <div style="margin-top: 18px"><OpsiJawaban :model-value="d.jawab" :kunci="d.kunci" :skor="d.skor" tampil /></div>
        <div class="label-kecil" style="margin-top: 26px">Pembahasan</div>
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
          <span><i style="background: var(--ok)" /> Benar / skor ≥ 4</span>
          <span><i style="background: var(--bad)" /> Salah</span>
          <span><i /> Kosong</span>
        </div>
        <RouterLink to="/tryout" class="btn btn-primary" style="width: 100%; margin-top: 18px">Try out lagi</RouterLink>
      </aside>
    </div>
  </template>
</template>

<style scoped>
.hasil-total {
  position: relative;
  display: flex;
  align-items: center;
  gap: 24px;
  padding: 34px 40px;
  overflow: hidden;
}

.hasil-teks {
  flex: 1;
  min-width: 0;
}

.hasil-total h1 {
  font-size: clamp(2rem, 3.4vw, 2.8rem);
  margin-top: 10px;
}

.hasil-total p {
  margin: 10px 0 0;
  max-width: 500px;
  line-height: 1.6;
}

.total {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 22px;
}

.total b {
  font-size: 3.6rem;
  line-height: 1;
}

.total span {
  font-size: 0.82rem;
  line-height: 1.35;
}

/* cap "dihentak" ke kertas saat halaman dibuka */
.cap-hasil {
  width: 230px;
  flex-shrink: 0;
  color: var(--accent);
  animation: hentak 0.45s cubic-bezier(0.2, 1.6, 0.4, 1) 0.25s both;
}

.cap-hasil.belum {
  color: var(--muted);
}

@keyframes hentak {
  from {
    opacity: 0;
    transform: scale(1.8) rotate(8deg);
  }
}

@media (prefers-reduced-motion: reduce) {
  .cap-hasil {
    animation: none;
  }
}

.skor-card {
  display: flex;
  align-items: center;
  gap: 18px;
}

@media (max-width: 700px) {
  .hasil-total {
    flex-direction: column-reverse;
    align-items: start;
    padding: 24px 22px;
  }

  .cap-hasil {
    width: 150px;
  }
}
</style>
