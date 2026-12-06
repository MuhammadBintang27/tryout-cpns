<script setup>
import { computed } from 'vue'

const props = defineProps({ value: Number, max: Number, warna: { type: String, default: 'var(--accent)' }, size: { type: Number, default: 120 } })
const R = 52
const keliling = 2 * Math.PI * R
const offset = computed(() => keliling * (1 - Math.min(1, Math.max(0, props.value / props.max))))
</script>

<template>
  <div class="ring" :style="{ width: size + 'px', height: size + 'px' }">
    <svg viewBox="0 0 120 120" aria-hidden="true">
      <circle cx="60" cy="60" :r="R" fill="none" style="stroke: var(--sunken)" stroke-width="8" />
      <circle
        cx="60"
        cy="60"
        :r="R"
        fill="none"
        
        stroke-width="8"
        stroke-linecap="butt"
        :stroke-dasharray="keliling"
        :stroke-dashoffset="offset"
        transform="rotate(-90 60 60)"
        :style="{ stroke: warna, transition: 'stroke-dashoffset 0.8s ease' }"
      />
    </svg>
    <div class="ring-isi"><slot /></div>
  </div>
</template>

<style scoped>
.ring {
  position: relative;
  flex-shrink: 0;
}

.ring svg {
  width: 100%;
  height: 100%;
}

.ring-isi {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  line-height: 1.1;
}
</style>
