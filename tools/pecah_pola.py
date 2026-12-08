"""[SUDAH DIGABUNG KEMBALI lewat tools/gabung_part.py; jangan dijalankan ulang tanpa menyesuaikan paket.json]
Pecah materi tiu05 "Pola Bilangan" (220 soal) per urutan: tiu05 tetap 60 soal pertama (progres user lama aman),
sisanya jadi tiu26-tiu28 "Pola Bilangan (Part n)" masing-masing maksimal 60 soal, disisipkan tepat setelah tiu05.
Id soal tidak berubah (paket try out tetap dan riwayat hasil aman). Aman dijalankan ulang (tidak melakukan apa-apa bila sudah dipecah).

    python tools/pecah_pola.py
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
DASAR, UKURAN, ID_BARU = 'tiu05', 60, ['tiu26', 'tiu27', 'tiu28']


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    tiu = bank['TIU']
    i = next(k for k, m in enumerate(tiu) if m['id'] == DASAR)
    dasar = tiu[i]
    if len(dasar['soal']) <= UKURAN:
        return print('sudah dipecah, tidak ada yang diubah')
    sebelum = sum(len(m['soal']) for m in tiu)
    sisa = dasar['soal'][UKURAN:]
    dasar['soal'] = dasar['soal'][:UKURAN]
    potong = [sisa[k:k + UKURAN] for k in range(0, len(sisa), UKURAN)]
    assert len(potong) == len(ID_BARU), len(potong)
    ada = {m['id'] for m in tiu}
    assert not ada & set(ID_BARU)
    baru = [{'id': pid, 'judul': f'{dasar["judul"]} (Part {n})', 'soal': s, 'kelompok': dasar['kelompok'], 'sub': dasar['sub']}
            for n, (pid, s) in enumerate(zip(ID_BARU, potong), 2)]
    tiu[i + 1:i + 1] = baru
    ids = [s['id'] for m in tiu for s in m['soal']]
    assert len(ids) == sebelum == len(set(ids)), 'soal hilang atau ganda'
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))
    print({m['id']: len(m['soal']) for m in [dasar] + baru})


if __name__ == '__main__':
    main()
