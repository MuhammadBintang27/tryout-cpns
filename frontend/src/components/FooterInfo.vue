<script setup>
import { BISNIS } from '@/utils/bisnis'
</script>

<template>
  <footer class="info-foot">
    <nav aria-label="Informasi">
      <RouterLink to="/paket">Produk</RouterLink>
      <RouterLink to="/syarat">Syarat & Privasi</RouterLink>
      <RouterLink to="/refund">Pengembalian Dana</RouterLink>
      <RouterLink to="/kontak">Kontak</RouterLink>
    </nav>
    <small>© {{ new Date().getFullYear() }} {{ BISNIS.nama }}</small>
  </footer>
</template>

<style scoped>
.info-foot {
  margin-top: 28px;
  padding-top: 16px;
  border-top: 1px solid var(--line);
  display: grid;
  gap: 6px;
  font-size: 0.84rem;
  color: var(--muted);
}

nav {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 16px;
}

a {
  color: inherit;
  text-decoration: underline;
  text-underline-offset: 3px;
}
</style>
