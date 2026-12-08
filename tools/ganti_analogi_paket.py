"""Ganti soal materi yang `tryout: false` (Analogi Kata, tiu12) di paket try out tetap (laravel/resources/paket.json)
dengan soal TIU lain yang tingkatnya sama dan belum dipakai paket mana pun (paket tetap tidak boleh berbagi soal).
Posisi soal di paket dipertahankan. Pengganti diambil bergiliran dari materi baru (Deret Tabel, Soal Cerita Usia, ...).

    python tools/ganti_analogi_paket.py
Aman dijalankan ulang. PERHATIAN: `go run ./cmd/exportpaket` tidak tahu penanda tryout, jadi mengekspor ulang paket.json
akan mengembalikan soal Analogi Kata; jalankan skrip ini lagi setelahnya.
"""
import json, os, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
PAKET = os.path.join(ROOT, 'laravel', 'resources', 'paket.json')
r = random.Random(2031)
CALON = ('tiu24', 'tiu25', 'tiu29', 'tiu07')  # sumber pengganti; urutan = giliran


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    with open(PAKET, encoding='utf-8') as fh:
        pk = json.load(fh)
    info = {q['id']: (m['id'], q.get('level')) for k in bank.values() for m in k for q in m['soal']}
    keluar = {m['id'] for m in bank['TIU'] if m.get('tryout') is False}
    dipakai = {i for ids in pk['paket'].values() for i in ids}
    bebas = {m: {} for m in CALON}
    for m in bank['TIU']:
        if m['id'] in CALON:
            for q in m['soal']:
                if q['id'] not in dipakai:
                    bebas[m['id']].setdefault(q.get('level'), []).append(q['id'])
    for v in bebas.values():
        for l in v.values():
            r.shuffle(l)
    giliran, n = 0, 0
    for nomor in sorted(pk['paket'], key=int):
        ids = pk['paket'][nomor]
        for pos, i in enumerate(ids):
            if info[i][0] not in keluar:
                continue
            lv = info[i][1]
            for _ in CALON:  # cari materi berikutnya yang masih punya soal dengan tingkat itu
                m = CALON[giliran % len(CALON)]
                giliran += 1
                if bebas[m].get(lv):
                    ids[pos] = bebas[m][lv].pop()
                    n += 1
                    break
            else:
                raise SystemExit(f'tidak ada pengganti untuk {i} (tingkat {lv})')
    for nomor, ids in pk['paket'].items():
        assert len(ids) == 110 and len(set(ids)) == 110, nomor
        assert sum(info[i][0] in keluar for i in ids) == 0, nomor
    semua = [i for ids in pk['paket'].values() for i in ids]
    assert len(semua) == len(set(semua)), 'ada soal berulang antar paket'
    with open(PAKET, 'w', encoding='utf-8') as fh:
        json.dump(pk, fh, ensure_ascii=False, separators=(',', ':'))
    print(f'{n} soal diganti')


if __name__ == '__main__':
    main()
