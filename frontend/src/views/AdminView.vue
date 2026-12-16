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
  return (users.value || []).filter((u) => u.nama.toLowerCase().includes(q) || u.username.includes(q) || u.email?.includes(q))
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
  const baru = { kode: '', komisi_tipe: 'persen', komisi_nilai: null }
  form.value = u ? { id: u.id, username: u.username, email: u.email || '', nama: u.nama, role: u.role, aktif: u.aktif, password: '', awalAgen: u.role === 'agen', ...baru } : { username: '', email: '', nama: '', role: 'user', aktif: true, password: '', referal: '', ...baru }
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
    // peserta: username dibuat server dari email, jadi tidak dikirim
    const f = form.value.role === 'user' && !form.value.id ? { ...form.value, username: '' } : form.value
    if (form.value.id) await put(`/admin/users/${form.value.id}`, f)
    else await post('/admin/users', { ...f, referal: f.role === 'user' ? f.referal : '' })
    toast.add({ severity: 'success', summary: form.value.id ? 'Pengguna diperbarui' : `Akun ${form.value.email || '@' + form.value.username} dibuat`, detail: form.value.password ? `Password: ${form.value.password}` : '', life: 8000 })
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
  <div class="row page-head" style="align-items: end">
    <div>
      <div class="eyebrow">Admin</div>
      <h1>Kelola pengguna</h1>
      <p>Hanya akun yang dibuat di sini yang bisa masuk dan memakai fitur try out & belajar.</p>
    </div>
    <span class="spacer" />
    <button class="btn btn-primary" @click="buka()">Tambah pengguna</button>
  </div>

  <div class="card stats3">
    <div><b class="angka">{{ ringkas.total }}</b><span>Total akun</span></div>
    <div><b class="angka">{{ ringkas.aktif }}</b><span>Akun aktif</span></div>
    <div><b class="angka">{{ ringkas.admin }}</b><span>Admin</span></div>
  </div>

  <div class="card" style="margin-top: 18px; padding: 0; overflow: hidden">
    <div class="row" style="padding: 16px 18px; border-bottom: 1px solid var(--line)">
      <b>Daftar pengguna</b>
      <span class="spacer" />
      <IconField>
        <InputIcon class="pi pi-search" />
        <InputText v-model="cari" placeholder="Cari nama / email / username" aria-label="Cari pengguna" />
      </IconField>
    </div>
    <DataTable :value="daftar" :loading="!users" data-key="id" striped-rows responsive-layout="scroll" paginator :rows="15" :rows-per-page-options="[15, 30, 50]">
      <template #empty><div class="muted" style="padding: 20px; text-align: center">Belum ada pengguna.</div></template>
      <Column header="Pengguna">
        <template #body="{ data }">
          <div class="row" style="flex-wrap: nowrap">
            <span class="avatar">{{ data.nama[0].toUpperCase() }}</span>
            <div>
              <b>{{ data.nama }}</b>
              <span v-if="data.id === auth.user.id" class="chip" style="margin-left: 6px; padding: 2px 8px">Kamu</span>
              <div class="muted" style="font-size: 0.82rem">{{ data.email || '@' + data.username }}</div>
            </div>
          </div>
        </template>
      </Column>
      <Column header="Peran">
        <template #body="{ data }"><span :class="['chip', data.role === 'admin' ? 'aksen' : '']">{{ { admin: 'Admin', agen: 'Agen' }[data.role] || 'Peserta' }}</span></template>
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

  <Dialog v-model:visible="dlg" modal :header="form.id ? 'Ubah pengguna' : 'Tambah pengguna'" :style="{ width: '460px' }" :breakpoints="{ '520px': '94vw' }">
    <form class="form" @submit.prevent="kirim">
      <label>Nama lengkap<InputText v-model="form.nama" fluid maxlength="100" autofocus /></label>
      <label>
        Email <span class="muted" style="font-weight: 400">{{ form.role === 'user' ? '(dipakai untuk masuk)' : '(opsional)' }}</span>
        <InputText v-model="form.email" type="email" fluid maxlength="190" placeholder="nama@email.com" @input="form.email = form.email.toLowerCase()" />
      </label>
      <!-- peserta baru tidak perlu username: dibuat otomatis dari email -->
      <label v-if="form.id || form.role !== 'user'">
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
        <SelectButton v-model="form.role" :options="form.id ? [{ v: 'user', l: 'Peserta' }, { v: 'agen', l: 'Agen' }, { v: 'admin', l: 'Admin' }] : [{ v: 'user', l: 'Peserta' }, { v: 'admin', l: 'Admin' }]" option-value="v" option-label="l" :allow-empty="false" :disabled="form.id === auth.user.id" />
      </label>
      <label v-if="!form.id && form.role === 'user'">
        Kode referal agen <span class="muted" style="font-weight: 400">(opsional, pendaftar via WA)</span>
        <InputText v-model="form.referal" fluid maxlength="12" placeholder="kosongkan bila tanpa referal" @input="form.referal = form.referal.toUpperCase()" />
        <small v-if="form.referal" class="muted" style="font-weight: 400">Dicatat sebagai pembayaran manual dengan harga setelah diskon referal, dan komisi agen otomatis masuk.</small>
      </label>
      <template v-if="form.role === 'agen' && !form.awalAgen">
        <p class="muted" style="margin: 0; font-size: 0.86rem">Akun ini tetap bisa belajar seperti biasa, dan riwayatnya tidak hilang. Tambahannya: kode referal dan komisi untuk menjual.</p>
        <label>Kode referal<InputText v-model="form.kode" fluid maxlength="12" placeholder="4-12 huruf/angka" @input="form.kode = form.kode.toUpperCase()" /></label>
        <label>Jenis komisi
          <SelectButton v-model="form.komisi_tipe" :options="[{ v: 'persen', l: 'Persen' }, { v: 'nominal', l: 'Nominal (Rp)' }]" option-value="v" option-label="l" :allow-empty="false" />
        </label>
        <label>{{ form.komisi_tipe === 'persen' ? 'Persen dari pemasukan bersih (setelah biaya gateway)' : 'Rupiah per pendaftar' }}
          <InputNumber v-model="form.komisi_nilai" fluid :min-fraction-digits="0" :max-fraction-digits="form.komisi_tipe === 'persen' ? 2 : 0" :suffix="form.komisi_tipe === 'persen' ? ' %' : ''" :prefix="form.komisi_tipe === 'nominal' ? 'Rp ' : ''" />
        </label>
      </template>
      <p v-else-if="form.role === 'agen'" class="muted" style="margin: 0; font-size: 0.86rem">Kode dan komisi agen diatur di menu <b>Agen</b>.</p>
      <label v-if="form.id && form.id !== auth.user.id" class="row" style="gap: 10px">
        <ToggleSwitch v-model="form.aktif" /> Akun aktif (bisa login)
      </label>
      <div class="row" style="justify-content: end; margin-top: 6px">
        <button type="button" class="btn btn-ghost" @click="dlg = false">Batal</button>
        <button class="btn btn-primary" :disabled="simpan || (form.role === 'agen' && !form.awalAgen && (!form.kode || !form.komisi_nilai))"><i v-if="simpan" class="pi pi-spin pi-spinner" /> Simpan</button>
      </div>
    </form>
  </Dialog>
</template>

<style scoped>
.stats3 {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  padding: 0;
}

.stats3 > div {
  padding: 18px 22px;
  display: grid;
  gap: 2px;
}

.stats3 > div + div {
  border-left: 1px solid var(--line);
}

.stats3 b {
  font-size: 1.6rem;
  font-weight: 700;
}

.stats3 span {
  font-size: 0.82rem;
  color: var(--muted);
}

.avatar {
  width: 34px;
  height: 34px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  font-weight: 700;
  color: var(--ink-2);
  background: var(--sunken);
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

  .stats3 > div + div {
    border-left: 0;
    border-top: 1px solid var(--line);
  }
}
</style>
