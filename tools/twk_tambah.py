"""Tambah soal TWK ke backend/data/bank.json sampai tiap subtes 75 soal, dan ganti soal berpola ulang.

Jalankan dari d:/CPNS:  python tools/twk_tambah.py   (aman diulang: soal tambahan lama dibuang lalu dibuat lagi)
Data per subtes ada di tools/twk_data/dNN.py: TAMBAH (soal baru) dan GANTI {id lama: soal pengganti}.
Soal = (teks, jawaban benar, 4 pilihan salah, konsep, alasan, mengapa lainnya salah). Huruf kunci diacak
dengan seed tetap supaya sebaran A-E rata dan hasilnya selalu sama.
"""
import importlib, json, os, random, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from twk_data.rata import RATA
RATA = dict(RATA)  # dipakai sekali per kunci; sisa di akhir = kunci tidak cocok (salah ketik)
TARGET = 75


def bentuk(kode, nomor, s, kunci):
    t, benar, salah, konsep, alasan, lain = s
    if benar in RATA:
        baru, salah = RATA.pop(benar)
        benar = baru or benar
    assert len(salah) == 4 and benar not in salah and len(set(salah)) == 4, t
    it = iter(salah)
    opsi = [benar if h == kunci else next(it) for h in 'ABCDE']
    teks = t + '\n\n' + '\n'.join(f'{h}. {o}' for h, o in zip('ABCDE', opsi))
    bahas = (f'Konsep: {konsep}\n\nAlasan: {alasan}\n\nMengapa pilihan lain salah: {lain}\n\n'
             f'Jawaban: {kunci}. {benar}')
    return {'id': f'{kode}-{nomor}', 'teks': teks, 'bahas': bahas, 'kunci': kunci}


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    for m in bank['TWK']:
        kode = m['id']
        d = importlib.import_module('twk_data.d' + kode[3:])
        asli = [q for q in m['soal'] if int(q['id'].split('-')[1]) <= d.JUMLAH_ASLI]
        assert len(asli) == d.JUMLAH_ASLI, kode
        rng = random.Random(kode)
        huruf = list('ABCDE') * 20
        rng.shuffle(huruf)
        soal = []
        for q in asli:
            if q['id'] in d.GANTI:
                n = int(q['id'].split('-')[1])
                q = bentuk(kode, n, d.GANTI[q['id']], huruf.pop())
            soal.append(q)
        for n, s in enumerate(d.TAMBAH, d.JUMLAH_ASLI + 1):
            soal.append(bentuk(kode, n, s, huruf.pop()))
        assert len(soal) == TARGET, (kode, len(soal))
        for q in soal:  # kunci benar-benar jawaban yang tertulis di pembahasan
            assert q['bahas'].rstrip().split('Jawaban: ')[-1].startswith(q['kunci'] + '.'), q['id']
        m['soal'] = soal
        terpanjang = 0
        for q in soal[d.JUMLAH_ASLI:]:
            ops = [l[3:] for l in q['teks'].split('\n\n')[-1].split('\n')]
            terpanjang += len(ops[ord(q['kunci']) - 65]) == max(map(len, ops))
        print(kode, len(soal), 'soal; kunci', dict(sorted(Counter(q['kunci'] for q in soal).items())),
              f'| baru dgn jawaban terpanjang {terpanjang}/{len(d.TAMBAH)}')
    assert not RATA, f'kunci RATA tidak cocok: {list(RATA)}'
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
