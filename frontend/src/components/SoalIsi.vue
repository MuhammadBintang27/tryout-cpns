<script setup>
import { img } from '@/api/http'

// soal/pembahasan bisa berupa teks (soal buatan) atau gambar (hasil potongan PDF)
defineProps({ teks: String, gambar: String, alt: String })
</script>

<template>
  <div v-if="teks" class="soal-frame soal-teks">{{ teks }}</div>
  <div v-else class="soal-frame"><img :src="img(gambar)" :alt="alt" class="soal-img" /></div>
</template>

<style scoped>
.soal-teks {
  background: var(--card);
  color: var(--ink);
  padding: 18px 20px;
  white-space: pre-line;
  line-height: 1.7;
  font-size: 1rem;
}
</style>
