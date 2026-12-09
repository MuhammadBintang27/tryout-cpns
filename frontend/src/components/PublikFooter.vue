<script setup>
import BrandMark from './BrandMark.vue'
import { computed } from 'vue'
import { auth } from '@/stores/auth'
import { BISNIS, terisi } from '@/utils/bisnis'

const wa = terisi(BISNIS.whatsapp) ? `https://wa.me/${BISNIS.whatsapp.replace(/\D/g, '')}` : null
const tahun = new Date().getFullYear()
const landing = computed(() => (auth.user ? '/paket' : '/')) // sama seperti header PublikLayout
</script>

<template>
  <footer class="pf">
    <div class="in kolom">
      <div class="merek">
        <BrandMark />
        <p>Latihan SKD CPNS dengan soal berpembahasan, try out ala CAT, dan nilai yang langsung keluar. Bayar sekali, tanpa langganan.</p>
      </div>

      <nav aria-label="Produk">
        <h3>Produk</h3>
        <RouterLink :to="{ path: landing, hash: '#contoh' }">Contoh soal</RouterLink>
        <RouterLink :to="{ path: landing, hash: '#fitur' }">Fitur</RouterLink>
        <RouterLink :to="{ path: landing, hash: '#harga' }">Harga</RouterLink>
        <RouterLink :to="{ path: landing, hash: '#faq' }">FAQ</RouterLink>
        <RouterLink to="/daftar">Daftar</RouterLink>
        <RouterLink to="/login">Masuk</RouterLink>
      </nav>

      <nav aria-label="Informasi">
        <h3>Informasi</h3>
        <RouterLink to="/syarat">Syarat &amp; Privasi</RouterLink>
        <RouterLink to="/refund">Pengembalian Dana</RouterLink>
        <RouterLink to="/kontak">Kontak</RouterLink>
      </nav>

      <div class="hubungi">
        <h3>Hubungi kami</h3>
        <a v-if="wa" :href="wa" target="_blank" rel="noopener"><i class="pi pi-whatsapp" /> {{ BISNIS.whatsapp }}</a>
        <a v-if="terisi(BISNIS.email)" :href="`mailto:${BISNIS.email}`"><i class="pi pi-envelope" /> {{ BISNIS.email }}</a>
        <span><i class="pi pi-clock" /> {{ BISNIS.jam }}</span>
        <span v-if="terisi(BISNIS.alamat)"><i class="pi pi-map-marker" /> {{ BISNIS.alamat }}</span>
      </div>
    </div>

    <div class="bawah">
      <div class="in baris">
        <small>© {{ tahun }} {{ BISNIS.nama }}. Seluruh hak cipta dilindungi.</small>
        <small class="aman"><i class="pi pi-lock" /> Pembayaran diproses Midtrans</small>
      </div>
      <div class="in">
        <small class="catatan">Situs ini adalah layanan latihan mandiri, bukan situs resmi BKN atau instansi pemerintah. Materi tidak menjamin kelulusan seleksi CPNS.</small>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.pf {
  margin-top: 56px;
  background: color-mix(in srgb, var(--ink) 4%, var(--bg));
  border-top: 1px solid var(--line);
}

.in {
  width: 100%;
  max-width: var(--maks, 1120px);
  margin: 0 auto;
  padding: 0 24px;
}

.kolom {
  display: grid;
  grid-template-columns: 1.5fr 1fr 1fr 1.3fr;
  gap: 32px;
  padding-top: 44px;
  padding-bottom: 36px;
}

.merek p {
  margin: 14px 0 0;
  max-width: 320px;
  font-size: 0.9rem;
  line-height: 1.65;
  color: var(--muted);
}

h3 {
  margin: 0 0 12px;
  font-size: 0.74rem;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}

nav,
.hubungi {
  display: grid;
  align-content: start;
  gap: 9px;
  font-size: 0.92rem;
}

a,
.hubungi span {
  color: var(--ink-2);
  text-decoration: none;
  line-height: 1.45;
}

a:hover {
  color: var(--accent);
}

.hubungi i {
  width: 18px;
  margin-right: 4px;
  color: var(--accent);
}

.bawah {
  border-top: 1px solid var(--line);
  padding: 16px 0 28px;
  color: var(--muted);
}

.baris {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 8px 20px;
}

.catatan {
  display: block;
  margin-top: 8px;
  max-width: 760px;
  font-size: 0.78rem;
  line-height: 1.55;
  opacity: 0.85;
}

@media (max-width: 900px) {
  .kolom {
    grid-template-columns: 1fr 1fr;
    gap: 28px 20px;
  }

  .merek {
    grid-column: 1 / -1;
  }
}

@media (max-width: 480px) {
  .kolom {
    grid-template-columns: 1fr;
  }
}
</style>
