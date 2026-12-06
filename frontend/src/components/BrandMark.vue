<script setup>
import CapLulus from './CapLulus.vue'

defineProps({ slogan: { type: Boolean, default: true } })
</script>

<template>
  <span class="brand-mark">
    <CapLulus :tekstur="false" class="ikon" />
    <span class="nama">
      CPN<span>Santai</span>
      <small v-if="slogan">Kata Mamah harus CPNS</small>
    </span>
  </span>
</template>

<style scoped>
.brand-mark {
  display: inline-flex;
  align-items: center;
  gap: 10px;
}

.ikon {
  width: 50px;
  height: 50px;
  flex-shrink: 0;
  color: var(--brand-cap, var(--accent));
}

.nama {
  font: 800 1.22rem/1 var(--font);
  letter-spacing: -0.035em;
  color: var(--brand-ink, var(--ink));
}

.nama > span {
  color: var(--brand-cap, var(--accent));
}

small {
  display: block;
  margin-top: 4px;
  font: italic 500 0.74rem var(--font-display);
  letter-spacing: 0;
  white-space: nowrap;
  color: var(--brand-muted, var(--muted));
}
</style>
