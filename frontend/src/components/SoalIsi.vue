<script setup>
import { computed } from 'vue'
import katex from 'katex'
import 'katex/dist/katex.min.css'
import { img } from '@/api/http'

// soal/pembahasan/rangkuman bisa berupa teks (soal buatan tools/soal_cerita.py) atau gambar (hasil potongan PDF)
const props = defineProps({ teks: String, gambar: String, alt: String })

// teks dipecah per paragraf kosong; baris pertama berakhiran ":" jadi judul bagian
const LABEL = /^(Konsep|Tahap|Rencana|Cara cepat|Jawaban|Contoh|Tips|Ingat|Jebakan):\s*/
// teks biasa di-escape (~~x~~ = coretan); potongan $...$ (LaTeX: pecahan, akar, pangkat) dirender KaTeX
const esc = (t) => t.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
const htm = (t) =>
  t
    .split(/\$([^$]+)\$/)
    .map((x, i) => (i % 2 ? katex.renderToString(x, { throwOnError: false, output: 'html' }) : esc(x).replace(/~~(.+?)~~/g, '<s>$1</s>')))
    .join('')

// baris berawalan "|" (tabel markdown) digabung jadi satu tabel; baris pemisah "|:-:|" dibuang
const sel = (t) => t.replace(/^\||\|$/g, '').split('|').map((c) => c.trim())
function susun(baris) {
  const out = []
  for (let t of baris) {
    if (t.startsWith('|')) {
      const c = sel(t).map(htm)
      if (c.every((x) => /^:?-+:?$/.test(x))) continue
      const akhir = out[out.length - 1]
      if (akhir?.tabel) akhir.tabel.push(c)
      else out.push({ tabel: [c] })
      continue
    }
    const poin = t.startsWith('- ')
    if (poin) t = t.slice(2)
    const label = t.match(LABEL)
    out.push({
      label: label?.[1],
      isi: label ? t.slice(label[0].length) : t,
      html: htm(label ? t.slice(label[0].length) : t),
      // persamaan: diawali angka, kurung, atau variabel tunggal ("h = ...", "P × H = ...")
      // langkah bernomor ("2. Baris 1: ... = 8") bukan rumus, biar semua langkah tampil seragam
      rumus: t.includes('=') && /^(\d|\(|[a-zA-Z]\s*[=×])/.test(t) && !/^\d+\.\s/.test(t),
      opsi: /^[A-E]\. /.test(t),
      poin,
    })
  }
  return out
}
const blok = computed(() =>
  (props.teks || '').split(/\n\s*\n/).map((b) => {
    const baris = b.split('\n')
    const judul = baris[0].endsWith(':') ? baris.shift().slice(0, -1) : null
    const jenis = /^(Rumus|Contoh)/.test(judul) ? 'rumus' : /^(Cara cepat|Tips|Jebakan):/.test(baris[0]) ? 'cepat' : baris[0]?.startsWith('Jawaban:') ? 'jawab' : ''
    return {
      judul,
      jenis,
      baris: susun(baris),
    }
  }),
)
</script>

<template>
  <div v-if="teks" class="soal-frame soal-teks">
    <section v-for="(b, i) in blok" :key="i" :class="['blok', b.jenis]">
      <h4 v-if="b.judul">{{ b.judul }}</h4>
      <template v-for="(l, j) in b.baris" :key="j">
        <div v-if="l.tabel" class="tabel">
          <table>
            <thead>
              <tr><th v-for="(c, k) in l.tabel[0]" :key="k" v-html="c"></th></tr>
            </thead>
            <tbody>
              <tr v-for="(r, k) in l.tabel.slice(1)" :key="k"><td v-for="(c, m) in r" :key="m" v-html="c"></td></tr>
            </tbody>
          </table>
        </div>
        <p v-else :class="{ persamaan: l.rumus, opsi: l.opsi, poin: l.poin }">
          <b v-if="l.label">{{ l.label }}: </b><b v-if="l.opsi">{{ l.isi.slice(0, 2) }}</b><span v-html="l.opsi ? htm(l.isi.slice(2)) : l.html"></span>
        </p>
      </template>
    </section>
  </div>
  <div v-else class="soal-frame"><img :src="img(gambar)" :alt="alt" class="soal-img" /></div>
</template>

<style scoped>
.soal-teks {
  background: var(--card);
  color: var(--ink-2);
  padding: 18px 20px;
  line-height: 1.65;
  font-size: 0.98rem;
  display: grid;
  gap: 16px;
}

.blok p {
  margin: 0;
}

.blok p + p {
  margin-top: 4px;
}

.blok b {
  color: var(--ink);
}

h4 {
  margin: 0 0 8px;
  font-size: 0.74rem;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--accent);
}

.persamaan {
  padding-left: 12px;
  border-left: 3px solid var(--line-2);
  font-weight: 600;
  color: var(--ink);
  font-variant-numeric: tabular-nums;
}

.blok.rumus {
  padding: 14px 16px;
  border-radius: 8px;
  background: var(--sunken);
}

.blok.rumus .persamaan {
  border-left-color: var(--accent);
}

.blok.cepat {
  padding: 12px 16px;
  border-radius: 8px;
  border: 1px dashed var(--accent);
  background: color-mix(in srgb, var(--accent) 7%, var(--card));
}

.blok.cepat b {
  color: var(--accent);
}

.blok.jawab {
  font-size: 1.05rem;
  padding-top: 12px;
  border-top: 1px solid var(--line);
}

.soal-teks :deep(s) {
  text-decoration-thickness: 2px;
  text-decoration-color: var(--accent);
  color: var(--ink-3, inherit);
}

.tabel {
  overflow-x: auto;
}

.tabel table {
  border-collapse: collapse;
  font-size: 0.92rem;
  font-variant-numeric: tabular-nums;
}

.tabel th,
.tabel td {
  border: 1px solid var(--line-2);
  padding: 6px 12px;
  text-align: center;
}

.tabel th {
  background: var(--sunken);
  color: var(--ink);
}

.opsi {
  display: grid;
  grid-template-columns: 26px 1fr;
  padding-left: 4px;
}

.poin {
  position: relative;
  padding-left: 18px;
}

.poin::before {
  content: '';
  position: absolute;
  left: 4px;
  top: 0.68em;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--kat, var(--accent));
}

</style>
