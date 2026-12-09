<script setup>
import { onMounted, onUnmounted, ref } from 'vue'
import { auth } from '@/stores/auth'
import BrandMark from './BrandMark.vue'
import PublikFooter from './PublikFooter.vue'

// Kerangka halaman publik (landing, daftar, syarat, refund, kontak): satu header dan satu footer yang sama di semuanya.
const MENU = [
  ['Contoh soal', '#contoh'],
  ['Fitur', '#fitur'],
  ['Harga', '#harga'],
  ['FAQ', '#faq'],
]

// garis bawah header baru muncul setelah halaman digulir
const gulir = ref(false)
const cek = () => (gulir.value = window.scrollY > 8)
onMounted(() => (cek(), window.addEventListener('scroll', cek, { passive: true })))
onUnmounted(() => window.removeEventListener('scroll', cek))
</script>

<template>
  <div class="publik">
    <header class="top" :class="{ gulir }">
      <div class="in">
        <RouterLink to="/" class="logo" aria-label="Halaman utama"><BrandMark /></RouterLink>
        <nav class="menu" aria-label="Menu">
          <RouterLink v-for="[t, h] in MENU" :key="h" :to="{ path: '/', hash: h }">{{ t }}</RouterLink>
        </nav>
        <RouterLink v-if="auth.user" to="/beranda" class="btn btn-primary">Ke beranda <i class="pi pi-arrow-right" /></RouterLink>
        <template v-else>
          <RouterLink to="/login" class="btn btn-ghost">Masuk</RouterLink>
          <RouterLink to="/daftar" class="btn btn-primary daftar">Daftar</RouterLink>
        </template>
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
  border-bottom: 1px solid transparent;
  transition:
    border-color 0.2s,
    box-shadow 0.2s;
}

.top.gulir {
  border-bottom-color: var(--line);
  box-shadow: 0 8px 24px -20px rgba(0, 0, 0, 0.3);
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
  position: relative;
  padding: 4px 0;
  color: inherit;
  text-decoration: none;
}

.menu a::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: -2px;
  height: 1.5px;
  background: var(--accent);
  transform: scaleX(0);
  transform-origin: left;
  transition: transform 0.2s;
}

.menu a:hover {
  color: var(--accent);
}

.menu a:hover::after {
  transform: scaleX(1);
}


@media (max-width: 900px) {
  .menu {
    display: none;
  }

  .top .logo {
    margin-right: auto;
  }
}

/* di ponsel tombol Daftar header tidak muat; hero & halaman sudah punya tombol daftar besar */
@media (max-width: 480px) {
  .top .daftar {
    display: none;
  }
}
</style>
