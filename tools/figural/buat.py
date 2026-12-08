"""Buat ulang soal TIU bergambar (figural) sepenuhnya baru lewat kode: PDF -> WebP terpotong -> bank.json.

Jalankan dari d:/CPNS:  python tools/figural/buat.py
Materi: tiu07 Serial Gambar (50), tiu08 Ketidaksamaan Gambar (50), tiu09 Figural 9 Kotak (50), tiu11 Figural Abstrak (60).
PDF hasil render ditulis ke Soal/TIU Baru (tidak ikut repo); gambar ke backend/data/img. Materi lain di bank tidak disentuh.
"""
import json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit, serial, beda, ikon, abstrak, klasik, garis, pusat, sekat

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
IMG = os.path.join(ROOT, 'backend', 'data', 'img')
PDF = os.path.join(ROOT, 'Soal', 'TIU Baru')


class _Serial:                                  # 50 serial lama + sisanya gaya soal SKD asli (klasik)
    buat = staticmethod(lambda n: serial.buat(50) + klasik.buat(20) + pusat.buat(50) + sekat.buat(50))   # 70 lama + pusat + sekat; yang lama tidak boleh berubah


class _Matriks:                                 # ikon 50 lama + garis (id lama tetap, soal baru di belakang)
    buat = staticmethod(lambda n: ikon.buat(50) + garis.buat(60))


MATERI = [('tiu07', 'Serial Gambar', _Serial, 170), ('tiu08', 'Ketidaksamaan Gambar', beda, 50),
          ('tiu09', 'Figural 9 Kotak', _Matriks, 110), ('tiu11', 'Figural Abstrak', abstrak, 60)]


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    baru = []
    for kode, judul, mod, n in MATERI:
        if len(sys.argv) > 1 and kode not in sys.argv[1:]:
            continue
        shutil.rmtree(os.path.join(IMG, kode), ignore_errors=True)
        baru.append(kit.buat_materi(kode, judul, mod.buat(n), PDF, IMG))
        print(kode, judul, len(baru[-1]['soal']))
    ids = {m['id'] for m in baru}
    bank['TIU'] = sorted([m for m in bank['TIU'] if m['id'] not in ids] + baru, key=lambda m: m['id'])
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
