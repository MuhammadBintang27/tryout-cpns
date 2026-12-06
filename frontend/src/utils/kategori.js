export const URUT = ['TWK', 'TIU', 'TKP']

// komposisi & passing grade SKD; warna redup dipakai konsisten di semua halaman
export const KAT = {
  TWK: { nama: 'Tes Wawasan Kebangsaan', warna: '#a3402d', jumlah: 30, pg: 65, maks: 150 },
  TIU: { nama: 'Tes Intelegensi Umum', warna: '#2d5a78', jumlah: 35, pg: 80, maks: 175 },
  TKP: { nama: 'Tes Karakteristik Pribadi', warna: '#4a6a35', jumlah: 45, pg: 166, maks: 225 },
}

export const katStyle = (k) => ({ '--kat': KAT[k].warna })
