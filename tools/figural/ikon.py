"""Generator Figural Matriks Ikon (tiu09): matriks 3x3 bergambar (sektor lingkaran, hati, batang berpola, salib berkisi).

Tiap atribut gambar (jumlah, warna, pola, putaran, ukuran) mengikuti aturan baris/kolom/diagonal; kotak ke-9 dicari.
"""
import itertools, random
from kit import susun, kunci_acak
from matriks import RUMUS

SEKTOR = {0: (0,), 1: (0, 1), 2: (0, 1, 2)}
SEKTOR_N = ['satu sektor', 'dua sektor berdampingan', 'tiga sektor']
PUTAR_N = ['tanpa putaran (0 derajat)', 'diputar 90 derajat searah jarum jam', 'diputar 180 derajat']
UK_N = ['kecil', 'sedang', 'besar']
POLA_N = {'putih': 'polos putih', 'hitam': 'hitam penuh', 'garis': 'arsir garis', 'kisi': 'arsir kisi'}
INTI_N = {'tanpa': 'tanpa titik', 'hitam': 'titik hitam', 'putih': 'titik putih'}

# tipe -> {atribut: (nilai, judul, fungsi nama)}
TIPE = {
    'sektor': {'pola': ([0, 1, 2], 'Jumlah sektor', lambda v: SEKTOR_N[v]),
               'putar': ([0, 1, 2], 'Putaran', lambda v: PUTAR_N[v]),
               'inti': (['tanpa', 'hitam', 'putih'], 'Titik di pusat', lambda v: INTI_N[v])},
    'hati': {'jumlah': ([1, 2, 3], 'Jumlah hati', lambda v: f'{v} hati'),
             'isi': (['hitam', 'putih', 'abu-abu'], 'Warna hati', lambda v: v),
             'ukuran': ([0, 1, 2], 'Ukuran hati', lambda v: UK_N[v])},
    'batang': {'kiri': (['putih', 'hitam', 'garis'], 'Pola bagian pertama', lambda v: POLA_N[v]),
               'kanan': (['putih', 'hitam', 'garis'], 'Pola bagian kedua', lambda v: POLA_N[v]),
               'panjang': ([0, 1, 2], 'Panjang batang', lambda v: ['pendek', 'sedang', 'panjang'][v])},
    'salib': {'pola': (['putih', 'hitam', 'garis', 'kisi'], 'Pola salib', lambda v: POLA_N[v]),
              'ukuran': ([0, 1, 2], 'Ukuran salib', lambda v: UK_N[v]),
              'inti': (['tanpa', 'hitam', 'putih'], 'Titik di pusat', lambda v: INTI_N[v])},
}
BGN = ['segitiga', 'persegi', 'segilima', 'segienam', 'belah ketupat']
TIPE['susun'] = {'luar': (BGN, 'Bangun luar', lambda v: v),
                 'pl': (['putih', 'garis', 'kisi', 'hitam'], 'Pola bangun luar', lambda v: POLA_N[v]),
                 'dalam': (BGN, 'Bangun dalam', lambda v: v),
                 'pd': (['putih', 'hitam', 'garis'], 'Pola bangun dalam', lambda v: POLA_N[v]),
                 'sat': ([0, 1, 2, 3], 'Titik di sudut', lambda v: f'{v} titik' if v else 'tanpa titik'),
                 'rot': ([0, 20, 40], 'Putaran bangun dalam', lambda v: f'putar {v} derajat')}
HATI_POS = {1: [(0, 0)], 2: [(-0.45, 0), (0.45, 0)], 3: [(-0.45, 0.38), (0.45, 0.38), (0, -0.42)]}


def figur(tipe, c):
    if tipe == 'sektor':
        return (('Q', tuple(sorted((q + c['putar']) % 4 for q in SEKTOR[c['pola']])), c['inti']),)
    if tipe == 'hati':
        uk = [0.26, 0.3, 0.35][c['ukuran']]
        return tuple(sorted(('H', c['isi'], uk, dx, dy) for dx, dy in HATI_POS[c['jumlah']]))
    if tipe == 'batang':
        return (('B', c['kiri'], c['kanan'], [0.5, 0.7, 0.9][c['panjang']], c['tegak']),)
    if tipe == 'susun':
        return (('N', c['luar'], c['pl'], c['dalam'], c['pd'], c['sat'], c['rot']),)
    return (('X', c['pola'], [0.5, 0.7, 0.9][c['ukuran']], c['inti']),)


def nama(tipe, c, aktif):
    return ', '.join(TIPE[tipe][a][2](c[a]) for a in aktif)


def spec(rng, huruf, sulit=False):
    tipe = rng.choice(list(TIPE) + ['susun'] * 3)
    attr = TIPE[tipe]
    semua = list(attr)
    aktif = (rng.sample(semua, 5) if sulit else rng.sample(semua, 3)) if tipe == 'susun' else semua if sulit else rng.sample(semua, 2)
    dom = {a: rng.sample(attr[a][0], 3) for a in semua}
    rum = {a: rng.choice(['diag', 'anti', 'baris', 'kolom']) for a in aktif}
    while sum(v in ('diag', 'anti') for v in rum.values()) < (2 if sulit else 1):
        rum[rng.choice(aktif)] = rng.choice(['diag', 'anti'])
    tetap = {a: dom[a][0] for a in semua if a not in aktif}
    tetap['tegak'] = rng.random() < 0.5

    def sel(r, c, ganti=None):
        s = dict(tetap)
        for a in aktif:
            s[a] = dom[a][RUMUS[rum[a]](r, c)]
        s.update(ganti or {})
        return s

    benar = sel(2, 2)
    kand = [({a: v}, a, v) for a in aktif for v in dom[a] if v != benar[a]]
    rng.shuffle(kand)
    salah, lihat = [], {figur(tipe, benar)}
    for g, a, v in kand:
        s = sel(2, 2, g)
        if figur(tipe, s) not in lihat:
            lihat.add(figur(tipe, s))
            salah.append((s, [(a, v)]))
    for (g1, a1, v1), (g2, a2, v2) in itertools.combinations(kand, 2):
        if len(salah) >= 4:
            break
        if a1 != a2:
            s = sel(2, 2, {**g1, **g2})
            if figur(tipe, s) not in lihat:
                lihat.add(figur(tipe, s))
                salah.append((s, [(a1, v1), (a2, v2)]))
    rng.shuffle(salah)
    salah = salah[:4]
    if len(salah) < 4:
        return None
    soal = [figur(tipe, sel(r, c)) for r in range(3) for c in range(3)]
    if len(set(soal)) < 5:                      # matriks terlalu monoton
        return None
    daftar = susun(rng, huruf, benar, salah)
    poin = []
    for a in aktif:
        d = [attr[a][2](x) for x in dom[a]]
        j = attr[a][1]
        r = rum[a]
        if r in ('diag', 'anti'):
            poin.append(f'{j}: setiap baris dan setiap kolom memuat {d[0]}, {d[1]}, dan {d[2]} masing-masing satu kali.')
        elif r == 'baris':
            poin.append(f'{j}: sama dalam satu baris; baris 1 {d[0]}, baris 2 {d[1]}, baris 3 {d[2]}.')
        else:
            poin.append(f'{j}: sama dalam satu kolom; kolom 1 {d[0]}, kolom 2 {d[1]}, kolom 3 {d[2]}.')
    baris = []
    for j, (s, d) in enumerate(daftar):
        if d is None:
            baris.append(['ABCDE'[j], nama(tipe, s, aktif), 'Memenuhi semua aturan di atas.', 'Tepat'])
        else:
            ket = '; '.join(f'{attr[a][1].lower()} salah ({attr[a][2](v)}), seharusnya {attr[a][2](benar[a])}' for a, v in d)
            baris.append(['ABCDE'[j], nama(tipe, s, aktif), ket.capitalize() + '.', 'Salah'])
    return {
        'layout': 'matriks', 'instruksi': 'Perhatikan pola pada matriks 3 x 3 berikut, lalu tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [figur(tipe, s) for s, _ in daftar], 'kunci': huruf, 'sig': (tipe, tuple(sorted(rum.items())), tuple(soal)),
        'bahas': {
            'ringkas': f'Kotak ke-9 adalah {nama(tipe, benar, aktif)}.',
            'aturan': 'Pola: tiap ciri gambar mengikuti aturan baris dan kolom berikut.',
            'poin': poin,
            'tabel': (['Pilihan', 'Isi gambar', 'Pengecekan', 'Hasil'], baris, [0.8, 2.6, 3.2, 0.9], ('baris', 'ABCDE'.index(huruf))),
            'jebakan': ['pilihan yang salah biasanya hanya keliru pada satu ciri sehingga sekilas terlihat benar; periksa ciri satu per satu.'],
        },
    }


def buat(n, seed=41):
    rng = random.Random(seed)
    kunci = kunci_acak(rng, n)
    out, sigs = [], set()
    while len(out) < n:
        sp = spec(rng, kunci[len(out)], len(out) % 2 == 1)
        if sp and sp['sig'] not in sigs:
            sigs.add(sp['sig'])
            out.append(sp)
    return out
