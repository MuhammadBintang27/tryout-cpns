export const URUT = ['TWK', 'TIU', 'TKP']

// komposisi & passing grade SKD; warna dipakai konsisten di semua halaman
export const KAT = {
  TWK: { nama: 'Tes Wawasan Kebangsaan', icon: 'pi pi-flag', warna: '#4f46e5', bg: '#eef2ff', jumlah: 30, pg: 65, maks: 150 },
  TIU: { nama: 'Tes Intelegensi Umum', icon: 'pi pi-lightbulb', warna: '#ea580c', bg: '#fff7ed', jumlah: 35, pg: 80, maks: 175 },
  TKP: { nama: 'Tes Karakteristik Pribadi', icon: 'pi pi-users', warna: '#059669', bg: '#ecfdf5', jumlah: 45, pg: 166, maks: 225 },
}

export const katStyle = (k) => ({ '--kat': KAT[k].warna, '--kat-bg': KAT[k].bg })
