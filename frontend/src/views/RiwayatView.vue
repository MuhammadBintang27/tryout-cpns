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
  <div class="eyebrow">Progres</div>
  <h1 style="font-size: 1.7rem; margin: 4px 0 20px">Riwayat Nilai Try Out</h1>
  <Skeleton v-if="!riwayat" height="240px" border-radius="18px" />
  <div v-else-if="!riwayat.length" class="card row" style="gap: 16px; flex-wrap: nowrap">
    <span class="icon-box"><i class="pi pi-chart-line" /></span>
    <div>
      <b>Belum ada try out</b>
      <div class="muted">Selesaikan try out pertamamu untuk melihat nilai di sini.</div>
    </div>
    <span class="spacer" />
    <RouterLink to="/tryout" class="btn btn-primary">Mulai Try Out</RouterLink>
  </div>
  <RiwayatList v-else :items="riwayat" :nomor-awal="riwayat.length" />
</template>
