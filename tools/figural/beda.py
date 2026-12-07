"""Generator Ketidaksamaan Gambar (tiu08): satu dari lima gambar tidak memenuhi pola yang sama."""
import random
from kit import BENTUK, susun, kunci_acak

SLOT4 = [(-0.47, -0.47), (0.47, -0.47), (-0.47, 0.47), (0.47, 0.47)]
SLOT6 = [(-0.62, -0.5), (0, -0.5), (0.62, -0.5), (-0.62, 0.5), (0, 0.5), (0.62, 0.5)]
TIPE = list(BENTUK)


def inv(items):
    d = {'sisi': sum(BENTUK[b] for b, _ in items), 'hitam': sum(1 for _, f in items if f == 'hitam')}
    for t in TIPE:
        d['n_' + t] = sum(1 for b, _ in items if b == t)
    return d


def acak_item(rng, n=4):
    return [(rng.choice(TIPE), rng.choice(['hitam', 'putih'])) for _ in range(n)]


def figur(items, rng):
    ss = list(items)
    rng.shuffle(ss)
    return tuple(sorted(('S', b, f, rng.choice([0, 0, 15, 30, 45, 60]), 0.5 if len(ss) == 6 else 0.62, dx, dy) for (b, f), (dx, dy) in zip(ss, SLOT6 if len(ss) == 6 else SLOT4)))


def rincian(aturan, items):
    if aturan == 'sisi':
        return ' + '.join(str(BENTUK[b]) for b, _ in sorted(items, key=lambda x: BENTUK[x[0]])), sum(BENTUK[b] for b, _ in items)
    if aturan == 'hitam':
        h = [b for b, f in items if f == 'hitam']
        return (', '.join(h) if h else 'tidak ada'), len(h)
    t = aturan[2:]
    return f'{t}: {sum(1 for b, _ in items if b == t)} dari {len(items)} bangun', sum(1 for b, _ in items if b == t)


def buat_spec(rng, huruf, sulit=False):
    aturan = rng.choice(['sisi', 'sisi', 'hitam', 'n_' + rng.choice(TIPE)])
    N = 6 if sulit else 4
    V = {'sisi': rng.choice([25, 26, 27, 28, 29] if sulit else [15, 16, 17, 18, 19]), 'hitam': rng.choice([2, 3, 4] if sulit else [1, 2, 3])}.get(aturan, rng.choice([1, 2, 3] if sulit else [1, 2]))

    def sampel(target=None, tidak=None):
        for _ in range(4000):
            it = acak_item(rng, N)
            v = inv(it)[aturan]
            if (target is not None and v == target) or (tidak is not None and v != tidak and abs(v - tidak) <= 2):
                return it

    normal = []
    for _ in range(4):
        it = sampel(target=V)
        if it is None or any(sorted(it) == sorted(x) for x in normal):
            return None
        normal.append(it)
    ganjil = sampel(tidak=V)
    if ganjil is None:
        return None
    idx = 'ABCDE'.index(huruf)
    semua = normal[:idx] + [ganjil] + normal[idx:]
    for nama in inv(semua[0]):                      # jangan ada pola lain yang menunjuk gambar lain
        vals = [inv(x)[nama] for x in semua]
        for v in set(vals):
            if vals.count(v) == 4 and [i for i, y in enumerate(vals) if y != v] != [idx]:
                return None
    figs = [figur(x, rng) for x in semua]
    if len(set(figs)) < 5:
        return None
    baris = []
    for j, it in enumerate(semua):
        r, n = rincian(aturan, it)
        baris.append(['ABCDE'[j], r, n, 'Beda' if j == idx else 'Sama'])
    judul = {'sisi': ('jumlah seluruh sisi', f'Jumlah seluruh sisi bangun dalam satu gambar selalu {V}.',
                      ['Hitung sisi tiap bangun (segitiga 3, persegi 4, segilima 5, segienam 6). Warna bangun hitam atau putih tidak berpengaruh.',
                       'Jumlahkan sisi semua bangun dalam satu gambar.', f'Empat gambar berjumlah {V}, satu gambar berbeda.'],
                      ['warna bangun diacak dan tidak termasuk pola; yang tetap hanyalah jumlah seluruh sisi.',
                       'jenis bangun penyusun tiap gambar berbeda-beda, tetapi totalnya sama.']),
             'hitam': ('banyak bangun hitam', f'Setiap gambar memuat tepat {V} bangun berwarna hitam.',
                       ['Hitung bangun yang berwarna hitam pada tiap gambar; jenis bangun dan letaknya tidak berpengaruh.',
                        f'Empat gambar memuat {V} bangun hitam, satu gambar berbeda.'],
                       ['jenis bangun dan letaknya diacak; yang tetap hanyalah banyaknya bangun hitam.',
                        'jumlah sisi total tiap gambar berbeda-beda sehingga bukan pola.'])}.get(aturan)
    if judul is None:
        t = aturan[2:]
        judul = (f'banyak {t}', f'Setiap gambar memuat tepat {V} bangun {t}.',
                 [f'Hitung banyak {t} pada tiap gambar; warna dan letaknya tidak berpengaruh.',
                  f'Empat gambar memuat {V} {t}, satu gambar berbeda.'],
                 [f'warna dan letak bangun diacak; yang tetap hanyalah banyaknya {t}.', 'bangun lain yang menyertai berbeda-beda sehingga bukan pola.'])
    return {
        'layout': 'beda',
        'instruksi': 'Di antara lima pilihan gambar berikut, tentukan satu gambar yang tidak memiliki kesamaan pola dengan empat gambar lainnya.',
        'opsi': figs, 'soal': [], 'kunci': huruf, 'sig': (aturan, V, tuple(figs)),
        'bahas': {
            'ringkas': f'Gambar {huruf} tidak sama dengan keempat gambar lainnya ({judul[0]}).',
            'aturan': 'Pola: ' + judul[1],
            'poin': judul[2],
            'tabel': (['Gambar', 'Rincian', 'Nilai', 'Hasil'], baris, [0.8, 3, 1, 1], ('baris', idx)),
            'jebakan': judul[3],
        },
    }


def buat(n, seed=11):
    rng = random.Random(seed)
    kunci = kunci_acak(rng, n)
    out, sigs = [], set()
    while len(out) < n:
        sp = buat_spec(rng, kunci[len(out)], len(out) % 2 == 1)
        if sp and sp['sig'] not in sigs:
            sigs.add(sp['sig'])
            out.append(sp)
    return out
