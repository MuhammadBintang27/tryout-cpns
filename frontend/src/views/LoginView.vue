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
      <div class="brand"><span class="logo">S</span> SKD Prep</div>
      <div>
        <h1>Latihan SKD yang terasa seperti ujian sebenarnya.</h1>
        <p>Simulasi CAT dengan hampir 1.800 soal, penilaian sesuai passing grade, dan pembahasan di setiap soal.</p>
        <dl>
          <div><dt>110</dt><dd>soal per try out</dd></div>
          <div><dt>100</dt><dd>menit pengerjaan</dd></div>
          <div><dt>3</dt><dd>kategori: TWK, TIU, TKP</dd></div>
        </dl>
      </div>
      <small>© {{ new Date().getFullYear() }} SKD Prep</small>
    </section>

    <section class="form-side">
      <form class="form" @submit.prevent="masuk">
        <h2>Masuk</h2>
        <p class="muted" style="margin: 0 0 8px">Akun dibuat oleh admin. Hubungi admin bila belum punya.</p>

        <label for="u">Username</label>
        <InputText id="u" v-model="username" autocomplete="username" autofocus fluid />

        <label for="p">Password</label>
        <Password v-model="password" input-id="p" :feedback="false" toggle-mask fluid autocomplete="current-password" />

        <div v-if="pesan" class="result-box bad" role="alert" style="padding: 10px 14px; font-size: 0.9rem">{{ pesan }}</div>

        <button class="btn btn-primary" style="margin-top: 10px; padding: 13px" :disabled="proses || !username || !password">
          <i v-if="proses" class="pi pi-spin pi-spinner" /> Masuk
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
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 44px 52px;
  background: var(--sunken);
  border-right: 1px solid var(--line);
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  font-size: 1.05rem;
}

.logo {
  width: 30px;
  height: 30px;
  border-radius: 7px;
  display: grid;
  place-items: center;
  background: var(--accent);
  color: var(--accent-ink);
  font-weight: 800;
}

.promo h1 {
  font-size: clamp(1.8rem, 3vw, 2.5rem);
  line-height: 1.15;
  max-width: 520px;
}

.promo p {
  max-width: 470px;
  line-height: 1.65;
  color: var(--muted);
  margin: 16px 0 32px;
}

dl {
  display: flex;
  gap: 40px;
  margin: 0;
  padding-top: 24px;
  border-top: 1px solid var(--line-2);
  max-width: 520px;
}

dt {
  font-size: 1.8rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}

dd {
  margin: 2px 0 0;
  font-size: 0.85rem;
  color: var(--muted);
}

.promo small {
  color: var(--muted);
}

.form-side {
  display: grid;
  place-items: center;
  padding: 32px 20px;
}

.form {
  width: 100%;
  max-width: 360px;
  display: grid;
  gap: 8px;
}

.form h2 {
  font-size: 1.7rem;
  margin-bottom: 4px;
}

.form label {
  margin-top: 10px;
  font-weight: 600;
  font-size: 0.86rem;
}

@media (max-width: 860px) {
  .login {
    grid-template-columns: 1fr;
  }

  .promo {
    padding: 28px 24px;
    gap: 20px;
    border-right: 0;
    border-bottom: 1px solid var(--line);
  }

  dl,
  .promo small {
    display: none;
  }

  .promo p {
    margin-bottom: 0;
  }
}
</style>
