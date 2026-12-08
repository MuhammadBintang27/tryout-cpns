"""[Hasilnya sudah digabung menjadi satu paket tiu24 lewat tools/gabung_part.py; jangan dijalankan ulang: id soal bisa berubah dan tidak cocok lagi dengan paket.json]
Buat materi TIU "Deret Tabel" (tabel 3 kolom, aturan sama di tiap baris, cari x) lalu sisipkan ke backend/data/bank.json.

Jalankan dari d:/CPNS (setelah tools/extract.py, karena extract menulis ulang bank.json):
    python tools/deret_tabel.py
4 level (Mudah, Sedang, Susah, HOTS) x 30 soal = 120 soal, dibagi dua paket (tiu24 dan tiu25 "Part 2") masing-masing 60 soal, tiap paket berisi semua level.
Seed tetap, jadi hasilnya selalu sama. Rangkuman tiu25 ikut tiu24 (backend memakai rangkuman paket dasar untuk judul "(Part 2)").
Setiap soal dicek terhadap SEMUA aturan di pustaka: bila ada aturan lain yang cocok dengan baris lengkap tetapi
memberi nilai x berbeda, soal dibuang (jawaban tidak ambigu). Aman dijalankan ulang (materi tiu24 diganti).
"""
import json, os, random
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
PAKET = [('tiu24', 'Deret Tabel'), ('tiu25', 'Deret Tabel (Part 2)')]
PER_LEVEL = 30  # per level untuk kedua paket; tiap paket mendapat separuhnya
r = random.Random(2029)


def ks(fmt, rng):
    return [fmt.format(k=k, a='{a}', b='{b}') for k in rng]


# level -> (aturan, rentang angka, jumlah baris, peluang x di kolom 3)
ATURAN = {
    'Mudah': ['{a} + {b}', '{a} - {b}', '{a} × {b}'] + ks('{{a}} + {{b}} + {k}', range(1, 6)) + ks('{{a}} + {{b}} - {k}', range(1, 5)),
    'Sedang': ['2 × {a} + {b}', '{a} + 2 × {b}', '2 × {a} - {b}', '3 × {a} + {b}', '{a} + 3 × {b}',
               '{a} × {b} + {a}', '{a} × {b} - {a}', '{a} × {b} + {b}', '{a} × {b} - {b}', '2 × ({a} + {b})', '3 × ({a} + {b})',
               '2 × ({a} - {b})'] + ks('{{a}} × {{b}} + {k}', range(4, 10)) + ks('{{a}} × {{b}} - {k}', range(4, 10)),
    'Susah': ['{a}² + {b}', '{a}² - {b}', '{b}² + {a}', '{b}² - {a}', '{a}² + {b}²', '{a} × {b} + ({a} - {b})',
              '{a} × {b} - ({a} - {b})', '{a} × {b} + ({a} + {b})', '{a} × {b} - ({a} + {b})', '2 × {a} × {b} - {a}',
              '2 × {a} × {b} + {b}', '{a}² + 2 × {b}', '2 × {a}² - {b}'],
    'HOTS': ['{a}² - {b}²', '({a} + {b})²', '({a} - {b})²', '({a} + {b})² - {a} × {b}', '{a}² + {b}² + {a} × {b}', '{a}² × {b}',
             '{a} × {b}² - {a}', '{a}³ - {b}', '{a}³ + {b}²', '{a}³ + {b}', '{b}³ - {a}', '{a}³ - {b}²', '{a}³ + {a} × {b}', '{b}³ + {a}²', '{a} × {b} × ({a} - {b})', '({a} + {b}) × ({a} - {b}) + {a}'],
}
PUSTAKA = [t for ts in ATURAN.values() for t in ts]
CFG = {'Mudah': ((2, 12), 3, 1.0), 'Sedang': ((2, 12), 3, 1.0), 'Susah': ((2, 12), 4, 0.6), 'HOTS': ((2, 9), 4, 0.6)}


def ev(t, a, b):
    """Nilai aturan t untuk (a, b); None bila bukan bilangan bulat positif."""
    v = eval(t.format(a=a, b=b).replace('×', '*').replace('²', '**2').replace('³', '**3'))
    return v if isinstance(v, int) and v >= 1 else None


def rumus(t):
    return 'K3 = ' + t.format(a='K1', b='K2')


def cari(t, baris, kol):
    """Nilai x yang membuat baris (dengan sel `kol` tak diketahui) cocok dengan aturan t; himpunan semua solusi 1..200."""
    a, b, c = baris
    out = set()
    for x in range(1, 201):
        aa, bb = (x, b) if kol == 0 else (a, x) if kol == 1 else (a, b)
        if ev(t, aa, bb) == (c if kol < 2 else x):
            out.add(x)
    return out


def sel(t, baris, kol):
    """Himpunan nilai sel tak diketahui menurut aturan t; kol 2 = hitung langsung."""
    if kol == 2:
        v = ev(t, baris[0], baris[1])
        return {v} if v else set()
    return cari(t, baris, kol)


def buat_soal(level, no):
    (lo, hi), n_baris, p3 = CFG[level]
    while True:
        t = r.choice(ATURAN[level])
        tab = [(r.randint(lo, hi), r.randint(lo, hi)) for _ in range(n_baris)]
        if len(set(tab)) < n_baris:
            continue
        tab = [(a, b, ev(t, a, b)) for a, b in tab]
        if any(c is None for _, _, c in tab) or len({c for _, _, c in tab}) < n_baris:
            continue
        kol = 2 if r.random() < p3 else r.choice([0, 1])
        bx = r.randrange(n_baris)
        ans = tab[bx][kol]
        lengkap = [x for i, x in enumerate(tab) if i != bx]
        target = tab[bx]
        # aturan lain yang cocok dengan semua baris lengkap tidak boleh memberi x berbeda
        fit, tidak = [], []
        for u in PUSTAKA:
            if all(ev(u, a, b) == c for a, b, c in lengkap):
                fit.append(u)
            else:
                tidak.append(u)
        if ans > (999 if kol == 2 else 200):
            continue
        if any(not sel(u, target, kol) <= {ans} for u in fit) or sel(t, target, kol) != {ans}:
            continue
        # pengecoh dari aturan yang salah
        pengecoh = {}
        for u in tidak:
            s = sel(u, target, kol)
            if len(s) == 1 and (v := next(iter(s))) != ans and v not in pengecoh:
                pengecoh[v] = u
        if len(pengecoh) < 4:
            continue
        dekat = sorted(pengecoh, key=lambda v: abs(v - ans))[:8]  # pengecoh yang masuk akal: nilai terdekat dengan jawaban
        pilih = r.sample(dekat, 4)
        opsi = sorted(pilih + [ans])
        return tampil(t, tab, bx, kol, ans, opsi, {v: pengecoh[v] for v in pilih})


def tips(t, lengkap):
    """Cara menemukan pola dari baris lengkap: bandingkan K3 dengan K1+K2 / K1×K2 (/ kuadrat), lihat apakah selisihnya tetap."""
    basis = [('K1 + K2', lambda a, b: a + b), ('K1 × K2', lambda a, b: a * b)]
    if '²' in t or '³' in t:
        basis.append(('K1²', lambda a, b: a * a))
        basis.append(('K1² + K2²', lambda a, b: a * a + b * b))
    if '³' in t:
        basis += [('K1³', lambda a, b: a ** 3), ('K2³', lambda a, b: b ** 3)]
    def sebaran(x):
        d = [c - x[1](a, b) for a, b, c in lengkap]
        return max(d) - min(d), sum(map(abs, d))

    nama, f = min(basis, key=sebaran)
    sel = [c - f(a, b) for a, b, c in lengkap]
    ds = ', '.join(f'{d:+d}'.replace('+0', '0') for d in sel)
    if len(set(sel)) == 1:
        simpul = (f'selisihnya sama di setiap baris, jadi sisanya hanya angka tetap ({sel[0]:+d}).' if sel[0] else
                  'selisihnya 0, jadi aturannya persis seperti itu.')
    else:
        simpul = 'selisihnya berubah-ubah, artinya ada suku K1 atau K2 (atau kuadratnya) yang ikut ditambah/dikurangi.'
    return ('Tips: 1) Pada baris yang lengkap, coba dulu K1 + K2, K1 - K2, dan K1 × K2. 2) Lihat selisihnya dengan K3. '
            '3) Selisih tetap berarti ada angka tambahan; selisih berubah berarti ada suku K1/K2. '
            '4) Uji aturan di baris lain sebelum dipakai.\n'
            f'Contoh pada soal ini: K3 dikurangi {nama} → {ds}; {simpul}\n')


def tampil(t, tab, bx, kol, ans, opsi, pengecoh, sid='?'):
    baris = []
    for i, row in enumerate(tab):
        cells = [str(v) for v in row]
        if i == bx:
            cells[kol] = 'x'
        baris.append('| ' + ' | '.join(cells) + ' |')
    teks = ('Perhatikan tabel berikut! Bilangan pada tabel disusun dengan aturan yang sama pada setiap baris.\n\n|   |   |   |\n|:-:|:-:|:-:|\n'
            + '\n'.join(baris) + '\n\nNilai x yang tepat adalah ...\n\n' + '\n'.join(f'{"ABCDE"[i]}. {v}' for i, v in enumerate(opsi)))
    a, b, c = tab[bx]
    langkah = []
    nb = 0
    for i, (a_, b_, c_) in enumerate(tab):
        if i == bx:
            continue
        nb += 1
        langkah.append(f'Baris {i + 1}: {t.format(a=a_, b=b_)} = {c_}')
    ca, cb = ('x' if kol == 0 else a), ('x' if kol == 1 else b)
    if kol == 2:
        akhir = f'Baris {bx + 1}: {t.format(a=a, b=b)} = {ans}, jadi x = {ans}.'
    else:
        akhir = f'Baris {bx + 1}: {t.format(a=ca, b=cb)} = {c}, sehingga x = {ans}.'
    bahas = ('Konsep: Tabel tiga kolom: temukan aturan yang sama pada setiap baris dari baris yang lengkap, lalu pakai pada baris yang memuat x.\n\n'
             'Pembahasan:\n1. Pola: ' + rumus(t) + '.\n2. Cek: ' + '; '.join(langkah) + '.\n3. ' + akhir + '\n'
             + tips(t, [x for i, x in enumerate(tab) if i != bx])
             + ''.join(f'Jebakan: nilai {v} muncul bila memakai {rumus(u)}.\n' for v, u in sorted(pengecoh.items()))
             + f'\nJawaban: {"ABCDE"[opsi.index(ans)]}. {ans}')
    return {'id': sid, 'teks': teks, 'bahas': bahas, 'kunci': 'ABCDE'[opsi.index(ans)]}


def buat():
    """Dua paket; tiap paket = separuh soal dari setiap level, urut mudah ke sulit."""
    bagian = [[] for _ in PAKET]
    for level in ATURAN:
        baru = [buat_soal(level, 0) for _ in range(PER_LEVEL)]
        for q in baru:
            q['level'] = {'Susah': 'Sulit', 'HOTS': 'Sulit'}.get(level, level)  # filter level di halaman belajar
        h = PER_LEVEL // len(PAKET)
        for i, b in enumerate(bagian):
            b.extend(baru[i * h:(i + 1) * h])
    for (pid, _), b in zip(PAKET, bagian):
        for n, q in enumerate(b, 1):
            q['id'] = f'{pid}-{n}'
    return bagian


def main():
    bagian = buat()
    semua = [q for b in bagian for q in b]
    assert len(semua) == PER_LEVEL * len(ATURAN)
    assert len({q['teks'] for q in semua}) == len(semua), 'ada soal ganda'
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    ids = {pid for pid, _ in PAKET}
    bank['TIU'] = [m for m in bank['TIU'] if m['id'] not in ids] + [
        {'id': pid, 'judul': judul, 'soal': b, 'kelompok': 'Numerik', 'sub': 'Deret Angka'} for (pid, judul), b in zip(PAKET, bagian)]
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(semua)} soal ditulis ke {sorted(ids)}; sebaran kunci:', dict(sorted(Counter(q['kunci'] for q in semua).items())))


if __name__ == '__main__':
    main()
