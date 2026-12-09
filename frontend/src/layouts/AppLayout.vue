<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useToast } from 'primevue/usetoast'
import { errMsg, put } from '@/api/http'
import { load, save } from '@/api/storage'
import { auth, logout } from '@/stores/auth'
import { KAT, URUT } from '@/utils/kategori'
import BrandMark from '@/components/BrandMark.vue'

const route = useRoute()
const router = useRouter()
const toast = useToast()
const drawer = ref(false)
// sidebar diciutkan jadi kolom ikon (desktop saja), pilihan disimpan di perangkat
const ciut = ref(load('sidebar:ciut', false))
watch(ciut, (v) => save('sidebar:ciut', v))
const dlgPass = ref(false)
const pass = ref({ lama: '', baru: '', ulang: '' })
const simpan = ref(false)

const MENU = computed(() => [
  { judul: 'Utama', items: [
    { label: 'Beranda', icon: 'pi pi-home', to: '/beranda', exact: true },
    { label: 'Try Out', icon: 'pi pi-stopwatch', to: '/tryout' },
    { label: 'Riwayat Nilai', icon: 'pi pi-chart-line', to: '/riwayat' },
  ] },
  { judul: 'Belajar', items: URUT.map((k) => ({ label: k, sub: KAT[k].nama, warna: KAT[k].warna, to: `/belajar?kat=${k}`, kat: k })) },
  { judul: 'Akun', items: [
    { label: 'Tampilan', icon: 'pi pi-palette', to: '/tampilan' },
    { label: 'Halaman Utama', icon: 'pi pi-globe', to: '/', exact: true },
    ...(auth.user?.role === 'agen' ? [{ label: 'Dashboard Agen', icon: 'pi pi-wallet', to: '/agen' }] : []),
  ] },
  ...(auth.user?.role === 'admin'
    ? [{ judul: 'Admin', items: [
        { label: 'Laporan', icon: 'pi pi-chart-bar', to: '/admin/laporan' },
        { label: 'Pesanan', icon: 'pi pi-shopping-cart', to: '/admin/pesanan' },
        { label: 'Agen', icon: 'pi pi-briefcase', to: '/admin/agen' },
        { label: 'Pencairan', icon: 'pi pi-wallet', to: '/admin/pencairan' },
        { label: 'Kelola Pengguna', icon: 'pi pi-users', to: '/admin/pengguna' },
      ] }]
    : []),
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
    <aside :class="['sidebar', { buka: drawer, ciut }]">
      <div class="brand-row">
        <RouterLink to="/beranda" class="brand"><BrandMark /></RouterLink>
        <button
          class="icon-btn toggle"
          :title="ciut ? 'Lebarkan sidebar' : 'Ciutkan sidebar'"
          :aria-label="ciut ? 'Lebarkan sidebar' : 'Ciutkan sidebar'"
          :aria-expanded="!ciut"
          @click="ciut = !ciut"
        >
          <i :class="ciut ? 'pi pi-angle-double-right' : 'pi pi-angle-double-left'" />
        </button>
      </div>

      <nav>
        <div v-for="g in MENU" :key="g.judul" class="grup">
          <div class="grup-judul">{{ g.judul }}</div>
          <RouterLink v-for="it in g.items" :key="it.to" :to="it.to" :class="['nav-item', { on: aktif(it) }]" :title="ciut ? it.label : null">
            <span class="nav-icon">
              <i v-if="it.icon" :class="it.icon" />
              <span v-else class="titik" :style="{ background: it.warna }" />
              <span v-if="it.kat" class="kode">{{ it.label }}</span>
            </span>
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
          <span>{{ auth.user?.role === 'admin' ? 'Admin' : 'Peserta' }} · {{ auth.user?.email || '@' + auth.user?.username }}</span>
        </div>
        <button class="icon-btn" title="Ganti password" aria-label="Ganti password" @click="dlgPass = true"><i class="pi pi-key" /></button>
        <button class="icon-btn" title="Keluar" aria-label="Keluar" @click="keluar"><i class="pi pi-sign-out" /></button>
      </div>
    </aside>
    <div v-if="drawer" class="scrim" @click="drawer = false" />

    <div class="main">
      <header class="mobile-bar">
        <button class="icon-btn" aria-label="Buka menu" @click="drawer = true"><i class="pi pi-bars" /></button>
        <RouterLink to="/beranda" class="brand"><BrandMark :slogan="false" /></RouterLink>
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

/* sidebar selalu gelap (juga di mode terang) supaya identitasnya kuat */
.sidebar {
  --side-ink: #ebe8e1;
  --side-muted: #8f8b82;
  --side-hover: rgba(255, 255, 255, 0.06);
  --side-aksen: var(--panel-aksen);
  --cap-pita: var(--panel);
  --brand-ink: var(--side-ink);
  --brand-cap: var(--side-aksen);
  --brand-muted: var(--side-muted);
  position: sticky;
  top: 0;
  height: 100vh;
  width: 260px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  padding: 24px 14px 14px;
  background: var(--panel);
  color: var(--side-ink);
  border-right: 1px solid rgba(255, 255, 255, 0.06);
  overflow-y: auto;
  overflow-x: hidden;
  scrollbar-width: thin;
  scrollbar-color: rgba(255, 255, 255, 0.18) transparent;
}

.brand-row {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 0 0 30px 8px;
}

.brand {
  display: flex;
  flex: 1;
  min-width: 0;
  overflow: hidden;
}

.toggle {
  flex-shrink: 0;
}

.kode {
  display: none;
}

nav {
  flex: 1;
}

.grup + .grup {
  margin-top: 24px;
}

.grup-judul {
  padding: 0 10px 8px;
  font-size: 0.66rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--side-muted);
}

.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 11px;
  padding: 8px 10px;
  border-radius: 7px;
  font-weight: 500;
  font-size: 0.9rem;
  color: #c9c5bc;
}

.nav-item:hover {
  background: var(--side-hover);
  color: #fff;
}

.nav-item.on {
  background: rgba(255, 255, 255, 0.09);
  color: #fff;
  font-weight: 650;
}

.nav-item.on::before {
  content: '';
  position: absolute;
  left: -14px;
  top: 8px;
  bottom: 8px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--side-aksen);
}

.nav-item.on .nav-icon {
  color: var(--side-aksen);
}

.nav-icon {
  width: 20px;
  display: grid;
  place-items: center;
  font-size: 0.95rem;
  flex-shrink: 0;
}

.titik {
  width: 8px;
  height: 8px;
  border-radius: 2px;
  filter: brightness(1.35);
}

.nav-text small {
  display: block;
  font-size: 0.72rem;
  font-weight: 400;
  color: var(--side-muted);
}

.profil {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-top: 18px;
  padding: 14px 8px 0;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.avatar {
  width: 34px;
  height: 34px;
  border-radius: 50%;
  display: grid;
  place-items: center;
  font-weight: 700;
  font-size: 0.85rem;
  color: var(--panel);
  background: var(--side-aksen);
  flex-shrink: 0;
}

.profil-text {
  flex: 1;
  min-width: 0;
}

.profil-text b {
  display: block;
  font-size: 0.86rem;
  font-weight: 600;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.profil-text span {
  display: block;
  font-size: 0.72rem;
  color: var(--side-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.icon-btn {
  width: 30px;
  height: 30px;
  border-radius: 7px;
  border: 0;
  background: transparent;
  color: var(--side-muted);
  cursor: pointer;
  display: grid;
  place-items: center;
  flex-shrink: 0;
}

.icon-btn:hover {
  background: var(--side-hover);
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
  background: rgba(0, 0, 0, 0.35);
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

/* mode ciut: hanya ikon, label muncul sebagai tooltip */
@media (min-width: 961px) {
  .sidebar {
    transition: width 0.18s ease;
  }

  .sidebar.ciut {
    width: 76px;
  }

  .ciut .brand-row {
    flex-direction: column;
    gap: 14px;
    padding: 0 0 22px;
  }

  .ciut .brand {
    justify-content: center;
  }

  .ciut .brand :deep(.nama),
  .ciut .nav-text,
  .ciut .profil-text,
  .ciut .titik {
    display: none;
  }

  .ciut .grup-judul {
    height: 1px;
    padding: 0;
    margin: 0 12px 10px;
    overflow: hidden;
    background: rgba(255, 255, 255, 0.08);
  }

  .ciut .nav-item {
    justify-content: center;
    padding: 10px 0;
  }

  .ciut .nav-icon {
    width: auto;
    font-size: 1.05rem;
  }

  .ciut .kode {
    display: block;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.04em;
  }

  .ciut .profil {
    flex-direction: column;
    padding: 14px 0 0;
  }
}

@media (max-width: 960px) {
  .toggle {
    display: none;
  }

  .sidebar {
    position: fixed;
    z-index: 50;
    left: 0;
    transform: translateX(-100%);
    transition: transform 0.2s ease;
  }

  .sidebar.buka {
    transform: none;
  }

  .mobile-bar {
    position: sticky;
    top: 0;
    z-index: 30;
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 14px;
    background: var(--card);
    border-bottom: 1px solid var(--line);
  }

  .mobile-bar .brand {
    padding: 0;
  }

  .mobile-bar .icon-btn {
    color: var(--ink);
  }

  .mobile-bar .icon-btn:hover {
    background: var(--sunken);
    color: var(--ink);
  }
}
</style>
