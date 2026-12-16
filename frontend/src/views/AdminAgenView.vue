<script setup>
import { computed, onMounted, ref } from 'vue'
import { useToast } from 'primevue/usetoast'
import { useConfirm } from 'primevue/useconfirm'
import { errMsg, get, post, put } from '@/api/http'

const props = defineProps({ bagian: { type: String, default: 'laporan' } })
const JUDUL = {
  laporan: ['Laporan', 'Pemasukan, biaya gateway, komisi agen, dan pendapatan bersih.'],
  pesanan: ['Pesanan', 'Semua pembeli dan status pembayarannya.'],
  agen: ['Agen', 'Agen dibuat di sini. Atur komisi per agen (persen atau nominal).'],
  pencairan: ['Pencairan', 'Permintaan pencairan komisi. Transfer manual ke agen, lalu tandai sudah ditransfer.'],
}
const toast = useToast()
const confirm = useConfirm()
const agen = ref(null)
const cair = ref(null)
const pesanan = ref(null)
const lap = ref(null)
const dlg = ref(false)
const form = ref({})
const simpan = ref(false)
// cek kode referal dari pembeli WA sebelum memberi harga diskon; aturan valid sama dengan server: kode ada & akun agen aktif
const cek = ref('')
const hasilCek = computed(() => {
  const k = cek.value.trim().toUpperCase()
  return k && agen.value ? (agen.value.find((a) => a.kode === k) ?? false) : null
})

const rp = (n) => 'Rp' + Number(n).toLocaleString('id-ID')
const bulan = (b) => new Date(b + '-01T00:00').toLocaleDateString('id-ID', { month: 'long', year: 'numeric' })
const tgl = (t) => (t ? new Date(t.replace(' ', 'T')).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' }) : '-')
const komisiTeks = (a) => (a.komisiTipe === 'persen' ? `${a.komisiNilai}%` : rp(a.komisiNilai))
const CHIP = { diminta: 'aksen', dibayar: 'ok', ditolak: 'bad', lunas: 'ok', pending: '', gagal: 'bad', kedaluwarsa: 'bad', refund: 'bad', perlu_cek: 'bad' }

async function muat() {
  try {
    ;[agen.value, cair.value, pesanan.value, lap.value] = await Promise.all([get('/admin/agen'), get('/admin/pencairan'), get('/admin/pesanan'), get('/admin/laporan')])
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
}

function buka(a) {
  form.value = a
    ? { id: a.id, nama: a.nama, komisi_tipe: a.komisiTipe, komisi_nilai: a.komisiNilai }
    : { username: '', nama: '', password: '', kode: '', komisi_tipe: 'persen', komisi_nilai: null }
  dlg.value = true
}

async function kirim() {
  simpan.value = true
  try {
    if (form.value.id) await put(`/admin/agen/${form.value.id}`, form.value)
    else await post('/admin/agen', form.value)
    toast.add({ severity: 'success', summary: form.value.id ? 'Komisi diperbarui' : `Agen @${form.value.username} dibuat`, detail: form.value.id ? 'Berlaku untuk pendaftar berikutnya.' : `Password: ${form.value.password}`, life: 8000 })
    dlg.value = false
    muat()
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  } finally {
    simpan.value = false
  }
}

const proses = (p, status) =>
  confirm.require({
    header: status === 'dibayar' ? `Tandai sudah ditransfer?` : 'Tolak pencairan?',
    message: status === 'dibayar' ? `Pastikan ${rp(p.jumlah)} sudah kamu transfer ke: ${p.rekening}` : 'Saldo komisi dikembalikan ke agen dan bisa diajukan lagi.',
    acceptLabel: status === 'dibayar' ? 'Sudah ditransfer' : 'Tolak',
    rejectLabel: 'Batal',
    acceptProps: { severity: status === 'dibayar' ? 'success' : 'danger' },
    accept: async () => {
      try {
        await put(`/admin/pencairan/${p.id}`, { status })
        toast.add({ severity: 'success', summary: 'Tersimpan', life: 2500 })
        muat()
      } catch (e) {
        toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
      }
    },
  })

onMounted(muat)
</script>

<template>
  <div class="row page-head" style="align-items: end">
    <div>
      <div class="eyebrow">Admin</div>
      <h1>{{ JUDUL[bagian][0] }}</h1>
      <p>{{ JUDUL[bagian][1] }}</p>
    </div>
    <span class="spacer" />
    <button v-if="bagian === 'agen'" class="btn btn-primary" @click="buka()">Tambah agen</button>
  </div>

  <div>
      <section v-if="bagian === 'laporan'">
        <div v-if="lap" class="kartu">
          <div class="card"><small>Pemasukan kotor</small><b>{{ rp(lap.kotor) }}</b><span class="muted">{{ lap.pembeli }} pembeli lunas</span></div>
          <div class="card"><small>Biaya gateway (perkiraan)</small><b>−{{ rp(lap.biayaGateway) }}</b><span class="muted">dipotong Midtrans</span></div>
          <div class="card"><small>Komisi agen</small><b>−{{ rp(lap.komisi) }}</b><span class="muted">total yang menjadi hak agen</span></div>
          <div class="card utama"><small>Pendapatan bersih</small><b>{{ rp(lap.bersih) }}</b><span class="muted">kotor − biaya − komisi</span></div>
        </div>
        <div v-if="lap" class="kartu kecil">
          <div class="card"><small>Komisi sudah ditransfer</small><b>{{ rp(lap.komisiDibayar) }}</b></div>
          <div class="card"><small>Menunggu ditransfer</small><b>{{ rp(lap.komisiDiminta) }}</b><span class="muted">sudah diminta agen</span></div>
          <div class="card"><small>Masih ditahan</small><b>{{ rp(lap.komisiTertahan) }}</b><span class="muted">belum bisa dicairkan</span></div>
          <div class="card"><small>Refund</small><b>{{ lap.refund.jumlah }}x</b><span class="muted">{{ rp(lap.refund.nilai) }} dikembalikan</span></div>
        </div>
        <h3 style="margin: 22px 0 10px">Per bulan</h3>
        <DataTable :value="lap?.bulanan" :loading="!lap" striped-rows responsive-layout="scroll">
          <template #empty><div class="muted" style="padding: 20px; text-align: center">Belum ada pembayaran lunas.</div></template>
          <Column header="Bulan"><template #body="{ data }"><b>{{ bulan(data.bulan) }}</b></template></Column>
          <Column header="Pembeli" field="pembeli" />
          <Column header="Kotor"><template #body="{ data }">{{ rp(data.kotor) }}</template></Column>
          <Column header="Biaya gateway"><template #body="{ data }">{{ rp(data.biayaGateway) }}</template></Column>
          <Column header="Komisi agen"><template #body="{ data }">{{ rp(data.komisi) }}</template></Column>
          <Column header="Bersih"><template #body="{ data }"><b>{{ rp(data.bersih) }}</b></template></Column>
        </DataTable>
        <p class="muted" style="font-size: 0.84rem">Biaya gateway adalah perkiraan dari tarif standar Midtrans, bukan angka resmi. Cocokkan dengan laporan settlement di dashboard Midtrans.</p>
      </section>

      <section v-if="bagian === 'agen'">
        <div class="card cek-kode">
          <label>Cek kode referal pembeli
            <InputText v-model="cek" fluid maxlength="12" placeholder="ketik kode dari chat WA" autofocus @input="cek = cek.toUpperCase()" />
          </label>
          <p v-if="hasilCek" :class="hasilCek.aktif ? 'ok' : 'bad'">
            <i :class="hasilCek.aktif ? 'pi pi-check-circle' : 'pi pi-times-circle'" />
            <span v-if="hasilCek.aktif"><b>Valid</b>, milik agen <b>{{ hasilCek.nama }}</b>. Kirim <code>/bayar45</code> (Rp45.000).</span>
            <span v-else><b>Agen nonaktif</b> ({{ hasilCek.nama }}). Kirim <code>/bayar</code> (Rp47.000).</span>
          </p>
          <p v-else-if="hasilCek === false" class="bad"><i class="pi pi-times-circle" /><span><b>Kode tidak ditemukan.</b> Pastikan ejaannya benar, kalau tetap tidak ada kirim <code>/bayar</code> (Rp47.000).</span></p>
        </div>
        <DataTable :value="agen" :loading="!agen" striped-rows responsive-layout="scroll" paginator :rows="15" :rows-per-page-options="[15, 30, 50]">
          <template #empty><div class="muted" style="padding: 20px; text-align: center">Belum ada agen.</div></template>
          <Column header="Agen"><template #body="{ data }"><b>{{ data.nama }}</b><div class="muted" style="font-size: 0.82rem">@{{ data.username }}</div></template></Column>
          <Column header="Kode"><template #body="{ data }"><code>{{ data.kode }}</code></template></Column>
          <Column header="Komisi"><template #body="{ data }">{{ komisiTeks(data) }}</template></Column>
          <Column header="Pendaftar" field="pendaftar" />
          <Column header="Belum dibayar"><template #body="{ data }">{{ rp(data.belumDibayar) }}</template></Column>
          <Column header="Status"><template #body="{ data }"><span :class="['chip', data.aktif ? 'ok' : 'bad']">{{ data.aktif ? 'Aktif' : 'Nonaktif' }}</span></template></Column>
          <Column style="width: 70px"><template #body="{ data }"><Button icon="pi pi-pencil" text rounded severity="secondary" :aria-label="`Ubah komisi ${data.username}`" @click="buka(data)" /></template></Column>
        </DataTable>
      </section>

      <section v-if="bagian === 'pencairan'">
        <DataTable :value="cair" :loading="!cair" striped-rows responsive-layout="scroll" paginator :rows="15" :rows-per-page-options="[15, 30, 50]">
          <template #empty><div class="muted" style="padding: 20px; text-align: center">Belum ada permintaan pencairan.</div></template>
          <Column header="Tanggal"><template #body="{ data }"><span class="muted">{{ tgl(data.dibuat) }}</span></template></Column>
          <Column header="Agen" field="agen" />
          <Column header="Jumlah"><template #body="{ data }"><b>{{ rp(data.jumlah) }}</b></template></Column>
          <Column header="Transfer ke" field="rekening" />
          <Column header="Status"><template #body="{ data }"><span :class="['chip', CHIP[data.status]]">{{ data.status }}</span></template></Column>
          <Column style="width: 210px">
            <template #body="{ data }">
              <div v-if="data.status === 'diminta'" class="row" style="gap: 6px; flex-wrap: nowrap">
                <Button label="Sudah transfer" size="small" severity="success" @click="proses(data, 'dibayar')" />
                <Button label="Tolak" size="small" severity="danger" outlined @click="proses(data, 'ditolak')" />
              </div>
            </template>
          </Column>
        </DataTable>
      </section>

      <section v-if="bagian === 'pesanan'">
        <DataTable :value="pesanan" :loading="!pesanan" striped-rows responsive-layout="scroll" paginator :rows="15" :rows-per-page-options="[15, 30, 50]">
          <template #empty><div class="muted" style="padding: 20px; text-align: center">Belum ada pesanan.</div></template>
          <Column header="Tanggal"><template #body="{ data }"><span class="muted">{{ tgl(data.dibuat) }}</span></template></Column>
          <Column header="Pembeli"><template #body="{ data }">{{ data.nama }}<div class="muted" style="font-size: 0.82rem">@{{ data.username }}</div></template></Column>
          <Column header="Referal"><template #body="{ data }">{{ data.kode || '-' }}</template></Column>
          <Column header="Bayar"><template #body="{ data }">{{ rp(data.bayar) }}</template></Column>
          <Column header="Metode"><template #body="{ data }">{{ data.metode || '-' }}</template></Column>
          <Column header="Status"><template #body="{ data }"><span :class="['chip', CHIP[data.status]]">{{ data.status }}</span></template></Column>
        </DataTable>
        <p class="muted" style="font-size: 0.84rem">Status <b>perlu_cek</b>: pembayaran masuk tapi username sudah dipakai akun lain. Hubungi pembeli dan selesaikan manual.</p>
      </section>
  </div>

  <Dialog v-model:visible="dlg" modal :header="form.id ? `Ubah komisi: ${form.nama}` : 'Tambah agen'" :style="{ width: '460px' }" :breakpoints="{ '520px': '94vw' }">
    <form class="form" @submit.prevent="kirim">
      <template v-if="!form.id">
        <label>Nama<InputText v-model="form.nama" fluid maxlength="100" autofocus /></label>
        <label>Username<InputText v-model="form.username" fluid placeholder="huruf kecil, angka, titik, _" @input="form.username = form.username.toLowerCase()" /></label>
        <label>Password<InputText v-model="form.password" fluid autocomplete="new-password" placeholder="minimal 8 karakter" /></label>
        <label>Kode referal<InputText v-model="form.kode" fluid maxlength="12" placeholder="4-12 huruf/angka" @input="form.kode = form.kode.toUpperCase()" /></label>
      </template>
      <label>Jenis komisi
        <SelectButton v-model="form.komisi_tipe" :options="[{ v: 'persen', l: 'Persen' }, { v: 'nominal', l: 'Nominal (Rp)' }]" option-value="v" option-label="l" :allow-empty="false" />
      </label>
      <label>{{ form.komisi_tipe === 'persen' ? 'Persen dari pemasukan bersih (setelah biaya gateway)' : 'Rupiah per pendaftar' }}
        <InputNumber v-model="form.komisi_nilai" fluid :min-fraction-digits="0" :max-fraction-digits="form.komisi_tipe === 'persen' ? 2 : 0" :suffix="form.komisi_tipe === 'persen' ? ' %' : ''" :prefix="form.komisi_tipe === 'nominal' ? 'Rp ' : ''" />
      </label>
      <p v-if="form.id" class="muted" style="margin: 0; font-size: 0.84rem">Perubahan berlaku untuk pendaftar berikutnya. Komisi yang sudah tercatat tidak berubah.</p>
      <div class="row" style="justify-content: end">
        <button type="button" class="btn btn-ghost" @click="dlg = false">Batal</button>
        <button class="btn btn-primary" :disabled="simpan || !form.komisi_nilai"><i v-if="simpan" class="pi pi-spin pi-spinner" /> Simpan</button>
      </div>
    </form>
  </Dialog>
</template>

<style scoped>
.kartu {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
  margin-bottom: 12px;
}

.kartu .card {
  display: grid;
  gap: 4px;
  padding: 16px 18px;
}

.kartu small {
  font-size: 0.74rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--muted);
}

.kartu b {
  font-size: 1.35rem;
}

.kartu.kecil b {
  font-size: 1.1rem;
}

.kartu .utama {
  background: var(--accent-soft);
  border-color: var(--accent);
}

@media (max-width: 860px) {
  .kartu {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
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
.cek-kode { padding: 16px 18px; margin-bottom: 16px; }
.cek-kode label { display: grid; gap: 8px; font-weight: 700; max-width: 420px; }
.cek-kode p { display: flex; gap: 8px; align-items: center; margin: 12px 0 0; }
.cek-kode p.ok { color: var(--ok); }
.cek-kode p.bad { color: var(--bad); }
.cek-kode p span { color: var(--ink); }
</style>
