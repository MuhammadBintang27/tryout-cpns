<script setup>
import { computed, ref } from 'vue'
import { KAT, URUT, katStyle } from '@/utils/kategori'
import SoalIsi from '@/components/SoalIsi.vue'

// Tiga soal asli dari bank soal (twk03-2, tiu23-1, tkp04-2) sebagai contoh gratis. Statis supaya halaman publik tidak butuh login.
const CONTOH = {
  TWK: {
    materi: 'Integritas · Gratifikasi',
    soal: 'Seorang pejabat perizinan diberi parsel mahal oleh pengusaha yang permohonannya sedang ia proses. Pengusaha menyatakan hadiah itu murni ucapan terima kasih tanpa maksud apa pun.\n\nSikap yang paling tepat adalah ...',
    opsi: {
      A: 'menerima karena pengusaha tidak meminta imbalan tertulis',
      B: 'menerima lalu membagikannya kepada seluruh rekan sekantor',
      C: 'menyimpan dahulu sampai permohonan pengusaha selesai diproses',
      D: 'menolak dan, bila sudah telanjur diterima, melaporkannya kepada KPK atau unit pengendalian gratifikasi',
      E: 'menerima dan mengembalikannya dalam bentuk barang yang setara nilainya',
    },
    kunci: 'D',
    bahas: [
      ['Konsep', 'Pengendalian gratifikasi: pemberian dari pihak yang berkepentingan dengan jabatan harus ditolak atau dilaporkan.'],
      ['Alasan', 'Pemberi sedang memiliki urusan dengan pejabat, sehingga pemberian itu berpotensi memengaruhi keputusan; jalur yang benar adalah menolak atau melapor.'],
      ['Mengapa pilihan lain salah', 'Tidak adanya permintaan imbalan tidak menghapus unsur gratifikasi. Membagikan, menunda, atau membalas dengan barang setara tetap menandakan pemberian diterima dan menyisakan benturan kepentingan.'],
    ],
  },
  TIU: {
    materi: 'Persamaan Nilai · Kali dan Bagi',
    soal: "Pasangan bentuk hitung yang hasilnya sama adalah ...",
    opsi: {"A": "59 × 7 sama dengan 2.472 ÷ 6", "B": "790 ÷ 5 sama dengan 79 × 2", "C": "72 × 4 sama dengan 2.628 ÷ 9", "D": "4 × 64 sama dengan 1.300 ÷ 5", "E": "1.560 ÷ 6 sama dengan 126 × 2"},
    kunci: 'B',
    // pembahasan asli dari bank soal (tabel + coretan), dirender SoalIsi seperti di aplikasi
    bahasTeks: "Langkah 1, saring digit satuan:\nCaranya: kali silang dulu, lalu bandingkan digit satuannya.\n| Pilihan | Ruas kiri | Ruas kanan | Hasil |\n|:-:|:-:|:-:|:-:|\n| A | 9 × 7 × 6 = 378 (akhiran 8) | 2.472 (akhiran 2) | Gugur |\n| B | 790 (akhiran 0) | 9 × 2 × 5 = 90 (akhiran 0) | Lolos |\n| C | 2 × 4 × 9 = 72 (akhiran 2) | 2.628 (akhiran 8) | Gugur |\n| D | 4 × 4 × 5 = 80 (akhiran 0) | 1.300 (akhiran 0) | Lolos |\n| E | 1.560 (akhiran 0) | 6 × 2 × 6 = 72 (akhiran 2) | Gugur |\nA, C, dan E gugur, sisa B dan D.\n\nLangkah 2, cek yang lolos dengan cara cepat:\nB. 790 = 79 × 2 × 5 (kali silang)\n| Sebelum dicoret | Sesudah dicoret | Keterangan |\n|:-:|:-:|:-:|\n| ~~2~~ × 395 = 79 × ~~2~~ × 5 | 395 = 79 × 5 | 790 dan 2 sama-sama genap, 790 = 2 × 395, coret 2 |\nSisa 395 dan 79 × 5, tinggal dihitung: 79 × 5 = 395 → sama ✓\nD. 4 × 64 × 5 = 1.300 (kali silang)\n| Sebelum dicoret | Sesudah dicoret | Keterangan |\n|:-:|:-:|:-:|\n| 4 × ~~4~~ × 16 × 5 = ~~4~~ × 325 | 4 × 16 × 5 = 325 | 64 dan 1.300 sama-sama habis dibagi 4, 64 = 4 × 16, 1.300 = 4 × 325, coret 4 |\nCek satuan: 4 × 16 × 5 berakhiran 0, 325 berakhiran 5, beda → tidak sama\n\nCara cepat: Ubah pembagian menjadi perkalian dengan kali silang: a × b sama dengan c ÷ d berarti a × b × d harus sama dengan c. Pembagi desimal: ÷ 0,5 = × 2, ÷ 0,25 = × 4, ÷ 0,2 = × 5, ÷ 0,125 = × 8, ÷ 1,25 = × 4/5, ÷ 1,5 = × 2/3, ÷ 2,5 = × 2/5.\n\nJawaban: B. 790 ÷ 5 sama dengan 79 × 2",
  },
  TKP: {
    materi: 'Profesionalisme · Pengadaan',
    soal: 'Kepala bagian meminta Wiryo, petugas pengadaan, menunjuk penyedia tertentu karena dikenal cepat bekerja. Padahal lelang elektronik belum selesai dan dua penawaran lain lebih murah dengan spesifikasi sama.\n\nTindakan yang paling tepat bagi Wiryo adalah ...',
    opsi: {
      A: 'Menunjuk penyedia itu karena perintah atasan',
      B: 'Menunggu kepala bagian memberi keputusan akhir',
      C: 'Melanjutkan lelang sesuai aturan, menjelaskan kepada kepala bagian bahwa penunjukan di luar proses melanggar ketentuan, dan mencatat keberatan secara tertulis',
      D: 'Mempercepat proses lelang agar penyedia pilihan atasan dapat segera ditunjuk',
      E: 'Melanjutkan lelang sesuai aturan dan menjelaskan bahwa penunjukan di luar proses melanggar ketentuan',
    },
    skor: { A: 1, B: 2, C: 5, D: 3, E: 4 },
    bahas: [
      ['Konsep', 'Profesionalisme: objektivitas pengadaan dan penolakan intervensi.'],
      ['Alasan skor tertinggi', 'Proses lelang dijaga objektif dan keberatan didokumentasikan.'],
      ['Penjelasan skor lain', 'Skor 4: taat aturan, tetapi tanpa dokumentasi keberatan. Skor 3: mengakomodasi tekanan tidak langsung. Skor 2: pasif terhadap intervensi. Skor 1: melanggar prinsip pengadaan.'],
    ],
  },
}

const kat = ref('TWK')
const pilih = ref('')
const sudah = ref(false)
const c = computed(() => CONTOH[kat.value])
const tkp = computed(() => kat.value === 'TKP')
const benar = computed(() => (tkp.value ? c.value.skor[pilih.value] === 5 : pilih.value === c.value.kunci))
const nilai = computed(() => (tkp.value ? c.value.skor[pilih.value] : benar.value ? 5 : 0))

function ganti(k) {
  kat.value = k
  pilih.value = ''
  sudah.value = false
}

const kelas = (h) => ({
  dipilih: pilih.value === h && !sudah.value,
  benar: sudah.value && (tkp.value ? c.value.skor[h] === 5 : h === c.value.kunci),
  salah: sudah.value && pilih.value === h && !(tkp.value ? c.value.skor[h] === 5 : h === c.value.kunci),
})
</script>

<template>
  <div class="contoh card" :style="katStyle(kat)">
    <div class="tab" role="tablist" aria-label="Pilih jenis soal">
      <button v-for="k in URUT" :key="k" role="tab" :aria-selected="kat === k" :class="{ aktif: kat === k }" :style="katStyle(k)" @click="ganti(k)">
        <i class="dot" /> {{ k }}<span class="nama">{{ KAT[k].nama }}</span>
      </button>
    </div>

    <div class="isi">
      <div class="meta"><span class="chip kat">{{ kat }}</span> <span class="muted">{{ c.materi }}</span></div>
      <p class="soal">{{ c.soal }}</p>

      <ul class="pilihan" role="radiogroup">
        <li v-for="(t, h) in c.opsi" :key="h">
          <button :class="['o', kelas(h)]" role="radio" :aria-checked="pilih === h" :disabled="sudah" @click="pilih = h">
            <b class="huruf">{{ h }}</b>
            <span>{{ t }}</span>
            <small v-if="sudah && tkp" class="skor">skor {{ c.skor[h] }}</small>
          </button>
        </li>
      </ul>

      <div v-if="!sudah" class="aksi">
        <button class="btn btn-primary" :disabled="!pilih" @click="sudah = true">Cek jawaban</button>
        <span class="muted">Pilih satu jawaban, lalu lihat pembahasannya.</span>
      </div>

      <div v-else class="hasil">
        <div :class="['verdict', benar ? 'ok' : 'bad']">
          <i :class="benar ? 'pi pi-check-circle' : 'pi pi-times-circle'" />
          <template v-if="tkp">Jawabanmu bernilai <b>{{ nilai }}</b> dari 5. Di TKP, semua pilihan ada skornya, jadi yang dicari adalah pilihan paling tepat.</template>
          <template v-else-if="benar">Betul! Jawabannya <b>{{ c.kunci }}</b>. +5 poin.</template>
          <template v-else>Belum tepat. Jawabannya <b>{{ c.kunci }}</b>.</template>
        </div>
        <div class="bahas">
          <b class="judul">Pembahasan</b>
          <SoalIsi v-if="c.bahasTeks" :teks="c.bahasTeks" />
          <template v-else><p v-for="[j, t] in c.bahas" :key="j"><b>{{ j }}:</b> {{ t }}</p></template>
        </div>
        <button class="btn btn-ghost" @click="ganti(kat)"><i class="pi pi-refresh" /> Coba lagi</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.contoh {
  padding: 0;
  overflow: hidden;
  border-radius: 18px;
}

.tab {
  display: flex;
  border-bottom: 1px solid var(--line);
  background: var(--sunken);
}

.tab button {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 14px 10px;
  border: 0;
  border-bottom: 3px solid transparent;
  background: none;
  font: 700 0.95rem var(--font);
  color: var(--muted);
  cursor: pointer;
}

.tab button.aktif {
  color: var(--ink);
  background: var(--card);
  border-bottom-color: var(--kat);
}

.dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: var(--kat);
}

.nama {
  font-weight: 500;
  font-size: 0.8rem;
  color: var(--muted);
}

.isi {
  padding: 24px 26px 26px;
}

.meta {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 12px;
}

.soal {
  margin: 0 0 18px;
  line-height: 1.7;
  white-space: pre-line;
  font-size: 1.02rem;
}

.pilihan {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 8px;
}

.o {
  width: 100%;
  display: grid;
  grid-template-columns: 30px 1fr auto;
  gap: 12px;
  align-items: start;
  text-align: left;
  padding: 12px 14px;
  border: 1.5px solid var(--line);
  border-radius: 12px;
  background: var(--card);
  color: var(--ink);
  font: inherit;
  line-height: 1.5;
  cursor: pointer;
  transition: border-color 0.12s, background 0.12s;
}

.o:hover:not(:disabled) {
  border-color: var(--kat);
}

.huruf {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  background: var(--sunken);
  font-size: 0.85rem;
}

.o.dipilih {
  border-color: var(--kat);
  background: color-mix(in srgb, var(--kat) 8%, var(--card));
}

.o.dipilih .huruf {
  background: var(--kat);
  color: #fff;
}

.o.benar {
  border-color: var(--ok);
  background: color-mix(in srgb, var(--ok) 10%, var(--card));
}

.o.benar .huruf {
  background: var(--ok);
  color: #fff;
}

.o.salah {
  border-color: var(--bad);
  background: color-mix(in srgb, var(--bad) 9%, var(--card));
}

.o.salah .huruf {
  background: var(--bad);
  color: #fff;
}

.o:disabled {
  cursor: default;
}

.skor {
  align-self: center;
  font-weight: 700;
  color: var(--muted);
  white-space: nowrap;
}

.aksi {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px;
  margin-top: 18px;
}

.hasil {
  margin-top: 18px;
  display: grid;
  gap: 14px;
  justify-items: start;
}

.verdict {
  width: 100%;
  display: flex;
  gap: 10px;
  align-items: flex-start;
  padding: 12px 14px;
  border-radius: 12px;
  line-height: 1.55;
}

.verdict i {
  font-size: 1.2rem;
  margin-top: 2px;
}

.verdict.ok {
  background: color-mix(in srgb, var(--ok) 12%, var(--card));
  color: var(--ok);
}

.verdict.bad {
  background: color-mix(in srgb, var(--bad) 11%, var(--card));
  color: var(--bad);
}

.bahas {
  width: 100%;
  padding: 14px 16px;
  border-radius: 12px;
  background: var(--sunken);
  line-height: 1.65;
}

.bahas p {
  margin: 8px 0 0;
}

.judul {
  display: block;
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
}

@media (max-width: 640px) {
  .nama {
    display: none;
  }

  .isi {
    padding: 18px 16px 20px;
  }
}
</style>
