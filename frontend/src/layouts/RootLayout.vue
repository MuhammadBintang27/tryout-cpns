<script setup>
import { defineAsyncComponent } from 'vue'
import { auth } from '@/stores/auth'
// landing diimpor langsung supaya sudah ada saat router menggulir ke /#harga dan sejenisnya
import PaketView from '@/views/PaketView.vue'

// "/" dipakai dua-duanya: tamu melihat landing, pengguna yang sudah masuk melihat aplikasi (beranda dan halaman anaknya)
const AppLayout = defineAsyncComponent(() => import('./AppLayout.vue'))
</script>

<template>
  <AppLayout v-if="auth.user" />
  <PaketView v-else />
</template>
