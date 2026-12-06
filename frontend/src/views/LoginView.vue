<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errMsg } from '@/api/http'
import { login } from '@/stores/auth'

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
  <div class="login">
    <section class="promo">
      <div class="brand">
        <span class="logo"><i class="pi pi-graduation-cap" /></span>
        <span>SKD Prep</span>
      </div>
      <div>
        <h1>Satu langkah lebih dekat ke NIP impianmu.</h1>
        <p>Simulasi CAT SKD dengan hampir 1.800 soal, penilaian otomatis sesuai passing grade, dan pembahasan lengkap di setiap soal.</p>
        <ul>
          <li><i class="pi pi-stopwatch" /> Try out 110 soal · 100 menit</li>
          <li><i class="pi pi-book" /> Belajar per materi TWK, TIU, TKP</li>
          <li><i class="pi pi-chart-line" /> Riwayat nilai & progres belajar</li>
        </ul>
      </div>
      <small>© {{ new Date().getFullYear() }} SKD Prep</small>
    </section>

    <section class="form-side">
      <form class="form" @submit.prevent="masuk">
        <div class="eyebrow">Selamat datang</div>
        <h2>Masuk ke akunmu</h2>
        <p class="muted" style="margin: 0 0 8px">Akun dibuat oleh admin. Hubungi admin bila belum punya.</p>

        <label for="u">Username</label>
        <IconField>
          <InputIcon class="pi pi-user" />
          <InputText id="u" v-model="username" autocomplete="username" autofocus fluid placeholder="username" />
        </IconField>

        <label for="p">Password</label>
        <Password v-model="password" input-id="p" :feedback="false" toggle-mask fluid autocomplete="current-password" placeholder="••••••••" />

        <div v-if="pesan" class="result-box bad" role="alert" style="padding: 12px 14px; font-size: 0.9rem"><i class="pi pi-exclamation-circle" style="font-size: 1.1rem" /> {{ pesan }}</div>

        <button class="btn btn-primary" style="margin-top: 6px; padding: 14px" :disabled="proses || !username || !password">
          <i :class="proses ? 'pi pi-spin pi-spinner' : 'pi pi-sign-in'" /> Masuk
        </button>
      </form>
    </section>
  </div>
</template>

<style scoped>
.login {
  display: grid;
  grid-template-columns: 1.1fr 1fr;
  min-height: 100vh;
}

.promo {
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 44px 52px;
  color: #fff;
  background:
    radial-gradient(600px 380px at 110% -10%, rgba(255, 255, 255, 0.18), transparent 60%),
    linear-gradient(140deg, #1d4ed8 0%, #4338ca 55%, #6d28d9 100%);
}

.promo::after {
  content: '';
  position: absolute;
  right: -120px;
  bottom: -160px;
  width: 440px;
  height: 440px;
  border-radius: 50%;
  border: 70px solid rgba(255, 255, 255, 0.06);
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  font-weight: 800;
  font-size: 1.2rem;
}

.brand .logo {
  background: rgba(255, 255, 255, 0.18);
  box-shadow: none;
}

.promo h1 {
  font-size: clamp(1.8rem, 3vw, 2.6rem);
  line-height: 1.15;
  font-weight: 800;
  max-width: 520px;
}

.promo p {
  max-width: 480px;
  line-height: 1.65;
  opacity: 0.85;
  margin: 16px 0 26px;
}

.promo ul {
  list-style: none;
  padding: 0;
  margin: 0;
  display: grid;
  gap: 12px;
}

.promo li {
  display: flex;
  align-items: center;
  gap: 12px;
  font-weight: 600;
}

.promo li .pi {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  background: rgba(255, 255, 255, 0.14);
}

.promo small {
  opacity: 0.6;
}

.form-side {
  display: grid;
  place-items: center;
  padding: 32px 20px;
}

.form {
  width: 100%;
  max-width: 380px;
  display: grid;
  gap: 8px;
}

.form h2 {
  font-size: 1.8rem;
  margin: 4px 0;
}

.form label {
  margin-top: 10px;
  font-weight: 600;
  font-size: 0.88rem;
}

@media (max-width: 860px) {
  .login {
    grid-template-columns: 1fr;
  }

  .promo {
    padding: 28px 24px;
    gap: 20px;
  }

  .promo ul,
  .promo small {
    display: none;
  }

  .promo p {
    margin-bottom: 0;
  }
}
</style>
