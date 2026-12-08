"""Gabungkan paket "(Part n)" kembali ke paket induknya: tiu26-28 -> tiu05 "Pola Bilangan", tiu25 -> tiu24 "Deret Tabel".
Id SOAL tidak diubah (dipakai paket.json dan riwayat hasil); hanya soal yang pindah paket, lalu diurutkan Mudah, Sedang, Sulit (stabil).

    python tools/gabung_part.py
Aman dijalankan ulang. Catatan: jangan jalankan ulang tools/pecah_pola.py atau tools/deret_tabel.py setelah ini
(keduanya memecah/menomori ulang soal, sehingga id di paket.json tidak cocok lagi).
"""
import json, os

BANK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', 'data', 'bank.json')
GABUNG = {'tiu05': ['tiu26', 'tiu27', 'tiu28'], 'tiu24': ['tiu25']}
URUT = {'Mudah': 0, 'Sedang': 1, 'Sulit': 2}


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    tiu = bank['TIU']
    sebelum = sum(len(m['soal']) for m in tiu)
    ada = {m['id']: m for m in tiu}
    for induk, anak in GABUNG.items():
        for a in anak:
            if a in ada:
                ada[induk]['soal'].extend(ada[a]['soal'])
        ada[induk]['soal'].sort(key=lambda q: URUT[q['level']])
    bank['TIU'] = [m for m in tiu if m['id'] not in {a for v in GABUNG.values() for a in v}]
    ids = [q['id'] for m in bank['TIU'] for q in m['soal']]
    assert len(ids) == sebelum == len(set(ids)), 'soal hilang atau ganda'
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))
    print({m['id']: len(m['soal']) for m in bank['TIU'] if m['id'] in GABUNG}, '| paket TIU:', len(bank['TIU']))


if __name__ == '__main__':
    main()
