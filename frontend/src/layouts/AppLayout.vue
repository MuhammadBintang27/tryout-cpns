<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { errMsg, put } from '@/api/http'
import { auth, logout } from '@/stores/auth'
import { KAT, URUT } from '@/utils/kategori'

const route = useRoute()
const router = useRouter()
const toast = useToast()
const drawer = ref(false)
const dlgPass = ref(false)
const pass = ref({ lama: '', baru: '', ulang: '' })
const simpan = ref(false)

const MENU = computed(() => [
  { judul: 'Utama', items: [
    { label: 'Beranda', icon: 'pi pi-home', to: '/', exact: true },
    { label: 'Try Out', icon: 'pi pi-stopwatch', to: '/tryout' },
    { label: 'Riwayat Nilai', icon: 'pi pi-chart-line', to: '/riwayat' },
  ] },
  { judul: 'Belajar', items: URUT.map((k) => ({ label: k, sub: KAT[k].nama, icon: KAT[k].icon, warna: KAT[k].warna, to: `/belajar?kat=${k}`, kat: k })) },
  ...(auth.user?.role === 'admin' ? [{ judul: 'Admin', items: [{ label: 'Kelola Pengguna', icon: 'pi pi-users', to: '/admin/pengguna' }] }] : []),
])

const aktif = (it) => {
  if (it.kat) return route.path.startsWith('/belajar') && (route.query.kat || sessionKat.value) === it.kat
  return it.exact ? route.path === it.to : route.path.startsWith(it.to)
}
// materi yang sedang dibuka menandai kategorinya di sidebar
const sessionKat = computed(() => URUT.find((k) => route.params.id?.startsWith(k.toLowerCase())))
const inisial = computed(() => (auth.user?.nama || '?').trim()[0].toUpperCase())

watch(() => route.fullPath, () => (drawer.value = false))

async function keluar() {
  await logout()
  router.push('/login')
}

async function gantiPassword() {
  if (pass.value.baru !== pass.value.ulang) return toast.add({ severity: 'warn', summary: 'Konfirmasi password tidak sama', life: 3000 })
  simpan.value = true
  try {
    await put('/auth/password', { lama: pass.value.lama, baru: pass.value.baru })
    toast.add({ severity: 'success', summary: 'Password berhasil diganti', life: 3000 })
    dlgPass.value = false
    pass.value = { lama: '', baru: '', ulang: '' }
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  } finally {
    simpan.value = false
  }
}
</script>

<template>
  <div class="shell">
    <aside :class="['sidebar', { buka: drawer }]">
      <RouterLink to="/" class="brand">
        <span class="logo"><i class="pi pi-graduation-cap" /></span>
        <span>SKD Prep<small>Try Out & Bank Soal CPNS</small></span>
      </RouterLink>

      <nav>
        <div v-for="g in MENU" :key="g.judul" class="grup">
          <div class="grup-judul">{{ g.judul }}</div>
          <RouterLink v-for="it in g.items" :key="it.to" :to="it.to" :class="['nav-item', { on: aktif(it) }]">
            <span class="nav-icon" :style="it.warna ? { color: it.warna, background: aktif(it) ? '#fff' : it.warna + '14' } : {}"><i :class="it.icon" /></span>
            <span class="nav-text">
              {{ it.label }}
              <small v-if="it.sub">{{ it.sub }}</small>
            </span>
          </RouterLink>
        </div>
      </nav>

      <div class="profil">
        <span class="avatar">{{ inisial }}</span>
        <div class="profil-text">
          <b>{{ auth.user?.nama }}</b>
          <span>{{ auth.user?.role === 'admin' ? 'Admin' : 'Peserta' }} · @{{ auth.user?.username }}</span>
        </div>
        <button class="icon-btn" title="Ganti password" aria-label="Ganti password" @click="dlgPass = true"><i class="pi pi-key" /></button>
        <button class="icon-btn" title="Keluar" aria-label="Keluar" @click="keluar"><i class="pi pi-sign-out" /></button>
      </div>
    </aside>
    <div v-if="drawer" class="scrim" @click="drawer = false" />

    <div class="main">
      <header class="mobile-bar">
        <button class="icon-btn" aria-label="Buka menu" @click="drawer = true"><i class="pi pi-bars" /></button>
        <RouterLink to="/" class="brand"><span class="logo" style="width: 30px; height: 30px; border-radius: 9px"><i class="pi pi-graduation-cap" /></span> SKD Prep</RouterLink>
      </header>
      <main class="wrap">
        <RouterView :key="route.path" />
      </main>
    </div>

    <Dialog v-model:visible="dlgPass" modal header="Ganti Password" :style="{ width: '400px' }" :breakpoints="{ '480px': '94vw' }">
      <form class="form" @submit.prevent="gantiPassword">
        <label>Password lama<Password v-model="pass.lama" :feedback="false" toggle-mask fluid input-id="lama" autocomplete="current-password" /></label>
        <label>Password baru<Password v-model="pass.baru" :feedback="false" toggle-mask fluid autocomplete="new-password" /></label>
        <label>Ulangi password baru<Password v-model="pass.ulang" :feedback="false" toggle-mask fluid autocomplete="new-password" /></label>
        <small class="muted">Minimal 8 karakter.</small>
        <button class="btn btn-primary" :disabled="simpan || !pass.lama || pass.baru.length < 8">Simpan</button>
      </form>
    </Dialog>
  </div>
</template>

<style scoped>
.shell {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  width: 268px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  padding: 20px 14px 14px;
  background: #0f172a;
  color: #cbd5e1;
  overflow-y: auto;
}

.brand {
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 2px 8px 22px;
  font-weight: 800;
  font-size: 1.05rem;
  color: #fff;
}

.brand small {
  display: block;
  font-weight: 500;
  font-size: 0.72rem;
  color: #94a3b8;
}

nav {
  flex: 1;
}

.grup + .grup {
  margin-top: 18px;
}

.grup-judul {
  padding: 0 10px 8px;
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #64748b;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 9px 10px;
  border-radius: 12px;
  font-weight: 600;
  font-size: 0.92rem;
  transition: 0.15s;
}

.nav-item + .nav-item {
  margin-top: 2px;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.06);
  color: #fff;
}

.nav-item.on {
  background: linear-gradient(135deg, #2563eb, #4f46e5);
  color: #fff;
  box-shadow: 0 8px 20px -10px rgba(79, 70, 229, 0.9);
}

.nav-icon {
  width: 32px;
  height: 32px;
  border-radius: 10px;
  display: grid;
  place-items: center;
  background: rgba(255, 255, 255, 0.06);
  flex-shrink: 0;
}

.nav-item.on .nav-icon {
  background: rgba(255, 255, 255, 0.18);
}

.nav-text small {
  display: block;
  font-size: 0.72rem;
  font-weight: 500;
  color: #94a3b8;
}

.nav-item.on .nav-text small {
  color: #dbeafe;
}

.profil {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 18px;
  padding: 12px;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.05);
  border: 1px solid rgba(255, 255, 255, 0.07);
}

.avatar {
  width: 38px;
  height: 38px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  font-weight: 800;
  color: #fff;
  background: linear-gradient(135deg, #f59e0b, #ef4444);
  flex-shrink: 0;
}

.profil-text {
  flex: 1;
  min-width: 0;
}

.profil-text b {
  display: block;
  color: #fff;
  font-size: 0.88rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.profil-text span {
  display: block;
  font-size: 0.72rem;
  color: #94a3b8;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.profil .icon-btn {
  width: 30px;
  flex-shrink: 0;
}

.icon-btn {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: 0;
  background: transparent;
  color: inherit;
  cursor: pointer;
  display: grid;
  place-items: center;
}

.icon-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
}

.main {
  flex: 1;
  min-width: 0;
}

.mobile-bar {
  display: none;
}

.scrim {
  position: fixed;
  inset: 0;
  z-index: 40;
  background: rgba(15, 23, 42, 0.5);
}

.form {
  display: grid;
  gap: 14px;
}

.form label {
  display: grid;
  gap: 6px;
  font-weight: 600;
  font-size: 0.88rem;
}

@media (max-width: 960px) {
  .sidebar {
    position: fixed;
    z-index: 50;
    left: 0;
    transform: translateX(-100%);
    transition: transform 0.22s ease;
  }

  .sidebar.buka {
    transform: none;
    box-shadow: 20px 0 50px rgba(0, 0, 0, 0.3);
  }

  .mobile-bar {
    position: sticky;
    top: 0;
    z-index: 30;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 14px;
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--line);
  }

  .mobile-bar .brand {
    padding: 0;
    color: var(--ink);
    font-size: 1rem;
  }

  .mobile-bar .icon-btn {
    color: var(--ink);
  }

  .mobile-bar .icon-btn:hover {
    background: #f1f4fa;
    color: var(--ink);
  }
}
</style>
