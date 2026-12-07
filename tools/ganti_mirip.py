"""Timpa soal yang terlalu mirip dengan PDF sumber memakai versi tulis ulang (tools/ganti/<materi>.py).

Jalankan dari d:/CPNS (setelah twk_md.py / tiu_md.py):  python tools/ganti_mirip.py
Tiap modul tools/ganti/<id materi>.py punya SOAL = {nomor: (stem, benar, [4 salah], kunci, konsep, alasan, mengapa)} untuk TWK,
atau {nomor: (stem, [(opsi, skor) x5 urut A-E], konsep, alasan, penjelasan)} untuk TKP. Aman dijalankan ulang.
"""
import importlib, json, os, pkgutil, random, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
sys.path.insert(0, os.path.join(ROOT, 'tools'))
H = 'ABCDE'


def t(stem, o5, o4, o3, o2, o1, konsep, alasan, s4, s3, s2, s1):
    """Soal TKP: lima opsi ditulis urut skor 5..1 (ACAK=True mengacak posisinya); s4..s1 = alasan skor tiap opsi."""
    return (stem, [(o5, 5), (o4, 4), (o3, 3), (o2, 2), (o1, 1)], konsep, alasan, f'Skor 4: {s4} Skor 3: {s3} Skor 2: {s2} Skor 1: {s1}')


def bangun(kat, kode, n, d, acak=False):
    if kat == 'TWK':
        stem, benar, salah, kunci, konsep, alasan, mengapa = d
        assert len(salah) == 4 and kunci in H, (kode, n)
        if acak:  # posisi jawaban diacak tetap per soal (seed = id), abaikan huruf kunci di data
            opsi = [benar] + salah
            random.Random(f'{kode}-{n}').shuffle(opsi)
            kunci = H[opsi.index(benar)]
        else:
            it = iter(salah)
            opsi = [benar if h == kunci else next(it) for h in H]
        teks = stem + '\n\n' + '\n'.join(f'{h}. {o}' for h, o in zip(H, opsi))
        bahas = f'Konsep: {konsep}\n\nAlasan: {alasan}\n\nMengapa pilihan lain salah: {mengapa}\n\nJawaban: {kunci}. {benar}'
        return {'id': f'{kode}-{n}', 'teks': teks, 'bahas': bahas, 'kunci': kunci}
    stem, opsi, konsep, alasan, jelas = d
    if acak:
        opsi = list(opsi)
        random.Random(f'{kode}-{n}').shuffle(opsi)
    assert len(opsi) == 5 and sorted(s for _, s in opsi) == [1, 2, 3, 4, 5], (kode, n)
    teks = stem + '\n\n' + '\n'.join(f'{h}. {o}' for h, (o, _) in zip(H, opsi))
    bahas = f'Konsep: {konsep}\n\nAlasan skor tertinggi: {alasan}\n\nPenjelasan skor lain: {jelas}'
    return {'id': f'{kode}-{n}', 'teks': teks, 'bahas': bahas, 'skor': {h: s for h, (_, s) in zip(H, opsi)}}


def main():
    bank = json.load(open(BANK, encoding='utf-8'))
    import ganti
    for mod in pkgutil.iter_modules(ganti.__path__):
        kode = mod.name.split('_')[0]  # tkp02_2.py menimpa sebagian tkp02.py
        kat = kode[:3].upper()
        m = importlib.import_module('ganti.' + mod.name)
        data, acak = m.SOAL, getattr(m, 'ACAK', False)
        materi = next(m for m in bank[kat] if m['id'] == kode)
        for n, d in data.items():
            baru = bangun(kat, kode, n, d, acak)
            i = next(i for i, s in enumerate(materi['soal']) if s['id'] == baru['id'])
            materi['soal'][i] = baru
        print(kode, 'diganti', len(data))
    json.dump(bank, open(BANK, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
