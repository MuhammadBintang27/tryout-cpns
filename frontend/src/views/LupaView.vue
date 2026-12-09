<script setup>
import { computed, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { errMsg, post } from '@/api/http'
import PublikLayout from '@/components/PublikLayout.vue'

const router = useRouter()
const email = ref('')
const kode = ref('')
const baru = ref('')
const tahap = ref('email') // email → kode (isi kode + password baru) → selesai
const pesan = ref('')
const proses = ref(false)
const siap = computed(() => /^\d{6}$/.test(kode.value.trim()) && baru.value.length >= 8)

async function jalan(url, body, lanjut) {
  pesan.value = ''
  proses.value = true
  try {
    await post(url, body)
    tahap.value = lanjut
    if (lanjut === 'selesai') setTimeout(() => router.push('/login'), 3000)
  } catch (e) {
    pesan.value = e.response ? errMsg(e) : e.message
  } finally {
    proses.value = false
  }
}
const kirim = () => jalan('/auth/lupa', { email: email.value }, 'kode')
const ganti = () => jalan('/auth/reset', { email: email.value, kode: kode.value.trim(), baru: baru.value }, 'selesai')
</script>

<template>
  <PublikLayout>
    <main class="in utama">
      <section class="card isi">
        <form v-if="tahap === 'email'" class="form" @submit.prevent="kirim">
          <h1 class="display">Lupa password?</h1>
          <p class="muted">Masukkan email yang kamu pakai saat daftar. Kami kirim kode untuk bikin password baru.</p>
          <label for="e">Email</label>
          <InputText id="e" v-model="email" type="email" autofocus fluid size="large" autocomplete="email" />
          <div v-if="pesan" class="result-box bad" role="alert">{{ pesan }}</div>
          <button class="btn btn-primary" :disabled="proses || !email.includes('@')"><i v-if="proses" class="pi pi-spin pi-spinner" /> Kirim kode</button>
          <p class="muted kecil">Akun lama belum punya email? <RouterLink to="/kontak">Hubungi kami</RouterLink> untuk reset manual.</p>
        </form>

        <form v-else-if="tahap === 'kode'" class="form" @submit.prevent="ganti">
          <h1 class="display">Cek email kamu</h1>
          <p class="muted">Kalau <b>{{ email }}</b> terdaftar, kode 6 digit sudah dikirim (cek juga folder spam). Berlaku 10 menit.</p>
          <label for="k">Kode</label>
          <InputText id="k" v-model="kode" inputmode="numeric" maxlength="6" autofocus fluid size="large" autocomplete="one-time-code" />
          <label for="p">Password baru</label>
          <Password v-model="baru" input-id="p" :feedback="false" toggle-mask fluid autocomplete="new-password" size="large" placeholder="minimal 8 karakter" />
          <div v-if="pesan" class="result-box bad" role="alert">{{ pesan }}</div>
          <button class="btn btn-primary" :disabled="proses || !siap"><i v-if="proses" class="pi pi-spin pi-spinner" /> Simpan password baru</button>
          <button type="button" class="btn btn-text" @click="(tahap = 'email'), (pesan = '')">Ganti email / kirim ulang kode</button>
        </form>

        <div v-else class="form tengah" aria-live="polite">
          <h1 class="display">Password diganti 🎉</h1>
          <p class="muted">Silakan masuk pakai password baru. Mengarahkan ke halaman masuk…</p>
          <RouterLink to="/login" class="btn btn-primary">Masuk sekarang</RouterLink>
        </div>
      </section>
    </main>
  </PublikLayout>
</template>

<style scoped>
.utama {
  padding-top: 28px;
  padding-bottom: 32px;
}

.isi {
  max-width: 480px;
  margin: 0 auto;
  padding: 32px 34px;
}

.form {
  display: grid;
  gap: 8px;
}

.form h1 {
  margin: 0;
  font-size: 1.8rem;
  font-weight: 600;
}

.form p {
  margin: 0 0 6px;
  line-height: 1.6;
}

.form label {
  margin-top: 10px;
  font-weight: 600;
  font-size: 0.86rem;
}

.form .btn {
  margin-top: 14px;
  padding: 14px;
  justify-content: center;
  text-align: center;
  text-decoration: none;
}

.kecil {
  font-size: 0.82rem;
}

@media (max-width: 860px) {
  .isi {
    padding: 24px 20px;
  }
}
</style>
