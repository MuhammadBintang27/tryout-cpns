<script setup>
import { computed, onMounted, ref } from 'vue'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import { del, errMsg, get, post, put } from '@/api/http'
import { auth } from '@/stores/auth'

const toast = useToast()
const confirm = useConfirm()
const users = ref(null)
const cari = ref('')
const dlg = ref(false)
const form = ref({})
const simpan = ref(false)

const daftar = computed(() => {
  const q = cari.value.toLowerCase()
  return (users.value || []).filter((u) => u.nama.toLowerCase().includes(q) || u.username.includes(q))
})
const ringkas = computed(() => ({
  total: users.value?.length ?? 0,
  aktif: users.value?.filter((u) => u.aktif).length ?? 0,
  admin: users.value?.filter((u) => u.role === 'admin').length ?? 0,
}))

async function muat() {
  try {
    users.value = await get('/admin/users')
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
}

function buka(u) {
  form.value = u ? { id: u.id, username: u.username, nama: u.nama, role: u.role, aktif: u.aktif, password: '' } : { username: '', nama: '', role: 'user', aktif: true, password: '' }
  dlg.value = true
}

// password acak yang mudah dibacakan: tanpa huruf/angka yang mirip (l, 1, O, 0)
function acak() {
  const h = 'abcdefghjkmnpqrstuvwxyz23456789'
  form.value.password = Array.from(crypto.getRandomValues(new Uint32Array(10)), (n) => h[n % h.length]).join('')
}

async function kirim() {
  simpan.value = true
  try {
    if (form.value.id) await put(`/admin/users/${form.value.id}`, form.value)
    else await post('/admin/users', form.value)
    toast.add({ severity: 'success', summary: form.value.id ? 'Pengguna diperbarui' : `Akun @${form.value.username} dibuat`, detail: form.value.password ? `Password: ${form.value.password}` : '', life: 8000 })
    dlg.value = false
    muat()
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  } finally {
    simpan.value = false
  }
}

const hapus = (u) =>
  confirm.require({
    header: `Hapus @${u.username}?`,
    message: 'Akun beserta seluruh riwayat try out dan progres belajarnya akan dihapus permanen.',
    acceptLabel: 'Hapus',
    rejectLabel: 'Batal',
    acceptProps: { severity: 'danger' },
    accept: async () => {
      try {
        await del(`/admin/users/${u.id}`)
        toast.add({ severity: 'success', summary: 'Pengguna dihapus', life: 3000 })
        muat()
      } catch (e) {
        toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
      }
    },
  })

const tgl = (t) => new Date(t).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })
onMounted(muat)
</script>

<template>
  <div class="row" style="align-items: end; margin-bottom: 20px">
    <div>
      <div class="eyebrow">Admin</div>
      <h1 style="font-size: 1.7rem; margin-top: 4px">Kelola Pengguna</h1>
      <p class="muted" style="margin: 6px 0 0">Hanya akun yang dibuat di sini yang bisa masuk dan memakai fitur try out & belajar.</p>
    </div>
    <span class="spacer" />
    <button class="btn btn-primary" @click="buka()"><i class="pi pi-user-plus" /> Tambah Pengguna</button>
  </div>

  <div class="stats3">
    <div class="card stat"><span class="icon-box"><i class="pi pi-users" /></span><div><b>{{ ringkas.total }}</b><span>Total akun</span></div></div>
    <div class="card stat"><span class="icon-box" style="--kat: #059669; --kat-bg: #ecfdf5"><i class="pi pi-check-circle" /></span><div><b>{{ ringkas.aktif }}</b><span>Akun aktif</span></div></div>
    <div class="card stat"><span class="icon-box" style="--kat: #7c3aed; --kat-bg: #f3e8ff"><i class="pi pi-shield" /></span><div><b>{{ ringkas.admin }}</b><span>Admin</span></div></div>
  </div>

  <div class="card" style="margin-top: 18px; padding: 0; overflow: hidden">
    <div class="row" style="padding: 16px 18px; border-bottom: 1px solid var(--line)">
      <b>Daftar Pengguna</b>
      <span class="spacer" />
      <IconField>
        <InputIcon class="pi pi-search" />
        <InputText v-model="cari" placeholder="Cari nama / username" aria-label="Cari pengguna" />
      </IconField>
    </div>
    <DataTable :value="daftar" :loading="!users" data-key="id" striped-rows responsive-layout="scroll">
      <template #empty><div class="muted" style="padding: 20px; text-align: center">Belum ada pengguna.</div></template>
      <Column header="Pengguna">
        <template #body="{ data }">
          <div class="row" style="flex-wrap: nowrap">
            <span class="avatar">{{ data.nama[0].toUpperCase() }}</span>
            <div>
              <b>{{ data.nama }}</b>
              <span v-if="data.id === auth.user.id" class="chip" style="margin-left: 6px; padding: 2px 8px">Kamu</span>
              <div class="muted" style="font-size: 0.82rem">@{{ data.username }}</div>
            </div>
          </div>
        </template>
      </Column>
      <Column header="Peran">
        <template #body="{ data }"><span :class="['chip', data.role === 'admin' ? 'kat' : '']" style="--kat: #7c3aed; --kat-bg: #f3e8ff">{{ data.role === 'admin' ? 'Admin' : 'Peserta' }}</span></template>
      </Column>
      <Column header="Status">
        <template #body="{ data }"><span :class="['chip', data.aktif ? 'ok' : 'bad']">{{ data.aktif ? 'Aktif' : 'Nonaktif' }}</span></template>
      </Column>
      <Column header="Try Out">
        <template #body="{ data }">{{ data.tryout }}× <span v-if="data.terbaik != null" class="muted">· terbaik {{ data.terbaik }}</span></template>
      </Column>
      <Column header="Dibuat"><template #body="{ data }"><span class="muted">{{ tgl(data.dibuat) }}</span></template></Column>
      <Column style="width: 100px; text-align: right">
        <template #body="{ data }">
          <div class="row" style="gap: 4px; flex-wrap: nowrap; justify-content: end">
            <Button icon="pi pi-pencil" text rounded severity="secondary" :aria-label="`Ubah ${data.username}`" @click="buka(data)" />
            <Button v-if="data.id !== auth.user.id" icon="pi pi-trash" text rounded severity="danger" :aria-label="`Hapus ${data.username}`" @click="hapus(data)" />
          </div>
        </template>
      </Column>
    </DataTable>
  </div>

  <Dialog v-model:visible="dlg" modal :header="form.id ? 'Ubah Pengguna' : 'Tambah Pengguna'" :style="{ width: '460px' }" :breakpoints="{ '520px': '94vw' }">
    <form class="form" @submit.prevent="kirim">
      <label>Nama lengkap<InputText v-model="form.nama" fluid maxlength="100" autofocus /></label>
      <label>
        Username
        <InputText v-model="form.username" fluid :disabled="!!form.id" placeholder="huruf kecil, angka, titik, _" @input="form.username = form.username.toLowerCase()" />
      </label>
      <label>
        {{ form.id ? 'Password baru (kosongkan bila tidak diganti)' : 'Password' }}
        <div class="row" style="flex-wrap: nowrap; gap: 8px">
          <InputText v-model="form.password" fluid autocomplete="new-password" placeholder="minimal 8 karakter" />
          <Button type="button" icon="pi pi-sync" severity="secondary" outlined aria-label="Buat password acak" title="Buat password acak" @click="acak" />
        </div>
      </label>
      <label>Peran
        <SelectButton v-model="form.role" :options="[{ v: 'user', l: 'Peserta' }, { v: 'admin', l: 'Admin' }]" option-value="v" option-label="l" :allow-empty="false" :disabled="form.id === auth.user.id" />
      </label>
      <label v-if="form.id && form.id !== auth.user.id" class="row" style="gap: 10px">
        <ToggleSwitch v-model="form.aktif" /> Akun aktif (bisa login)
      </label>
      <div class="row" style="justify-content: end; margin-top: 6px">
        <button type="button" class="btn btn-ghost" @click="dlg = false">Batal</button>
        <button class="btn btn-primary" :disabled="simpan"><i :class="simpan ? 'pi pi-spin pi-spinner' : 'pi pi-check'" /> Simpan</button>
      </div>
    </form>
  </Dialog>
</template>

<style scoped>
.stats3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

.stat {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px;
}

.stat b {
  display: block;
  font-size: 1.45rem;
  font-weight: 800;
}

.stat span:not(.icon-box) {
  font-size: 0.82rem;
  color: var(--muted);
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 11px;
  display: grid;
  place-items: center;
  font-weight: 800;
  color: #fff;
  background: linear-gradient(135deg, #2563eb, #4f46e5);
  flex-shrink: 0;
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

@media (max-width: 700px) {
  .stats3 {
    grid-template-columns: 1fr;
  }
}
</style>
