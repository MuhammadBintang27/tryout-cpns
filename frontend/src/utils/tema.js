import { definePreset } from '@primeuix/themes'
import Aura from '@primeuix/themes/aura'
import { load, save } from '@/api/storage'

// warna aksen pilihan: sengaja kalem (bukan neon) supaya nyaman dipakai belajar lama
export const WARNA = [
  { id: 'tinta', label: 'Tinta', hex: '#1f1e1b' },
  { id: 'bata', label: 'Bata', hex: '#a3402d' },
  { id: 'hutan', label: 'Hutan', hex: '#2f5d46' },
  { id: 'samudra', label: 'Samudra', hex: '#24506e' },
  { id: 'zaitun', label: 'Zaitun', hex: '#5b6a2c' },
  { id: 'kopi', label: 'Kopi', hex: '#6b4a35' },
  { id: 'plum', label: 'Plum', hex: '#5e3a55' },
  { id: 'batu', label: 'Batu', hex: '#475569' },
]

export const MODE = [
  { label: 'Terang', value: 'light' },
  { label: 'Gelap', value: 'dark' },
  { label: 'Otomatis', value: 'auto' },
]

const BAWAAN = { warna: '#a3402d', mode: 'light' }
const KUNCI = 'tema'
const HEX = /^#[0-9a-f]{6}$/i
const TEKS_GELAP = '#1b1a17'

const toRgb = (hex) => [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16))
const toHex = (rgb) => '#' + rgb.map((v) => v.toString(16).padStart(2, '0')).join('')
const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t))

// shortcut: campuran RGB ke putih/hitam (sama seperti POS Warkop), bukan OKLCH
function palet(hex) {
  const base = toRgb(hex)
  const terang = (t) => toHex(mix(base, [255, 255, 255], t))
  const gelap = (t) => toHex(mix(base, [0, 0, 0], t))
  return {
    50: terang(0.95), 100: terang(0.88), 200: terang(0.75), 300: terang(0.55), 400: terang(0.3),
    500: hex.toLowerCase(),
    600: gelap(0.12), 700: gelap(0.25), 800: gelap(0.38), 900: gelap(0.5), 950: gelap(0.65),
  }
}

const luminans = (hex) => {
  const [r, g, b] = toRgb(hex).map((v) => {
    const c = v / 255
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4
  })
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}

/** Warna teks di atas warna aksen: putih atau gelap, mana yang kontrasnya lebih tinggi. */
export const kontras = (hex) => {
  const l = luminans(hex)
  return 1.05 / (l + 0.05) >= (l + 0.05) / (luminans(TEKS_GELAP) + 0.05) ? '#ffffff' : TEKS_GELAP
}

const gelapAktif = (mode) => mode === 'dark' || (mode === 'auto' && window.matchMedia?.('(prefers-color-scheme: dark)').matches)

function preset(t) {
  const p = palet(t.warna)
  return definePreset(Aura, {
    semantic: {
      primary: p,
      colorScheme: {
        light: { primary: { color: p[500], contrastColor: kontras(p[500]), hoverColor: p[600], activeColor: p[700] } },
        dark: { primary: { color: p[300], contrastColor: TEKS_GELAP, hoverColor: p[200], activeColor: p[100] } },
      },
    },
  })
}

function pasangCss(t) {
  const root = document.documentElement
  const gelap = gelapAktif(t.mode)
  root.classList.toggle('app-dark', !!gelap)
  // mode gelap: aksen dicerahkan supaya terbaca di latar gelap
  const aksen = gelap ? palet(t.warna)[300] : t.warna
  root.style.setProperty('--accent', aksen)
  root.style.setProperty('--accent-base', t.warna)
  root.style.setProperty('--accent-ink', kontras(aksen))
}

let tema = { ...BAWAAN }
let primeConfig = null

export function muatTema() {
  const t = { ...BAWAAN, ...load(KUNCI, {}) }
  tema = HEX.test(t.warna) ? t : { ...BAWAAN }
  pasangCss(tema)
  window.matchMedia?.('(prefers-color-scheme: dark)').addEventListener('change', () => tema.mode === 'auto' && pasangCss(tema))
  return preset(tema)
}

export const ikatConfig = (config) => (primeConfig = config)
export const temaSekarang = () => ({ ...tema })

export function terapkanTema(t) {
  if (!HEX.test(t.warna)) return
  tema = { ...BAWAAN, ...t }
  // lewat config.theme, bukan usePreset() (pelajaran dari POS Warkop)
  if (primeConfig) primeConfig.theme = { ...primeConfig.theme, preset: preset(tema) }
  pasangCss(tema)
  save(KUNCI, tema)
}
