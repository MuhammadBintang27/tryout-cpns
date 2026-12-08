"""Generator Figural Garis (tiu30): matriks 3x3 berisi potongan garis sebuah bangun (belah ketupat + salib, persegi + diagonal, segilima, segienam).

Tiap baris (atau kolom) mengikuti satu aturan himpunan garis: kotak ke-3 = kotak 1 dan kotak 2 digabung / dikurangi / diiriskan / "salah satu saja".
Gambar = (('L', ((x1, y1, x2, y2), ...)),) dengan koordinat dalam satuan setengah kotak (y ke bawah).
"""
import math, random
from kit import susun, kunci_acak, tingkat

S = 0.78


def _poligon(n, awal):
    return [(S * math.cos(math.radians(awal + 360 * k / n)), S * math.sin(math.radians(awal + 360 * k / n))) for k in range(n)]


def _sisi(v, nama):
    return [(nama[k], v[k] + v[(k + 1) % len(v)]) for k in range(len(v))]


_belah = [(0, -S), (S, 0), (0, S), (-S, 0)]
_kotak = [(-S, -S), (S, -S), (S, S), (-S, S)]
POOL = {
    'belah ketupat dan salib': _sisi(_belah, ['sisi kanan-atas', 'sisi kanan-bawah', 'sisi kiri-bawah', 'sisi kiri-atas'])
    + [(f'garis {n}', (0, 0) + v) for n, v in zip(['atas', 'kanan', 'bawah', 'kiri'], _belah)],
    'persegi dan diagonal': _sisi(_kotak, ['sisi atas', 'sisi kanan', 'sisi bawah', 'sisi kiri'])
    + [(f'garis miring {n}', (0, 0) + v) for n, v in zip(['kiri-atas', 'kanan-atas', 'kanan-bawah', 'kiri-bawah'], _kotak)],
    'segilima': _sisi(_poligon(5, -90), ['sisi kanan-atas', 'sisi kanan', 'sisi bawah', 'sisi kiri', 'sisi kiri-atas']),
    'segienam': _sisi(_poligon(6, -60), ['sisi kanan-atas', 'sisi kanan-bawah', 'sisi bawah', 'sisi kiri-bawah', 'sisi kiri-atas', 'sisi atas']),
}

OP = {
    'gabung': (lambda a, b: a | b, 'Semua garis dari {p} dan {q} digabung menjadi {r}.'),
    'xor': (lambda a, b: a ^ b, 'Garis yang muncul di salah satu dari {p} dan {q} saja dipertahankan; garis yang muncul di keduanya hilang.'),
    'kurang': (lambda a, b: a - b, 'Garis {p} dikurangi garis {q}: garis yang ada di {q} dihapus dari {p}.'),
    'irisan': (lambda a, b: a & b, 'Hanya garis yang muncul di {p} sekaligus {q} yang dipertahankan.'),
}
URUT = {'baris': ('kotak kiri', 'kotak tengah', 'kotak kanan'), 'kolom': ('kotak atas', 'kotak tengah', 'kotak bawah')}


def figur(pool, himp):
    return (('L', tuple(tuple(round(x, 3) for x in POOL[pool][i][1]) for i in sorted(himp))),)


def nama(pool, himp):
    return ', '.join(POOL[pool][i][0] for i in sorted(himp)) or 'tanpa garis'


def spec(rng, huruf, sulit=False):
    pool = rng.choice(list(POOL))
    n = len(POOL[pool])
    op = rng.choice(list(OP))
    arah = rng.choice(['baris', 'kolom'])
    f = OP[op][0]
    grid = []
    for _ in range(3):
        a = frozenset(rng.sample(range(n), rng.randint(2, max(2, n - 2))))
        b = frozenset(rng.sample(range(n), rng.randint(2, max(2, n - 2))))
        c = f(a, b)
        if not c or c in (a, b) or a == b:
            return None
        grid.append((a, b, c))
    sel = [[None] * 3 for _ in range(3)]
    for r, tri in enumerate(grid):
        for k in range(3):
            if arah == 'baris':
                sel[r][k] = tri[k]
            else:
                sel[k][r] = tri[k]
    flat = [sel[r][c] for r in range(3) for c in range(3)]
    if len(set(flat)) < 7:
        return None
    benar = grid[2][2]
    kand = []                                   # (himpunan, sebab)
    for o, (g, _) in OP.items():
        if o != op:
            kand.append((g(*grid[2][:2]), f'memakai aturan lain ({o.replace("xor", "salah satu saja")})'))
    rng.shuffle(kand)
    kand = kand[:2]
    tmb = list(range(n))
    rng.shuffle(tmb)
    for i in tmb:
        if i in benar:
            kand.append((benar - {i}, f'kurang satu garis ({POOL[pool][i][0]} ikut hilang)'))
        else:
            kand.append((benar | {i}, f'kelebihan satu garis ({POOL[pool][i][0]} seharusnya tidak ada)'))
    salah, lihat = [], {benar}
    for h, why in kand:
        if h and h not in lihat:
            lihat.add(h)
            salah.append((h, why))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, benar, salah)
    p, q, r = URUT[arah]
    a, b, c = grid[2]
    baris = []
    for j, (h, why) in enumerate(daftar):
        baris.append(['ABCDE'[j], nama(pool, h), 'Memenuhi aturan di atas.' if why is None else why.capitalize() + '.', 'Tepat' if why is None else 'Salah'])
    arah_tampil = 'baris' if arah == 'baris' else 'kolom'
    return {
        'layout': 'matriks',
        'skor': n + {'gabung': 0, 'irisan': 1, 'kurang': 2, 'xor': 3}[op] + (arah == 'kolom') + sum(map(len, flat)) / 9, 'instruksi': 'Perhatikan pola pada matriks 3 x 3 berikut, lalu tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': [figur(pool, h) for h in flat], 'opsi': [figur(pool, h) for h, _ in daftar], 'kunci': huruf,
        'sig': (pool, op, arah, tuple(flat)),
        'bahas': {
            'ringkas': f'Kotak ke-9 berisi {nama(pool, benar)}.',
            'aturan': f'Gambar tersusun dari garis-garis {pool}. Setiap {arah_tampil} mengikuti aturan yang sama.',
            'poin': [OP[op][1].format(p=p, q=q, r=r),
                     f'Terapkan pada {arah_tampil} ke-3: {p} memuat {nama(pool, a)}; {q} memuat {nama(pool, b)}. Hasilnya ({r}): {nama(pool, c)}.'],
            'tabel': (['Pilihan', 'Isi gambar', 'Pengecekan', 'Hasil'], baris, [0.8, 3.2, 3.0, 0.9], ('baris', 'ABCDE'.index(huruf))),
            'jebakan': ['pilihan yang salah biasanya hanya kurang atau kelebihan satu garis, atau memakai aturan yang berbeda; cocokkan garis satu per satu.'],
        },
    }


def buat(n, seed=61):
    rng = random.Random(seed)
    kunci = kunci_acak(rng, n)
    out, sigs = [], set()
    while len(out) < n:
        sp = spec(rng, kunci[len(out)], len(out) % 2 == 1)
        if sp and sp['sig'] not in sigs:
            sigs.add(sp['sig'])
            out.append(sp)
    return tingkat(out)
