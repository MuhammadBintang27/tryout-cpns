<script setup>
import { onMounted, ref } from 'vue'
import { useToast } from 'primevue/usetoast'
import { errMsg, get } from '@/api/http'
import RiwayatList from '@/components/RiwayatList.vue'

const toast = useToast()
const riwayat = ref(null)
onMounted(async () => {
  try {
    riwayat.value = await get('/hasil')
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
})
</script>

<template>
  <div class="page-head">
    <div class="eyebrow">Progres</div>
    <h1>Riwayat nilai</h1>
    <p>Semua try out yang sudah kamu selesaikan. Nilai merah berarti belum mencapai passing grade.</p>
  </div>
  <Skeleton v-if="!riwayat" height="240px" border-radius="10px" />
  <div v-else-if="!riwayat.length" class="card row" style="flex-wrap: nowrap">
    <div>
      <b>Belum ada try out</b>
      <div class="muted">Selesaikan try out pertamamu untuk melihat nilai di sini.</div>
    </div>
    <span class="spacer" />
    <RouterLink to="/tryout" class="btn btn-primary">Mulai try out</RouterLink>
  </div>
  <RiwayatList v-else :items="riwayat" :nomor-awal="riwayat.length" />
</template>
