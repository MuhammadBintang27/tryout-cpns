<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errMsg } from '@/api/http'
import { login } from '@/stores/auth'
import BrandMark from '@/components/BrandMark.vue'
import CapLulus from '@/components/CapLulus.vue'

const route = useRoute()
const router = useRouter()
const username = ref('')
const password = ref('')
const pesan = ref('')
const proses = ref(false)

async function masuk() {
  pesan.value = ''
  proses.value = true
  try {
    await login(username.value, password.value)
    const lanjut = String(route.query.lanjut || '')
    // hanya alamat di dalam aplikasi ini
    router.replace(lanjut.startsWith('/') && !lanjut.startsWith('//') ? lanjut : '/')
  } catch (e) {
    pesan.value = errMsg(e)
  } finally {
    proses.value = false
  }
}
</script>

<template>
  <div class="split">
    <section class="panel-gelap">
      <BrandMark />
      <div>
        <h1>Kata Mamah<br /><em>harus CPNS.</em></h1>
        <p>Ya udah, latihan dulu yang santuy. Hampir 1.800 soal SKD lengkap sama pembahasannya, try out ala CAT, nilai langsung keluar.</p>
        <dl>
          <div><dt>110</dt><dd>soal per try out</dd></div>
          <div><dt>100</dt><dd>menit, kayak aslinya</dd></div>
          <div><dt>3</dt><dd>TWK, TIU, TKP</dd></div>
        </dl>
      </div>
      <small>© {{ new Date().getFullYear() }} CPNSantai</small>
      <CapLulus class="panel-cap" />
    </section>

    <section class="split-isi">
      <form class="form" @submit.prevent="masuk">
        <h2 class="display">Masuk dulu, yuk</h2>
        <p class="muted" style="margin: 0 0 10px">Akunnya dibikinin admin. Belum punya? Colek admin-nya.</p>

        <label for="u">Username</label>
        <InputText id="u" v-model="username" autocomplete="username" autofocus fluid size="large" />

        <label for="p">Password</label>
        <Password v-model="password" input-id="p" :feedback="false" toggle-mask fluid autocomplete="current-password" size="large" />

        <div v-if="pesan" class="result-box bad" role="alert" style="padding: 10px 14px; font-size: 0.9rem">{{ pesan }}</div>

        <button class="btn btn-primary" style="margin-top: 14px; padding: 14px; font-size: 1rem" :disabled="proses || !username || !password">
          <i v-if="proses" class="pi pi-spin pi-spinner" /> Gas masuk
        </button>
      </form>
    </section>
  </div>
</template>

<style scoped>
dl {
  display: flex;
  gap: 40px;
  margin: 36px 0 0;
  padding-top: 24px;
  border-top: 1px solid rgba(255, 255, 255, 0.12);
  max-width: 460px;
}

dt {
  font: 600 2rem var(--font-display);
}

dd {
  margin: 2px 0 0;
  font-size: 0.84rem;
  color: #8f8b82;
}

small {
  color: #8f8b82;
}

.form {
  width: 100%;
  max-width: 380px;
  display: grid;
  gap: 8px;
}

.form h2 {
  font-size: 2rem;
  font-weight: 600;
}

.form label {
  margin-top: 10px;
  font-weight: 600;
  font-size: 0.86rem;
}

@media (max-width: 900px) {
  dl,
  small {
    display: none;
  }
}
</style>
