"""Beri field `level` (Mudah/Sedang/Sulit) ke soal yang tingkatnya diketahui, untuk filter level di halaman Belajar.

    python tools/beri_level.py
- tiu23 "Persamaan Nilai (Part 2)": tingkat ada di awal teks ("Kali dan Bagi - Mudah: ..."; "Susah" dicatat sebagai Sulit).
- tiu24, tiu25, tiu29 sudah diberi level oleh generatornya (deret_tabel.py, usia.py); skrip ini hanya melaporkan jumlahnya.
- Paket TIU lain yang soalnya bertulis (teks): PERKIRAAN relatif per paket. Tiap soal diberi skor kerumitan, lalu dibagi tiga sama banyak:
  sepertiga terendah Mudah, tengah Sedang, tertinggi Sulit, sehingga setiap paket/part pasti punya ketiga tingkat. Ini bukan tingkat mutlak.
  Skor = jumlah langkah pembahasan + panjang pembahasan + panjang soal. TWK dan TKP tidak memakai level (field level dibuang bila ada).
- Soal gambar (tanpa teks) tidak diubah: tidak ada bahan untuk menilai tingkatnya.
Soal yang sudah punya level tidak disentuh. Setelah itu soal tiap paket TIU yang semuanya bertanda level diurutkan Mudah, Sedang, Sulit
(stabil: urutan awal dipertahankan di dalam tiap tingkat). Aman dijalankan ulang.
"""
import json, os, re
from collections import Counter

BANK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', 'data', 'bank.json')


URUT = {'Mudah': 0, 'Sedang': 1, 'Sulit': 2}


def skor(q):
    t, b = q.get('teks', ''), q.get('bahas', '')
    return len(re.findall(r'^\d+\.', b, re.M)) + len(b) / 150 + len(t) / 150


def perkirakan(m):
    """Beri level ke soal bertulis yang belum punya, per paket, dibagi tiga sama banyak menurut skor."""
    ada = [q for q in m['soal'] if 'teks' in q and not q.get('level')]
    for i, q in enumerate(sorted(ada, key=skor)):
        q['level'] = ('Mudah', 'Sedang', 'Sulit')[min(2, i * 3 // len(ada))]


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    for kat in ('TWK', 'TKP'):
        for m in bank[kat]:
            for q in m['soal']:
                q.pop('level', None)
    for m in bank['TIU']:
        perkirakan(m)
        if m['id'] == 'tiu23':
            for q in m['soal']:
                x = re.search(r'\b(Mudah|Sedang|Susah|Sulit)\b', q['teks'][:80])
                assert x, q['id']
                q['level'] = 'Sulit' if x[1] == 'Susah' else x[1]
        if all(q.get('level') for q in m['soal']):
            m['soal'].sort(key=lambda q: URUT[q['level']])
        n = Counter(q.get('level') for q in m['soal'])
        if n.keys() - {None}:
            print(m['id'], dict(n))
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
