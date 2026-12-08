"""Generator Serial Bangun Pusat (tiu31): bangun segi-n dengan bangun kecil di tengah; garis ke sudut bertambah/berkurang, warna pusat berganti.

Gambar = (('L', garis...), ('P', warna, titik...)); urutan primitif dijaga (pusat digambar di atas garis).
"""
import math, random
from kit import susun, kunci_acak, tingkat

R, PUSAT = 0.78, 0.2
NAMA = {5: ['atas', 'kanan-atas', 'kanan-bawah', 'kiri-bawah', 'kiri-atas'],
        6: ['atas', 'kanan-atas', 'kanan-bawah', 'bawah', 'kiri-bawah', 'kiri-atas']}
WARNA = ['hitam', 'putih', 'abu-abu']


def titik(n):
    return [(R * math.cos(math.radians(-90 + 360 * k / n)), R * math.sin(math.radians(-90 + 360 * k / n))) for k in range(n)]


def figur(n, mulai, arah, k, warna):
    v = titik(n)
    garis = [(v[i][0], v[i][1], v[(i + 1) % n][0], v[(i + 1) % n][1]) for i in range(n)]
    garis += [(0, 0, *v[(mulai + arah * j) % n]) for j in range(k)]
    pusat = ((0, -PUSAT), (PUSAT, 0), (0, PUSAT), (-PUSAT, 0))
    return (('L', tuple(tuple(round(x, 3) for x in g) for g in garis)), ('P', warna, pusat))


def banyak(k):
    return f'{k} garis' if k else 'tanpa garis'


def spec(rng, huruf, sulit=False):
    n = rng.choice([5, 6])
    mulai, arah = rng.randrange(n), rng.choice([1, -1])
    naik = rng.random() < 0.5
    d = 1 if naik else -1
    k0 = rng.choice([0, 1]) if naik else rng.choice([n, n - 1])
    siklus = rng.sample(WARNA, 2 if rng.random() < 0.6 else 3)
    o = rng.randrange(len(siklus))
    K = lambda i: k0 + d * i
    W = lambda i: siklus[(o + i) % len(siklus)]
    benar = (K(4), 0, W(4))
    kand = [((K(4), 0, w), f'warna pusat salah ({w}): seharusnya {W(4)}') for w in WARNA if w != W(4)]
    for i, sebab in ((3, 'masih sama dengan gambar ke-4'), (5, 'terlalu maju satu langkah (itu gambar ke-6)'), (2, 'mundur (itu gambar ke-3)')):
        if 0 <= K(i) <= n and K(i) != K(4):
            kand.append(((K(i), 0, W(4)), f'banyak garis salah ({banyak(K(i))}): {sebab}'))
            kand.append(((K(i), 0, W(i)), f'banyak garis dan warna pusat sama-sama salah: {sebab}'))
    if 0 < K(4) < n:
        kand.append(((K(4), 1, W(4)), 'banyak garis benar tetapi garis menyambung dari sudut yang keliru'))
    rng.shuffle(kand)
    salah, lihat = [], {figur(n, mulai, arah, K(4), W(4))}
    for (k, geser, w), why in kand:
        f = figur(n, (mulai + geser) % n, arah, k, w)
        if f not in lihat:
            lihat.add(f)
            salah.append(((k, geser, w), why))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, benar, salah)
    fg = lambda t: figur(n, (mulai + t[1]) % n, arah, t[0], t[2])
    soal = [figur(n, mulai, arah, K(i), W(i)) for i in range(4)]
    awal, ar = NAMA[n][mulai], 'searah' if arah == 1 else 'berlawanan arah'
    cyc = ', '.join(siklus)
    return {
        'layout': 'seri',
        'skor': (n == 6) + (len(siklus) == 3) + (arah == -1) + (not naik) + (k0 in (1, n - 1)), 'instruksi': 'Perhatikan rangkaian gambar berikut dan tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [fg(t) for t, _ in daftar], 'kunci': huruf, 'sig': ('p', n, mulai, arah, d, k0, tuple(siklus), o),
        'bahas': {
            'ringkas': 'Gambar ke-5 mengikuti banyak garis dan warna pusat.',
            'aturan': 'Ada 2 pola yang berjalan bersamaan.',
            'poin': [f'Banyak garis dari pusat ke sudut {"bertambah" if naik else "berkurang"} 1 setiap langkah. Garis ditambahkan {ar} jarum jam, mulai dari sudut {awal}.',
                     f'Warna bangun di pusat berganti berulang: {cyc}.'],
            'tabel': (['Pola', 'Gambar 1', 'Gambar 2', 'Gambar 3', 'Gambar 4', 'Gambar 5 (jawaban)'],
                      [['Banyak garis'] + [banyak(K(i)) for i in range(5)], ['Warna pusat'] + [W(i) for i in range(5)]],
                      [1.5, 1, 1, 1, 1, 1.3], ('kolom', 5)),
            'jebakan': [f'pilihan {"ABCDE"[j]}, {t}.' for j, (_, t) in enumerate(daftar) if t],
        },
    }


def buat(n, seed=71):
    rng = random.Random(seed)
    kunci = kunci_acak(rng, n)
    out, sigs = [], set()
    while len(out) < n:
        sp = spec(rng, kunci[len(out)], len(out) % 2 == 1)
        if sp and sp['sig'] not in sigs:
            sigs.add(sp['sig'])
            out.append(sp)
    return tingkat(out)
