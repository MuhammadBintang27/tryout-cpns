<script setup>
import { BISNIS, terisi } from '@/utils/bisnis'
import InfoLayout from '@/components/InfoLayout.vue'

const wa = terisi(BISNIS.whatsapp) ? `https://wa.me/${BISNIS.whatsapp.replace(/\D/g, '')}` : null
</script>

<template>
  <InfoLayout judul="Kontak" sub="Ada pertanyaan soal pembayaran, akun, atau pengembalian dana? Hubungi kami.">
    <dl>
      <template v-if="terisi(BISNIS.pemilik)"><dt>Nama usaha</dt><dd>{{ BISNIS.pemilik }}</dd></template>
      <template v-if="terisi(BISNIS.email)"><dt>Email</dt><dd><a :href="`mailto:${BISNIS.email}`">{{ BISNIS.email }}</a></dd></template>
      <template v-if="wa"><dt>WhatsApp</dt><dd><a :href="wa" target="_blank" rel="noopener">{{ BISNIS.whatsapp }}</a></dd></template>
      <template v-if="terisi(BISNIS.alamat)"><dt>Alamat</dt><dd>{{ BISNIS.alamat }}</dd></template>
      <dt>Jam layanan</dt>
      <dd>{{ BISNIS.jam }}</dd>
    </dl>
  </InfoLayout>
</template>

<style scoped>
dl {
  display: grid;
  grid-template-columns: max-content 1fr;
  gap: 10px 24px;
  margin-top: 22px;
}

dt {
  font-weight: 600;
}

dd {
  margin: 0;
}
</style>
