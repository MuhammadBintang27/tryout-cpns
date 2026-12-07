<script setup>
// Maskot MamahSuruhCPNS: PNS berkepala besar, senyum lebar, kartu NIP besar yang berayun, gaya karikatur ber-outline. Latar bulat mengikuti --accent; sisanya warna tetap.
// lencana: tambah cincin tulisan melingkar (untuk ukuran besar; di ukuran kecil tulisannya tak terbaca)
defineProps({ animasi: { type: Boolean, default: true }, lencana: { type: Boolean, default: false } })

// bintang 5 sudut pemisah tulisan
const bintang = (x, y, r) =>
  [...Array(10)]
    .map((_, i) => {
      const a = -Math.PI / 2 + (i * Math.PI) / 5
      const rr = i % 2 ? r * 0.45 : r
      return `${(x + rr * Math.cos(a)).toFixed(2)},${(y + rr * Math.sin(a)).toFixed(2)}`
    })
    .join(' ')
const KIRI = bintang(13.5, 100, 4.6)
const KANAN = bintang(186.5, 100, 4.6)
</script>

<template>
  <svg viewBox="0 0 200 200" :class="['pns', { hidup: animasi }]" role="img" aria-label="MamahSuruhCPNS">
    <defs>
      <clipPath id="pns-bulat"><circle cx="100" cy="100" r="96" /></clipPath>
    </defs>

    <g v-if="lencana">
      <circle cx="100" cy="100" r="98" class="cincin" />
      <circle cx="100" cy="100" r="95" fill="none" class="garis-cincin" />
      <circle cx="100" cy="100" r="77.5" fill="none" class="garis-cincin" />
      <path id="pns-atas" d="M19 100 A81 81 0 0 1 181 100" fill="none" />
      <path id="pns-bawah" d="M11 100 A89 89 0 0 0 189 100" fill="none" />
      <text class="tulis" font-size="12" letter-spacing="2.6"><textPath href="#pns-atas" startOffset="50%" text-anchor="middle">MAMAH SURUH CPNS</textPath></text>
      <text class="tulis" font-size="8.6" letter-spacing="1.7"><textPath href="#pns-bawah" startOffset="50%" text-anchor="middle">KATA MAMAH HARUS CPNS</textPath></text>
      <polygon :points="KIRI" class="bintang" />
      <polygon :points="KANAN" class="bintang" />
    </g>
    <g :transform="lencana ? 'translate(100 100) scale(.755) translate(-100 -100)' : null">
    <circle cx="100" cy="100" r="96" class="latar" />
    <g clip-path="url(#pns-bulat)" stroke-linejoin="round" stroke-linecap="round">
      <g class="badan">
        <!-- bahu & seragam khaki -->
        <path d="M14 212 C14 166 48 144 100 144 C152 144 186 166 186 212 Z" fill="#d6b06f" class="gb" />
        <path d="M100 144 C152 144 186 166 186 212 L150 212 C156 172 136 152 100 144 Z" fill="#b98f52" opacity=".45" />
        <path d="M38 158 L62 148 L68 158 L44 170 Z" fill="#8a6a35" class="gb" />
        <path d="M44 160 L63 152" stroke="#e8c978" stroke-width="2.6" />
        <path d="M162 158 L138 148 L132 158 L156 170 Z" fill="#8a6a35" class="gb" />
        <path d="M156 160 L137 152" stroke="#e8c978" stroke-width="2.6" />
        <!-- pin Korpri -->
        <circle cx="62" cy="180" r="6" fill="#e8c978" class="gb" />
        <circle cx="62" cy="180" r="2.2" fill="#a3402d" />

        <!-- leher + bayangan dagu -->
        <path d="M85 124 H115 V150 C109 160 91 160 85 150 Z" fill="#e0a070" class="gb" />
        <path d="M85 128 Q100 144 115 128 V138 Q100 152 85 138 Z" fill="#b97748" opacity=".55" />
        <!-- kerah -->
        <path d="M100 158 L72 148 L80 130 L100 150 Z" fill="#f2dfb2" class="gb" />
        <path d="M100 158 L128 148 L120 130 L100 150 Z" fill="#f2dfb2" class="gb" />

        <!-- telinga -->
        <ellipse cx="51" cy="86" rx="8.5" ry="12.5" fill="#e0a070" class="gb" />
        <ellipse cx="149" cy="86" rx="8.5" ry="12.5" fill="#e0a070" class="gb" />
        <path d="M50 81 Q53.5 86 50 92 M150 81 Q146.5 86 150 92" stroke="#b97748" stroke-width="2" fill="none" />

        <!-- wajah (rahang tegas) -->
        <path d="M54 78 C54 44 76 30 100 30 C124 30 146 44 146 78 C146 100 138 122 118 131 C108 135 92 135 82 131 C62 122 54 100 54 78 Z" fill="#f0b98a" class="gb" />
        <!-- rambut klimis belah samping + cambang -->
        <path d="M49 84 C38 40 66 17 102 19 C138 19 162 42 151 84 L146 84 C146 70 142 62 134 56 C120 50 108 53 92 46 C80 54 62 58 54 76 L54 84 Z" fill="#241a15" class="gb" />
        <path d="M66 38 C84 26 108 24 128 32" stroke="#6b574c" stroke-width="3.4" fill="none" />
        <path d="M76 50 C90 44 102 44 112 48 M92 38 C100 36 110 36 118 39" stroke="#4a3b33" stroke-width="2.2" fill="none" />
        <path d="M62 64 C76 60 92 58 100 53 C110 58 128 60 138 64 C128 57 112 57 100 51 C90 57 74 59 62 64 Z" fill="#c98557" opacity=".45" />

        <!-- alis -->
        <path d="M70 68 Q80 59 93 65" stroke="#241a15" stroke-width="5.4" fill="none" />
        <path d="M107 65 Q120 59 130 68" stroke="#241a15" stroke-width="5.4" fill="none" />
        <!-- mata -->
        <g class="mata">
          <ellipse cx="82" cy="83" rx="7.8" ry="9.2" fill="#fff" class="gb" />
          <ellipse cx="118" cy="83" rx="7.8" ry="9.2" fill="#fff" class="gb" />
          <circle cx="84" cy="84" r="5.2" fill="#241a15" />
          <circle cx="120" cy="84" r="5.2" fill="#241a15" />
          <circle cx="85.8" cy="82" r="1.8" fill="#fff" />
          <circle cx="121.8" cy="82" r="1.8" fill="#fff" />
        </g>
        <!-- hidung -->
        <path d="M100 89 C96 98 95 102 101 103" stroke="#b9744a" stroke-width="2.8" fill="none" />
        <!-- pipi -->
        <circle cx="69" cy="103" r="7.5" fill="#ea8a74" opacity=".38" />
        <circle cx="131" cy="103" r="7.5" fill="#ea8a74" opacity=".38" />
        <!-- senyum -->
        <path d="M77 108 Q100 134 123 108 Q100 115 77 108 Z" fill="#7d2417" class="gb" />
        <path d="M81 109.5 Q100 118 119 109.5 Q117 115 110 118 Q100 121 90 118 Q83 115 81 109.5 Z" fill="#fff" />
        <path d="M91 124 Q100 117 109 124 Q100 130 91 124 Z" fill="#e4727e" />

        <!-- tali + kartu NIP besar -->
        <g class="kartu">
          <path d="M82 142 L90 156 M118 142 L110 156" stroke="#a3402d" stroke-width="3.6" fill="none" />
          <g transform="translate(100 148) scale(.8) translate(-100 -158)">
            <rect x="52" y="158" width="96" height="62" rx="8" fill="#fff" class="gb" />
            <path d="M52 166 a8 8 0 0 1 8 -8 h80 a8 8 0 0 1 8 8 v14 h-96 Z" fill="#a3402d" class="gb" />
            <text x="100" y="176" text-anchor="middle" font-size="19" font-weight="900" letter-spacing="3" fill="#fff" style="font-family: var(--font, sans-serif)">NIP</text>
            <rect x="60" y="187" width="22" height="26" rx="3" fill="#d9c9b0" />
            <circle cx="71" cy="196" r="4.5" fill="#8f7a5c" />
            <path d="M62 213 C62 204 80 204 80 213 Z" fill="#8f7a5c" />
            <rect x="90" y="188" width="50" height="5" rx="2.5" fill="#3a3833" />
            <rect x="90" y="198" width="40" height="4" rx="2" fill="#a9a59b" />
            <rect x="90" y="206" width="46" height="4" rx="2" fill="#a9a59b" />
          </g>
        </g>
      </g>
    </g>
    </g>
  </svg>
</template>

<style scoped>
.pns {
  display: block;
  overflow: visible;
}

.latar {
  fill: color-mix(in srgb, var(--brand-cap, var(--accent, #a3402d)) 16%, var(--card, #fff));
  stroke: var(--brand-cap, var(--accent, #a3402d));
  stroke-width: 3;
}

.cincin {
  fill: var(--brand-cap, var(--accent, #a3402d));
}

.garis-cincin {
  stroke: #fbf3e4;
  stroke-width: 0.9;
  opacity: 0.75;
}

.tulis {
  fill: #fbf3e4;
  font-family: var(--font, sans-serif);
  font-weight: 800;
}

.bintang {
  fill: #fbf3e4;
}

/* garis tepi kartun yang seragam */
.gb {
  stroke: #2a1c16;
  stroke-width: 2.4;
}

.hidup .badan {
  animation: napas 3.6s ease-in-out infinite;
  transform-origin: 100px 200px;
}

.hidup .kartu {
  animation: ayun 2.8s ease-in-out infinite;
  transform-origin: 100px 140px;
}

.hidup .mata {
  animation: kedip 4.8s infinite;
  transform-origin: 100px 84px;
}

@keyframes napas {
  50% {
    transform: translateY(-2px);
  }
}

@keyframes ayun {
  0%,
  100% {
    transform: rotate(-4deg);
  }
  50% {
    transform: rotate(4deg);
  }
}

@keyframes kedip {
  0%,
  92%,
  100% {
    transform: scaleY(1);
  }
  95% {
    transform: scaleY(0.1);
  }
}

@media (prefers-reduced-motion: reduce) {
  .hidup .badan,
  .hidup .kartu,
  .hidup .mata {
    animation: none;
  }
}
</style>
