<script setup>
import { onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { errMsg, get } from '@/api/http'
import { login, loginGoogle } from '@/stores/auth'
import GoogleTombol from '@/components/GoogleTombol.vue'
import BrandMark from '@/components/BrandMark.vue'
import LogoPns from '@/components/LogoPns.vue'
import FooterInfo from '@/components/FooterInfo.vue'

const route = useRoute()
const router = useRouter()
const username = ref('')
const password = ref('')
const pesan = ref('')
const proses = ref(false)

const googleId = ref('') // kosong = Google belum dikonfigurasi di server, tombol disembunyikan
onMounted(() => get('/paket').then((d) => (googleId.value = d.googleClientId || '')).catch(() => {}))

async function masuk(lewat = () => login(username.value, password.value)) {
  pesan.value = ''
  proses.value = true
  try {
    await lewat()
    const lanjut = String(route.query.lanjut || '')
    // hanya alamat di dalam aplikasi ini
    router.replace(lanjut.startsWith('/') && !lanjut.startsWith('//') ? lanjut : '/beranda')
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
      <RouterLink to="/" aria-label="Ke beranda" style="text-decoration: none"><BrandMark /></RouterLink>
      <div>
        <h1>Kata Mamah<br /><em>harus CPNS.</em></h1>
        <p>Ya udah, latihan dulu yang santuy. Lebih dari 2.600 soal SKD lengkap sama pembahasannya, try out ala CAT, nilai langsung keluar.</p>
        <dl>
          <div><dt>110</dt><dd>soal per try out</dd></div>
          <div><dt>100</dt><dd>menit, kayak aslinya</dd></div>
          <div><dt>3</dt><dd>TWK, TIU, TKP</dd></div>
        </dl>
      </div>
      <small>© {{ new Date().getFullYear() }} MamahSuruhCPNS</small>
      <LogoPns lencana class="panel-cap lencana" />
    </section>

    <section class="split-isi">
      <form class="form" @submit.prevent="masuk()">
        <h2 class="display">Masuk dulu, yuk</h2>
        <p class="muted" style="margin: 0 0 10px">Masuk untuk lanjut latihan soal.</p>

        <template v-if="googleId">
          <GoogleTombol :client-id="googleId" @credential="(c) => masuk(() => loginGoogle(c))" />
          <div class="atau"><span>atau pakai email</span></div>
        </template>

        <label for="u">Email</label>
        <!-- type text, bukan email: akun lama, admin, dan agen tanpa email tetap masuk pakai username di kolom ini -->
        <InputText id="u" v-model="username" autocomplete="username" inputmode="email" autofocus fluid size="large" />

        <label for="p">Password</label>
        <Password v-model="password" input-id="p" :feedback="false" toggle-mask fluid autocomplete="current-password" size="large" />

        <RouterLink to="/lupa" class="muted" style="font-size: 0.86rem">Lupa password?</RouterLink>

        <div v-if="pesan" class="result-box bad" role="alert" style="padding: 10px 14px; font-size: 0.9rem">{{ pesan }}</div>

        <button class="btn btn-primary" style="margin-top: 14px; padding: 14px; font-size: 1rem" :disabled="proses || !username || !password">
          <i v-if="proses" class="pi pi-spin pi-spinner" /> Gas masuk
        </button>

        <p class="ajak">Belum punya akun? <RouterLink to="/daftar">Daftar sekarang <i class="pi pi-arrow-right" /></RouterLink></p>
      </form>
      <FooterInfo class="foot" />
    </section>
  </div>
</template>

<style scoped>
.atau {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 18px 0 2px;
  font-size: 0.86rem;
  color: var(--muted);
}

.atau::before,
.atau::after {
  content: '';
  flex: 1;
  height: 1px;
  background: var(--line);
}

.ajak {
  margin: 22px 0 0;
  text-align: center;
  font-size: 0.92rem;
  color: var(--muted);
}

.ajak a {
  font-weight: 700;
  color: var(--accent);
  text-decoration: underline;
  text-decoration-color: transparent;
  text-underline-offset: 4px;
  transition: text-decoration-color 0.15s;
}

.ajak a:hover {
  text-decoration-color: currentColor;
}

.ajak i {
  font-size: 0.75rem;
  margin-left: 2px;
  transition: transform 0.15s;
}

.ajak a:hover i {
  transform: translateX(3px);
}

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
.foot {
  width: 100%;
  max-width: 380px;
}

.panel-gelap .panel-cap.lencana {
  width: 190px;
  right: 28px;
  bottom: 24px;
  opacity: 1;
}

@media (max-width: 900px) {
  .panel-gelap .panel-cap.lencana {
    width: 120px;
    right: 16px;
    bottom: 16px;
  }
}
</style>
