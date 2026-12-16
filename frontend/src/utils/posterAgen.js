// Poster status WA untuk agen: gambar dasar (dirender dari marketing/poster/agen.html oleh render.sh)
// ditambah kode referal agen yang ditulis di canvas, lalu diunduh sebagai PNG.
import dasar from '@/assets/poster-agen.png'
import POS from '@/assets/poster-agen.json'

export async function unduhPosterAgen(kode) {
  await Promise.all([document.fonts.load('700 92px "Fraunces Variable"'), document.fonts.load('700 25px "Plus Jakarta Sans Variable"')])
  const img = new Image()
  img.src = dasar
  await img.decode()
  const c = document.createElement('canvas')
  c.width = img.naturalWidth
  c.height = img.naturalHeight
  const x = c.getContext('2d')
  x.drawImage(img, 0, 0)

  // kode besar di tiket; diperkecil bila tak muat satu baris (sama seperti agen.html)
  x.fillStyle = '#7e2f20'
  let s = 92
  do {
    x.font = `700 ${s}px "Fraunces Variable"`
    x.letterSpacing = `${s * 0.06}px` // diabaikan browser lama, kode hanya sedikit lebih rapat
  } while (x.measureText(kode).width > POS.kode.w && (s -= 4) > 40)
  x.fillText(kode, POS.kode.x, POS.kode.y)

  // sambungan link: ".../daftar?kode=" sudah ada di gambar dasar
  x.letterSpacing = '0px'
  x.font = '700 25px "Plus Jakarta Sans Variable"'
  x.fillStyle = '#a3402d'
  x.fillText(kode, POS.link.x, POS.link.y)

  const blob = await new Promise((ok) => c.toBlob(ok, 'image/png'))
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = `poster-mamahsuruhcpns-${kode}.png`
  a.click()
  setTimeout(() => URL.revokeObjectURL(a.href), 10000)
}
