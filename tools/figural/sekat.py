"""Generator Serial Persegi Bersekat (tiu32): persegi dalam persegi dengan dua diagonal; petak hitam di cincin luar dan di segitiga dalam berpindah sisi.

Sektor 0 atas, 1 kanan, 2 bawah, 3 kiri (searah jarum jam). Gambar = (('P', 'hitam', titik)..., ('L', garis)); petak hitam digambar lebih dulu.
"""
import random
from kit import susun, kunci_acak, tingkat

A, B = 0.78, 0.39
SEK = ['atas', 'kanan', 'bawah', 'kiri']
LUAR = [(-A, -A), (A, -A), (B, -B), (-B, -B)]
DALAM = [(0, 0), (-B, -B), (B, -B)]


def putar(pts, k):
    for _ in range(k):
        pts = [(-y, x) for x, y in pts]
    return tuple((round(x, 3), round(y, 3)) for x, y in pts)


def figur(luar, dalam):
    pr = [('P', 'hitam', putar(LUAR, k)) for k in sorted(luar)] + [('P', 'hitam', putar(DALAM, k)) for k in sorted(dalam)]
    g = [(-A, -A, A, -A), (A, -A, A, A), (A, A, -A, A), (-A, A, -A, -A), (-B, -B, B, -B), (B, -B, B, B), (B, B, -B, B), (-B, B, -B, -B),
         (-A, -A, A, A), (A, -A, -A, A)]
    return tuple(pr) + (('L', tuple(g)),)


def nama(h):
    return ' dan '.join(SEK[k] for k in sorted(h)) or 'tidak ada'


def geser(h, s):
    return frozenset((k + s) % 4 for k in h)


def spec(rng, huruf, sulit=False):
    def awal():
        k = rng.randrange(4)
        return frozenset([k]) if rng.random() < 0.6 else frozenset([k, (k + 1) % 4])
    L0, D0 = awal(), awal()
    sl, sd = rng.choice([1, 1, -1, 2, 3]), rng.choice([1, -1, 2, 3, 0])
    if sl == sd or (sd == 0 and rng.random() < 0.5):
        return None
    st = lambda i: (geser(L0, sl * i), geser(D0, sd * i))
    benar = st(4)
    kand = []
    for i, sebab in ((3, 'masih sama dengan gambar ke-4'), (5, 'terlalu maju satu langkah (itu gambar ke-6)'), (2, 'mundur (itu gambar ke-3)')):
        kand.append(((st(i)[0], benar[1]), f'cincin luar salah ({sebab})'))
        kand.append(((benar[0], st(i)[1]), f'segitiga dalam salah ({sebab})'))
        kand.append((st(i), f'keduanya salah ({sebab})'))
    kand.append(((geser(L0, -sl * 4), benar[1]), 'cincin luar bergerak ke arah yang berlawanan'))
    kand.append(((benar[0], geser(D0, -sd * 4)), 'segitiga dalam bergerak ke arah yang berlawanan'))
    kand.append(((benar[1], benar[0]), 'bagian hitam luar dan dalam tertukar'))
    rng.shuffle(kand)
    salah, lihat = [], {figur(*benar)}
    for h, why in kand:
        if figur(*h) not in lihat:
            lihat.add(figur(*h))
            salah.append((h, why))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, benar, salah)
    gerak = lambda s: 'tidak berpindah (tetap)' if s == 0 else f'berpindah {abs(s) if abs(s) < 3 else 1} sisi {"searah" if (s > 0) == (abs(s) < 3) else "berlawanan arah"} jarum jam setiap langkah'
    return {
        'layout': 'seri',
        'skor': {0: 0, 1: 1, -1: 2, 2: 2, 3: 2}[sl] + {0: 0, 1: 1, -1: 2, 2: 2, 3: 2}[sd] + len(L0) + len(D0), 'instruksi': 'Perhatikan rangkaian gambar berikut dan tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': [figur(*st(i)) for i in range(4)], 'opsi': [figur(*h) for h, _ in daftar], 'kunci': huruf,
        'sig': (tuple(sorted(L0)), tuple(sorted(D0)), sl, sd),
        'bahas': {
            'ringkas': 'Gambar ke-5 mengikuti perpindahan bagian hitam di cincin luar dan di segitiga dalam.',
            'aturan': 'Ada 2 pola yang berjalan bersamaan. Urutan sisi searah jarum jam: atas, kanan, bawah, kiri.',
            'poin': [f'Bagian hitam di cincin luar (bidang antara dua persegi) {gerak(sl)}.', f'Bagian hitam di segitiga dalam {gerak(sd)}.'],
            'tabel': (['Pola', 'Gambar 1', 'Gambar 2', 'Gambar 3', 'Gambar 4', 'Gambar 5 (jawaban)'],
                      [['Hitam di cincin luar'] + [nama(st(i)[0]) for i in range(5)], ['Hitam di segitiga dalam'] + [nama(st(i)[1]) for i in range(5)]],
                      [1.7, 1, 1, 1, 1, 1.3], ('kolom', 5)),
            'jebakan': [f'pilihan {"ABCDE"[j]}, {t}.' for j, (_, t) in enumerate(daftar) if t],
        },
    }


def buat(n, seed=83):
    rng = random.Random(seed)
    kunci = kunci_acak(rng, n)
    out, sigs = [], set()
    while len(out) < n:
        sp = spec(rng, kunci[len(out)], len(out) % 2 == 1)
        if sp and sp['sig'] not in sigs:
            sigs.add(sp['sig'])
            out.append(sp)
    return tingkat(out)
