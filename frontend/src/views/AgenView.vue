<script setup>
import { computed, onMounted, ref } from 'vue'
import { useToast } from 'primevue/usetoast'
import { errMsg, get, post } from '@/api/http'
import { unduhPosterAgen } from '@/utils/posterAgen'

const toast = useToast()
const r = ref(null)
const komisi = ref(null)
const cair = ref(null)
const dlg = ref(false)
const rekening = ref('')
const kirim = ref(false)

const rp = (n) => 'Rp' + Number(n).toLocaleString('id-ID')
const tgl = (t) => new Date(t.replace(' ', 'T')).toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' })
const bisa = computed(() => r.value && r.value.tersedia >= r.value.minPencairan)
const aturan = computed(() => (r.value.komisiTipe === 'persen' ? `${r.value.komisiNilai}% per pendaftar` : `${rp(r.value.komisiNilai)} per pendaftar`))
const STATUS = { tertahan: ['Ditahan', ''], tersedia: ['Bisa dicairkan', 'ok'], diminta: ['Diproses admin', 'aksen'], dibayar: ['Sudah dibayar', 'ok'], batal: ['Dibatalkan', 'bad'], ditolak: ['Ditolak', 'bad'] }

async function muat() {
  try {
    ;[r.value, komisi.value, cair.value] = await Promise.all([get('/agen/ringkasan'), get('/agen/komisi'), get('/agen/pencairan')])
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 4000 })
  }
}

async function ajukan() {
  kirim.value = true
  try {
    const x = await post('/agen/pencairan', { rekening: rekening.value })
    toast.add({ severity: 'success', summary: `Permintaan ${rp(x.jumlah)} dikirim`, detail: 'Admin akan transfer ke rekening yang kamu isi.', life: 6000 })
    dlg.value = false
    muat()
  } catch (e) {
    toast.add({ severity: 'error', summary: errMsg(e), life: 5000 })
  } finally {
    kirim.value = false
  }
}

const salin = async () => {
  await navigator.clipboard?.writeText(`${location.origin}/daftar?kode=${r.value.kode}`).catch(() => {})
  toast.add({ severity: 'success', summary: 'Link referal disalin', life: 2500 })
}
const buatPoster = ref(false)
async function poster() {
  buatPoster.value = true
  try {
    await unduhPosterAgen(r.value.kode)
  } catch {
    toast.add({ severity: 'error', summary: 'Poster gagal dibuat, coba lagi', life: 4000 })
  } finally {
    buatPoster.value = false
  }
}
onMounted(muat)
</script>

<template>
  <div class="page-head">
    <div class="eyebrow">Agen</div>
    <h1>Dashboard agen</h1>
    <p v-if="r">Kode referalmu <b class="kode">{{ r.kode }}</b> · komisi {{ aturan }}</p>
  </div>

  <template v-if="r">
    <div class="card stats">
      <div><b class="angka">{{ r.pendaftar }}</b><span>Pendaftar lewat kodemu</span></div>
      <div><b class="angka">{{ rp(r.tersedia) }}</b><span>Bisa dicairkan</span></div>
      <div><b class="angka">{{ rp(r.ditahan) }}</b><span>Ditahan {{ r.tahanHari }} hari</span></div>
      <div><b class="angka">{{ rp(r.dibayar) }}</b><span>Sudah dibayar</span></div>
    </div>

    <div class="row" style="margin: 16px 0">
      <button class="btn btn-primary" :disabled="!bisa" @click="dlg = true">Cairkan {{ rp(r.tersedia) }}</button>
      <button class="btn btn-ghost" @click="salin"><i class="pi pi-copy" /> Salin link referal</button>
      <button class="btn btn-ghost" :disabled="buatPoster" title="Poster status WhatsApp berisi kode referalmu" @click="poster"><i :class="buatPoster ? 'pi pi-spin pi-spinner' : 'pi pi-download'" /> Unduh poster</button>
      <span v-if="!bisa" class="muted">Minimum pencairan {{ rp(r.minPencairan) }}.</span>
      <span v-if="r.diminta" class="muted">{{ rp(r.diminta) }} sedang diproses admin.</span>
    </div>

    <div class="card" style="padding: 0; overflow: hidden">
      <div style="padding: 16px 18px; border-bottom: 1px solid var(--line)"><b>Komisi</b></div>
      <DataTable :value="komisi" striped-rows responsive-layout="scroll" paginator :rows="15" :rows-per-page-options="[15, 30, 50]">
        <template #empty><div class="muted" style="padding: 20px; text-align: center">Belum ada komisi. Bagikan kode referalmu.</div></template>
        <Column header="Pembeli"><template #body="{ data }">{{ data.nama }}</template></Column>
        <Column header="Tanggal"><template #body="{ data }"><span class="muted">{{ tgl(data.tanggal) }}</span></template></Column>
        <Column header="Komisi"><template #body="{ data }">{{ rp(data.jumlah) }}</template></Column>
        <Column header="Status">
          <template #body="{ data }">
            <span :class="['chip', STATUS[data.status][1]]">{{ STATUS[data.status][0] }}</span>
            <span v-if="data.status === 'tertahan'" class="muted" style="margin-left: 6px; font-size: 0.8rem">sampai {{ tgl(data.tersediaPada) }}</span>
          </template>
        </Column>
      </DataTable>
    </div>

    <div class="card" style="padding: 0; overflow: hidden; margin-top: 18px">
      <div style="padding: 16px 18px; border-bottom: 1px solid var(--line)"><b>Riwayat pencairan</b></div>
      <DataTable :value="cair" striped-rows responsive-layout="scroll" paginator :rows="15" :rows-per-page-options="[15, 30, 50]">
        <template #empty><div class="muted" style="padding: 20px; text-align: center">Belum ada pencairan.</div></template>
        <Column header="Tanggal"><template #body="{ data }"><span class="muted">{{ tgl(data.dibuat) }}</span></template></Column>
        <Column header="Jumlah"><template #body="{ data }">{{ rp(data.jumlah) }}</template></Column>
        <Column header="Tujuan" field="rekening" />
        <Column header="Status">
          <template #body="{ data }">
            <span :class="['chip', STATUS[data.status][1]]">{{ STATUS[data.status][0] }}</span>
            <span v-if="data.catatan" class="muted" style="margin-left: 6px; font-size: 0.8rem">{{ data.catatan }}</span>
          </template>
        </Column>
      </DataTable>
    </div>
  </template>

  <Dialog v-model:visible="dlg" modal header="Cairkan komisi" :style="{ width: '440px' }" :breakpoints="{ '520px': '94vw' }">
    <form class="form" @submit.prevent="ajukan">
      <p style="margin: 0">Total yang diminta: <b>{{ r && rp(r.tersedia) }}</b></p>
      <label>
        Rekening / e-wallet tujuan
        <InputText v-model="rekening" fluid maxlength="200" placeholder="Contoh: BCA 1234567890 a.n. Budi" autofocus />
      </label>
      <p class="muted" style="margin: 0; font-size: 0.86rem">Admin transfer manual. Pastikan nomor dan nama sudah benar.</p>
      <div class="row" style="justify-content: end">
        <button type="button" class="btn btn-ghost" @click="dlg = false">Batal</button>
        <button class="btn btn-primary" :disabled="kirim || rekening.trim().length < 5"><i v-if="kirim" class="pi pi-spin pi-spinner" /> Kirim permintaan</button>
      </div>
    </form>
  </Dialog>
</template>

<style scoped>
.kode {
  font-family: monospace;
  letter-spacing: 0.06em;
}

.stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  padding: 0;
}

.stats > div {
  padding: 18px 22px;
  display: grid;
  gap: 2px;
}

.stats > div + div {
  border-left: 1px solid var(--line);
}

.stats b {
  font-size: 1.4rem;
  font-weight: 700;
}

.stats span {
  font-size: 0.82rem;
  color: var(--muted);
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

@media (max-width: 800px) {
  .stats {
    grid-template-columns: 1fr 1fr;
  }

  .stats > div:nth-child(3) {
    border-left: 0;
  }

  .stats > div:nth-child(n + 3) {
    border-top: 1px solid var(--line);
  }
}
</style>
