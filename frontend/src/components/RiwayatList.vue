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
        <b>Try Out #{{ nomorAwal - i }}</b>
        <span class="muted">{{ fmt(r.tanggal) }}</span>
      </div>
      <div class="riwayat-nilai">
        <span v-for="k in URUT" :key="k" class="chip kat" :style="katStyle(k)">
          {{ k }} {{ r.nilai?.[k] || 0 }}
          <i :class="r.lulus?.[k] ? 'pi pi-check' : 'pi pi-times'" style="font-size: 0.7rem" />
        </span>
      </div>
      <div class="riwayat-total">
        <b>{{ r.total }}</b>
        <span :class="['chip', lulus(r) ? 'ok' : 'bad']">{{ lulus(r) ? 'Lulus PG' : 'Belum lulus' }}</span>
      </div>
      <i class="pi pi-chevron-right muted" />
    </RouterLink>
  </div>
</template>

<style scoped>
.riwayat {
  padding: 6px;
}

.riwayat-row {
  display: grid;
  grid-template-columns: 1.1fr 2fr auto 20px;
  gap: 16px;
  align-items: center;
  padding: 14px 16px;
  border-radius: 14px;
  transition: background 0.12s;
}

.riwayat-row + .riwayat-row {
  border-top: 1px solid #f0f2f7;
}

.riwayat-row:hover {
  background: #f7f9fe;
}

.riwayat-tgl b {
  display: block;
}

.riwayat-tgl span {
  font-size: 0.82rem;
}

.riwayat-nilai {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.riwayat-total {
  display: flex;
  align-items: center;
  gap: 12px;
}

.riwayat-total b {
  font-size: 1.35rem;
  font-weight: 800;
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
