<script setup>
import { computed, ref, watch } from 'vue'
import { MODE, WARNA, temaSekarang, terapkanTema } from '@/utils/tema'

const t = ref(temaSekarang())
const kustom = computed(() => !WARNA.some((w) => w.hex === t.value.warna))
// ColorPicker PrimeVue memakai hex tanpa '#'
const pilihan = computed({
  get: () => t.value.warna.slice(1),
  set: (v) => (t.value.warna = '#' + v),
})

watch(t, (v) => terapkanTema(v), { deep: true })
</script>

<template>
  <div class="page-head">
    <div class="eyebrow">Akun</div>
    <h1>Tampilan</h1>
    <p>Atur warna aksen dan mode terang/gelap sesuai selera. Pengaturan disimpan di perangkat ini.</p>
  </div>

  <div class="layout">
    <div class="card">
      <h3>Mode</h3>
      <p class="muted desc">Otomatis mengikuti pengaturan sistem perangkatmu.</p>
      <SelectButton v-model="t.mode" :options="MODE" option-label="label" option-value="value" :allow-empty="false" />

      <h3 style="margin-top: 30px">Warna aksen</h3>
      <p class="muted desc">Dipakai untuk tombol utama, menu aktif, dan jawaban yang dipilih.</p>
      <div class="swatches">
        <button
          v-for="w in WARNA"
          :key="w.id"
          :class="['swatch', { on: t.warna === w.hex }]"
          :aria-pressed="t.warna === w.hex"
          @click="t.warna = w.hex"
        >
          <span :style="{ background: w.hex }"><i v-if="t.warna === w.hex" class="pi pi-check" /></span>
          {{ w.label }}
        </button>
        <label :class="['swatch', { on: kustom }]">
          <ColorPicker v-model="pilihan" format="hex" />
          Kustom
        </label>
      </div>
    </div>

    <div class="card preview">
      <div class="label-kecil" style="margin-top: 0">Pratinjau</div>
      <div class="row">
        <span class="eyebrow">Try Out SKD</span>
        <span class="spacer" />
        <span class="chip aksen">Ragu-ragu 2</span>
      </div>
      <h3 style="margin: 6px 0 14px">Soal 12 dari 110</h3>
      <div class="opsi">
        <button>A</button>
        <button class="pilih">B</button>
        <button>C</button>
        <button>D</button>
        <button>E</button>
      </div>
      <div class="bar" style="margin: 20px 0"><i style="width: 62%" /></div>
      <div class="row">
        <button class="btn btn-ghost">Sebelumnya</button>
        <span class="spacer" />
        <button class="btn btn-primary">Berikutnya</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.layout {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 16px;
  align-items: start;
}

.desc {
  margin: 4px 0 14px;
  font-size: 0.88rem;
}

.swatches {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(118px, 1fr));
  gap: 8px;
}

.swatch {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--line);
  background: var(--card);
  color: var(--ink);
  font: 500 0.88rem var(--font);
  cursor: pointer;
  text-align: left;
}

.swatch:hover {
  border-color: var(--line-2);
}

.swatch.on {
  border-color: var(--ink);
}

.swatch > span {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  display: grid;
  place-items: center;
  color: #fff;
  font-size: 0.7rem;
  flex-shrink: 0;
  box-shadow: inset 0 0 0 1px var(--line-2);
}

.swatch :deep(.p-colorpicker-preview) {
  width: 22px;
  height: 22px;
  border-radius: 6px;
}

@media (max-width: 860px) {
  .layout {
    grid-template-columns: 1fr;
  }
}
</style>
