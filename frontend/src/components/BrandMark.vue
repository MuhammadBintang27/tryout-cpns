<script setup>
import LogoPns from './LogoPns.vue'

defineProps({ slogan: { type: Boolean, default: true } })
</script>

<template>
  <span class="brand-mark">
    <LogoPns lencana class="ikon" />
    <span class="nama">
      MamahSuruh<span>CPNS</span>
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
  width: 58px;
  height: 58px;
  flex-shrink: 0;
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
