<script setup>
import { useId } from 'vue'

// logo CPNSantai: cap karet dengan pita di tengah; `ringkas` = tanpa teks melingkar (untuk ukuran kecil)
defineProps({
  teks: { type: String, default: 'LULUS' },
  ringkas: Boolean,
  tekstur: { type: Boolean, default: true },
})
const id = useId()

// bintang 5 sudut: dua pemisah di cincin + tiga di atas pita
const bintang = (x, y, r) =>
  [...Array(10)]
    .map((_, i) => {
      const a = -Math.PI / 2 + (i * Math.PI) / 5
      const rr = i % 2 ? r * 0.45 : r
      return `${(x + rr * Math.cos(a)).toFixed(2)},${(y + rr * Math.sin(a)).toFixed(2)}`
    })
    .join(' ')
const BINTANG_KECIL = [bintang(50, 26, 9), bintang(50, 74, 9)]
const BINTANG = [bintang(11.5, 50, 2.6), bintang(88.5, 50, 2.6), bintang(50, 30, 2.2), bintang(42, 32, 1.6), bintang(58, 32, 1.6)]
</script>

<template>
  <svg viewBox="0 0 100 100" class="cap" role="img" :aria-label="`Cap ${teks}`">
    <defs v-if="!ringkas">
      <!-- tekstur tinta: bintik yang tidak tercetak + tepi sedikit bergerigi -->
      <filter :id="`${id}k`" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency="0.45" numOctaves="3" seed="4" result="n" />
        <feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 22 -15.6" result="b" />
        <feComposite in="SourceGraphic" in2="b" operator="out" result="c" />
        <feTurbulence type="fractalNoise" baseFrequency="0.06" numOctaves="2" seed="9" result="w" />
        <feDisplacementMap in="c" in2="w" scale="0.7" />
      </filter>
      <path :id="`${id}a`" d="M17 50 A33 33 0 0 1 83 50" />
      <path :id="`${id}b`" d="M10.5 50 A39.5 39.5 0 0 0 89.5 50" />
    </defs>

    <g v-if="ringkas" transform="rotate(-12 50 50)">
      <circle cx="50" cy="50" r="44" fill="none" stroke="currentColor" stroke-width="7" />
      <polygon v-for="b in BINTANG_KECIL" :key="b" :points="b" fill="currentColor" />
      <path d="M2 40 H98 L92 50 L98 60 H2 L8 50 Z" fill="currentColor" />
    </g>
    <g v-else :filter="tekstur ? `url(#${id}k)` : null" transform="rotate(-10 50 50)">
      <circle cx="50" cy="50" r="47" fill="none" stroke="currentColor" stroke-width="3.2" />
      <circle cx="50" cy="50" r="43" fill="none" stroke="currentColor" stroke-width="1" />
      <circle cx="50" cy="50" r="27" fill="none" stroke="currentColor" stroke-width="1.6" />
      <text class="t" font-weight="800" font-size="9" letter-spacing="2.2" fill="currentColor">
        <textPath :href="`#${id}a`" startOffset="50%" text-anchor="middle">CPNSANTAI</textPath>
      </text>
      <text class="t" font-weight="700" font-size="5.6" letter-spacing=".3" fill="currentColor">
        <textPath :href="`#${id}b`" startOffset="50%" text-anchor="middle">KATA MAMAH HARUS CPNS</textPath>
      </text>
      <polygon v-for="b in BINTANG" :key="b" :points="b" fill="currentColor" />
      <path d="M6 41 H94 L90 50 L94 59 H6 L10 50 Z" fill="currentColor" />
      <path d="M9 43.5 H91 M9 56.5 H91" class="garis-pita" stroke-width=".6" />
      <text class="t pita" x="50" y="53.6" text-anchor="middle" font-weight="800" font-size="11" letter-spacing="5">{{ teks }}</text>
      <text class="t" x="50" y="72" text-anchor="middle" font-weight="700" font-size="4.6" letter-spacing="1" fill="currentColor">SKD · CPNS</text>
    </g>
  </svg>
</template>

<style scoped>
.cap {
  display: block;
}

.t {
  font-family: var(--font);
}

/* teks di pita "dilubangi" mengikuti warna latar di belakang cap */
.pita {
  fill: var(--cap-pita, var(--card));
}

.garis-pita {
  stroke: var(--cap-pita, var(--card));
  opacity: 0.8;
}
</style>
