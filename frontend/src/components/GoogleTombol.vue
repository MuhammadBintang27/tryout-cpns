<script setup>
import { onMounted, ref } from 'vue'

// Tombol resmi "Masuk dengan Google" (Google Identity Services). Mengirim token ID lewat event; server yang memverifikasi.
const props = defineProps({ clientId: { type: String, required: true }, teks: { type: String, default: 'signin_with' } })
const emit = defineEmits(['credential', 'gagal'])
const el = ref(null)

function muat() {
  return new Promise((ok, no) => {
    if (window.google?.accounts) return ok()
    const s = document.createElement('script')
    s.src = 'https://accounts.google.com/gsi/client'
    s.async = true
    s.onload = ok
    s.onerror = no
    document.head.appendChild(s)
  })
}

onMounted(async () => {
  try {
    await muat()
    window.google.accounts.id.initialize({ client_id: props.clientId, callback: (r) => emit('credential', r.credential) })
    // selebar kolom form; Google membatasi lebar tombol 200–400px
    window.google.accounts.id.renderButton(el.value, { theme: 'outline', size: 'large', text: props.teks, width: Math.min(400, Math.max(200, el.value.offsetWidth)), locale: 'id' })
  } catch {
    emit('gagal') // diblokir ekstensi/jaringan: halaman tetap bisa dipakai tanpa Google
  }
})
</script>

<template>
  <div ref="el" class="google-tombol" />
</template>

<style scoped>
.google-tombol {
  display: flex;
  justify-content: center;
  min-height: 44px;
}
</style>
