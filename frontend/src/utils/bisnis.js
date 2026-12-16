// Data bisnis yang tampil di footer, halaman Kontak, Syarat, dan Refund.
// WAJIB DIISI sebelum situs diajukan ke Midtrans (kontak bisnis yang bisa dihubungi adalah syarat aktivasi).
export const BISNIS = {
  nama: 'MamahSuruhCPNS',
  pemilik: 'MamahSuruhCPNS',
  email: 'mamahsuruhcpns@gmail.com',
  whatsapp: '+62 851-1731-1679',
  alamat: 'Aceh Barat, Aceh',
  jam: 'Senin–Jumat, 09.00–17.00 WIB',
  // jendela pengajuan refund (hari sejak pembayaran); ubah di sini dan teks kebijakan ikut berubah
  refundHari: 3,
}

// false selama Midtrans production masih direview: /daftar menampilkan arahan ke WhatsApp. Ubah ke true setelah aktif.
// Backend ikut menolak /api/daftar selama MIDTRANS_PRODUCTION=false (kecuali KODE_TES), jadi keduanya dibuka bersamaan.
export const PENDAFTARAN_BUKA = false

// baris kontak yang masih 'ISI:' disembunyikan dari halaman publik
export const terisi = (v) => !!v && !v.startsWith('ISI')
export const kontakTerisi = () => ![BISNIS.email, BISNIS.whatsapp, BISNIS.alamat].some((v) => v.startsWith('ISI'))
export const rupiah = (n) => 'Rp' + Number(n).toLocaleString('id-ID')
