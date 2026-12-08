"""Isi metadata paket TIU di bank.json: `kelompok` (Verbal/Numerik/Figural), `sub` (subkategori resmi), judul tiu11 dan `tryout: false`
untuk materi yang tidak boleh masuk try out acak (Analogi Kata: tidak ada di kisi-kisi SKD 2026, Kepmenpan RB 674/2026).

    python tools/metadata_materi.py
Aman dijalankan ulang. Jalankan setelah tools/extract.py (extract menulis ulang bank.json tanpa metadata ini).
"""
import json, os

BANK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', 'data', 'bank.json')
# tiu04 Kecukupan Data masuk Perbandingan Kuantitatif: pengembangan dari subkategori itu menurut kisi-kisi SKD 2026
SUB = {'tiu01': ('Verbal', 'Silogisme'), 'tiu02': ('Verbal', 'Analitik'), 'tiu12': ('Verbal', 'Analogi'),
       'tiu10': ('Verbal', 'Penalaran Induktif'), 'tiu20': ('Verbal', 'Penalaran Induktif'),
       'tiu03': ('Numerik', 'Berhitung'), 'tiu23': ('Numerik', 'Berhitung'), 'tiu13': ('Numerik', 'Berhitung'), 'tiu14': ('Numerik', 'Berhitung'),
       'tiu04': ('Numerik', 'Perbandingan Kuantitatif'), 'tiu06': ('Numerik', 'Soal Cerita'), 'tiu22': ('Numerik', 'Soal Cerita'),
       'tiu29': ('Numerik', 'Soal Cerita'), 'tiu21': ('Numerik', 'Perbandingan Kuantitatif'),
       **{i: ('Numerik', 'Deret Angka') for i in ('tiu05', 'tiu24', 'tiu25', 'tiu26', 'tiu27', 'tiu28')},
       'tiu07': ('Figural', 'Serial'), 'tiu08': ('Figural', 'Ketidaksamaan'), 'tiu09': ('Figural', 'Penalaran Matriks'), 'tiu11': ('Figural', 'Analogi')}
TANPA_TRYOUT = {'tiu08', 'tiu12'}   # tiu08 Ketidaksamaan Gambar: tidak lagi di kisi-kisi figural 2026 (hanya latihan)
JUDUL = {'tiu11': 'Analogi Gambar'}  # sebelumnya "Figural Abstrak"; isinya analogi gambar


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    for m in bank['TIU']:
        m['kelompok'], m['sub'] = SUB[m['id']]  # KeyError bila ada paket TIU baru: tambahkan di SUB
        m['judul'] = JUDUL.get(m['id'], m['judul'])
        if m['id'] in TANPA_TRYOUT:
            m['tryout'] = False
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))
    print('metadata terisi untuk', len(bank['TIU']), 'paket TIU; tanpa try out:', sorted(TANPA_TRYOUT))


if __name__ == '__main__':
    main()
