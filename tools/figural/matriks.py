"""Generator Figural 9 Kotak (tiu09): matriks 3x3, tentukan kotak ke-9."""
import itertools, random
from kit import susun, kunci_acak
from serial import BENTUK_POOL

FILL = ['hitam', 'putih', 'abu-abu']
UK = [0.55, 0.8, 1.05]
UK_N = ['kecil', 'sedang', 'besar']
RUMUS = {'diag': lambda r, c: (r + c) % 3, 'anti': lambda r, c: (c - r) % 3, 'baris': lambda r, c: r, 'kolom': lambda r, c: c}
SLOT_N = ['kiri-atas', 'tengah-atas', 'kanan-atas', 'kiri-bawah', 'tengah-bawah', 'kanan-bawah']
SLOT_XY = [(-0.55, -0.45), (0, -0.45), (0.55, -0.45), (-0.55, 0.45), (0, 0.45), (0.55, 0.45)]
TANDA = [('lingkaran', 'hitam'), ('persegi', 'putih'), ('segitiga', 'hitam'), ('lingkaran', 'putih')]


def figur_sel(s):
    return (('S', s['bentuk'], s['isi'], s.get('putar', 0), UK[s['ukuran']] if 'ukuran' in s else 0.9, 0, 0),)


def nama_sel(s):
    t = f"{s['bentuk']} {s['isi']}"
    if 'ukuran' in s:
        t += f", ukuran {UK_N[s['ukuran']]}"
    if 'putar' in s:
        t += f", putar {s['putar']} derajat"
    return t


def spec_atribut(rng, huruf, sulit=False):
    aktif = rng.sample(['bentuk', 'isi', 'ukuran', 'putar'], 4 if sulit else rng.choice([2, 3]))
    if 'putar' in aktif and 'bentuk' in aktif:
        aktif.remove('bentuk')
    rum = {a: rng.choice(['diag', 'anti', 'diag', 'anti', 'baris', 'kolom'] if sulit else ['diag', 'anti', 'baris', 'kolom']) for a in aktif}
    while sum(v in ('diag', 'anti') for v in rum.values()) < (2 if sulit else 1):
        rum[rng.choice(aktif)] = rng.choice(['diag', 'anti'])
    if len(aktif) < 2:
        return None
    asim = rng.choice(['segitiga', 'panah'])
    dom = {'bentuk': rng.sample([b for b in BENTUK_POOL], 3), 'isi': rng.sample(FILL, 3), 'ukuran': [0, 1, 2], 'putar': [0, 90, 180]}
    for d in dom.values():
        rng.shuffle(d)
    tetap = {'bentuk': asim if 'putar' in aktif else rng.choice(BENTUK_POOL), 'isi': rng.choice(['hitam', 'putih'])}

    def sel(r, c, ganti=None):
        s = dict(tetap)
        for a in aktif:
            s[a] = dom[a][RUMUS[rum[a]](r, c)]
        s.update(ganti or {})
        return s

    nm = lambda a, v: {'ukuran': UK_N[v] if a == 'ukuran' else v, 'putar': f'{v} derajat'}.get(a, v)
    benar = sel(2, 2)
    kand = []
    for a in aktif:
        for v in dom[a]:
            if v != benar[a]:
                kand.append(({a: v}, a, v))
    rng.shuffle(kand)
    salah, lihat = [], {figur_sel(benar)}
    for g, a, v in kand:
        f = figur_sel(sel(2, 2, g))
        if f not in lihat:
            lihat.add(f)
            salah.append((sel(2, 2, g), [(a, v)]))
    for (g1, a1, v1), (g2, a2, v2) in itertools.combinations(kand, 2):
        if len(salah) >= 4:
            break
        if a1 != a2:
            f = figur_sel(sel(2, 2, {**g1, **g2}))
            if f not in lihat:
                lihat.add(f)
                salah.append((sel(2, 2, {**g1, **g2}), [(a1, v1), (a2, v2)]))
    rng.shuffle(salah)
    salah = salah[:4]
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, benar, [(s, d) for s, d in salah])
    judul = {'bentuk': 'Bentuk', 'isi': 'Warna', 'ukuran': 'Ukuran', 'putar': 'Arah putar'}
    poin = []
    for a in aktif:
        d = [nm(a, x) for x in dom[a]]
        r = rum[a]
        if r in ('diag', 'anti'):
            poin.append(f'{judul[a]}: setiap baris dan setiap kolom memuat {d[0]}, {d[1]}, dan {d[2]} masing-masing satu kali.')
        elif r == 'baris':
            poin.append(f'{judul[a]}: sama dalam satu baris; baris 1 {d[0]}, baris 2 {d[1]}, baris 3 {d[2]}.')
        else:
            poin.append(f'{judul[a]}: sama dalam satu kolom; kolom 1 {d[0]}, kolom 2 {d[1]}, kolom 3 {d[2]}.')
    baris = []
    for j, (s, d) in enumerate(daftar):
        if d is None:
            baris.append(['ABCDE'[j], nama_sel(s), 'Memenuhi semua aturan di atas.', 'Tepat'])
        else:
            ket = '; '.join(f'{judul[a].lower()} salah ({nm(a, v)}), seharusnya {nm(a, benar[a])}' for a, v in d)
            baris.append(['ABCDE'[j], nama_sel(s), ket.capitalize() + '.', 'Salah'])
    soal = [figur_sel(sel(r, c)) for r in range(3) for c in range(3)]
    return {
        'layout': 'matriks', 'instruksi': 'Perhatikan pola pada matriks 3 x 3 berikut, lalu tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [figur_sel(s) for s, _ in daftar], 'kunci': huruf, 'sig': (tuple(sorted(rum.items())), tuple(soal)),
        'bahas': {
            'ringkas': f'Kotak ke-9 adalah {nama_sel(benar)}.',
            'aturan': 'Pola: tiap atribut gambar mengikuti aturan baris dan kolom berikut.',
            'poin': poin,
            'tabel': (['Pilihan', 'Isi gambar', 'Pengecekan', 'Hasil'], baris, [0.8, 2.2, 3.2, 0.9], ('baris', 'ABCDE'.index(huruf))),
            'jebakan': ['pilihan yang salah biasanya hanya keliru pada satu atribut sehingga sekilas terlihat benar; periksa bentuk, warna, dan ukuran satu per satu.'],
        },
    }


def mark_fig(cell):
    return tuple(sorted(('S', b, f, 0, 0.42, SLOT_XY[i][0], SLOT_XY[i][1]) for i, m in enumerate(cell) if m for b, f in [m]))


def spec_xor(rng, huruf):
    tanda = rng.sample(TANDA, 3)
    mat = [[None] * 3 for _ in range(3)]
    for r in range(3):
        a, b, c = [None] * 6, [None] * 6, [None] * 6
        for i in range(6):
            kasus = rng.choice(['kosong', 'sama', 'kiri', 'kanan'])
            m = rng.choice(tanda)
            if kasus == 'sama':
                a[i] = b[i] = m
            elif kasus == 'kiri':
                a[i] = c[i] = m
            elif kasus == 'kanan':
                b[i] = c[i] = m
        mat[r] = [tuple(a), tuple(b), tuple(c)]
    if any(not any(x) for row in mat for x in row):
        return None
    benar = mat[2][2]
    kand = []
    for i in range(6):
        if benar[i]:
            x = list(benar); x[i] = None
            kand.append((tuple(x), f'tanda di {SLOT_N[i]} seharusnya ada'))
            x = list(benar); x[i] = (benar[i][0], 'putih' if benar[i][1] == 'hitam' else 'hitam')
            kand.append((tuple(x), f'warna tanda di {SLOT_N[i]} seharusnya {benar[i][1]}'))
        else:
            x = list(benar); x[i] = rng.choice(tanda)
            kand.append((tuple(x), f'tanda di {SLOT_N[i]} seharusnya kosong (tanda yang sama pada kotak 7 dan 8 menghilang)'))
    rng.shuffle(kand)
    salah, lihat = [], {mark_fig(benar)}
    for c, why in kand:
        if mark_fig(c) not in lihat:
            lihat.add(mark_fig(c))
            salah.append((c, why))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, benar, salah)
    baris = [['ABCDE'[j], 'Sesuai aturan pada baris 1 dan 2' if d is None else d, 'Tepat' if d is None else 'Salah'] for j, (c, d) in enumerate(daftar)]
    soal = [mark_fig(mat[r][c]) for r in range(3) for c in range(3)]
    return {
        'layout': 'matriks', 'instruksi': 'Perhatikan pola pada matriks 3 x 3 berikut, lalu tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [mark_fig(c) for c, _ in daftar], 'kunci': huruf, 'sig': ('xor', tuple(soal)),
        'bahas': {
            'ringkas': 'Kotak ke-9 dibentuk dari kotak 7 dan kotak 8 dengan aturan yang sama pada tiap baris.',
            'aturan': 'Pola: pada tiap baris, kotak ke-3 dibentuk dari kotak ke-1 dan ke-2 untuk setiap posisi tanda.',
            'poin': ['Tanda yang sama persis (bentuk dan warna) di posisi yang sama pada kotak 1 dan 2 menghilang pada kotak 3.',
                     'Tanda yang hanya ada di salah satu kotak (1 atau 2) dipindahkan apa adanya ke kotak 3.',
                     'Terapkan pada baris 3: bandingkan kotak 7 dan kotak 8 pada tiap posisi.'],
            'tabel': (['Pilihan', 'Pengecekan', 'Hasil'], baris, [0.8, 5, 0.9], ('baris', 'ABCDE'.index(huruf))),
            'jebakan': ['tanda yang sama pada kotak 7 dan 8 sering terbawa padahal seharusnya menghilang.'],
        },
    }


def buat(n, seed=23):
    rng = random.Random(seed)
    kunci = kunci_acak(rng, n)
    out, sigs = [], set()
    while len(out) < n:
        h = kunci[len(out)]
        sp = spec_xor(rng, h) if len(out) % 5 in (1, 3) else spec_atribut(rng, h, len(out) % 2 == 1)
        if sp and sp['sig'] not in sigs:
            sigs.add(sp['sig'])
            out.append(sp)
    return out
