<script setup>
import { URUT, katStyle } from '@/utils/kategori'

defineProps({ items: Array, nomorAwal: Number })
const lulus = (r) => URUT.every((k) => r.lulus?.[k])
const fmt = (t) => new Date(t).toLocaleString('id-ID', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' })
</script>

<template>
  <div class="card riwayat">
    <RouterLink v-for="(r, i) in items" :key="r.id" :to="`/hasil/${r.id}`" class="riwayat-row">
      <div class="riwayat-tgl">
        <b>Try Out #{{ nomorAwal - i }} <span v-if="r.paket != null" class="muted" style="font-weight: 500">· {{ r.paket ? `Paket ${r.paket}` : 'Acak' }}</span></b>
        <span class="muted">{{ fmt(r.tanggal) }}</span>
      </div>
      <div class="riwayat-nilai">
        <span v-for="k in URUT" :key="k" class="nilai-kat" :style="katStyle(k)">
          <span class="kat-label" style="margin: 0">{{ k }}</span>
          <b :class="['angka', r.lulus?.[k] ? '' : 'kurang']">{{ r.nilai?.[k] || 0 }}</b>
        </span>
      </div>
      <div class="riwayat-total">
        <b class="angka">{{ r.total }}</b>
        <span :class="['chip', lulus(r) ? 'ok' : 'bad']">{{ lulus(r) ? 'Lulus PG' : 'Belum lulus' }}</span>
      </div>
      <i class="pi pi-chevron-right muted" />
    </RouterLink>
  </div>
</template>

<style scoped>
.riwayat {
  padding: 0;
}

.riwayat-row {
  display: grid;
  grid-template-columns: 1.1fr 2fr auto 20px;
  gap: 16px;
  align-items: center;
  padding: 14px 20px;
}

.riwayat-row + .riwayat-row {
  border-top: 1px solid var(--line);
}

.riwayat-row:hover {
  background: var(--sunken);
}

.riwayat-tgl b {
  display: block;
}

.riwayat-tgl span {
  font-size: 0.82rem;
}

.riwayat-nilai {
  display: flex;
  gap: 22px;
  flex-wrap: wrap;
}

.nilai-kat {
  display: flex;
  align-items: center;
  gap: 8px;
}

.nilai-kat .kurang {
  color: var(--bad);
}

.riwayat-total {
  display: flex;
  align-items: center;
  gap: 12px;
}

.riwayat-total b {
  font-size: 1.25rem;
  font-weight: 700;
}

@media (max-width: 900px) {
  .riwayat-row {
    grid-template-columns: 1fr auto;
  }

  .riwayat-nilai {
    grid-column: 1 / -1;
    order: 3;
  }

  .riwayat-row > .pi-chevron-right {
    display: none;
  }
}
</style>
