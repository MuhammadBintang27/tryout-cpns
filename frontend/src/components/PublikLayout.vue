<script setup>
import BrandMark from './BrandMark.vue'
import PublikFooter from './PublikFooter.vue'

// Kerangka halaman publik (landing, daftar, syarat, refund, kontak): satu header dan satu footer yang sama di semuanya.
const MENU = [
  ['Contoh soal', '#contoh'],
  ['Fitur', '#fitur'],
  ['Harga', '#harga'],
  ['FAQ', '#faq'],
]
</script>

<template>
  <div class="publik">
    <header class="top">
      <div class="in">
        <RouterLink to="/paket" class="logo" aria-label="Beranda"><BrandMark /></RouterLink>
        <nav class="menu" aria-label="Menu">
          <RouterLink v-for="[t, h] in MENU" :key="h" :to="{ path: '/paket', hash: h }">{{ t }}</RouterLink>
        </nav>
        <RouterLink to="/login" class="btn btn-ghost">Masuk</RouterLink>
        <RouterLink to="/daftar" class="btn btn-primary">Daftar</RouterLink>
      </div>
    </header>

    <slot />

    <PublikFooter />
  </div>
</template>

<style scoped>
.publik {
  --maks: 1120px;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg);
}

.publik > :slotted(*) {
  flex: 1 0 auto;
}

.in {
  width: 100%;
  max-width: var(--maks);
  margin: 0 auto;
  padding: 0 24px;
}

.top {
  position: sticky;
  top: 0;
  z-index: 20;
  background: color-mix(in srgb, var(--bg) 88%, transparent);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--line);
}

.top .in {
  display: flex;
  align-items: center;
  gap: 10px;
  height: 72px;
}

.menu {
  display: flex;
  gap: 22px;
  margin: 0 auto;
  font-weight: 600;
  font-size: 0.9rem;
  color: var(--ink-2);
}

.menu a {
  color: inherit;
  text-decoration: none;
}

.menu a:hover {
  color: var(--accent);
}


@media (max-width: 900px) {
  .menu {
    display: none;
  }

  .top .logo {
    margin-right: auto;
  }
}
</style>
