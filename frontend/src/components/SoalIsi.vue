<script setup>
import { computed } from 'vue'
import { img } from '@/api/http'

// soal/pembahasan bisa berupa teks (soal buatan tools/soal_cerita.py) atau gambar (hasil potongan PDF)
const props = defineProps({ teks: String, gambar: String, alt: String })

// teks dipecah per paragraf kosong; baris pertama berakhiran ":" jadi judul bagian
const LABEL = /^(Konsep|Tahap|Rencana|Cara cepat|Jawaban):\s*/
const blok = computed(() =>
  (props.teks || '').split(/\n\s*\n/).map((b) => {
    const baris = b.split('\n')
    const judul = baris[0].endsWith(':') ? baris.shift().slice(0, -1) : null
    const jenis = judul?.startsWith('Rumus') ? 'rumus' : baris[0].startsWith('Cara cepat:') ? 'cepat' : baris[0].startsWith('Jawaban:') ? 'jawab' : ''
    return {
      judul,
      jenis,
      baris: baris.map((t) => {
        const label = t.match(LABEL)
        return {
          label: label?.[1],
          isi: label ? t.slice(label[0].length) : t,
          // persamaan: diawali angka, kurung, atau variabel tunggal ("h = ...")
          rumus: t.includes('=') && /^(\d|\(|[a-zA-Z]\s*=)/.test(t),
          opsi: /^[A-E]\. /.test(t),
        }
      }),
    }
  }),
)
</script>

<template>
  <div v-if="teks" class="soal-frame soal-teks">
    <section v-for="(b, i) in blok" :key="i" :class="['blok', b.jenis]">
      <h4 v-if="b.judul">{{ b.judul }}</h4>
      <p v-for="(l, j) in b.baris" :key="j" :class="{ rumus: l.rumus, opsi: l.opsi }">
        <b v-if="l.label">{{ l.label }}: </b><b v-if="l.opsi">{{ l.isi.slice(0, 2) }}</b>{{ l.opsi ? l.isi.slice(2) : l.isi }}
      </p>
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

.rumus {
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

.blok.rumus .rumus {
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

.opsi {
  padding-left: 4px;
}

.opsi b {
  display: inline-block;
  width: 26px;
}
</style>
