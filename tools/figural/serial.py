"""Generator Serial Gambar (tiu07): empat gambar berurutan, tentukan gambar ke-5."""
import itertools, random

BENTUK_POOL = ['lingkaran', 'persegi', 'segitiga', 'segilima', 'belah ketupat', 'segienam', 'bintang', 'plus']
UKURAN = [0.45, 0.58, 0.71, 0.84, 0.97, 1.1]
UKURAN_NAMA = ['sangat kecil', 'kecil', 'agak kecil', 'agak besar', 'besar', 'sangat besar']
POS_NAMA = ['atas', 'kanan-atas', 'kanan', 'kanan-bawah', 'bawah', 'kiri-bawah', 'kiri', 'kiri-atas']


class Atribut:
    """Satu pola: nilai(i) untuk gambar ke-(i+1), nama(nilai), uraian, dan sebab jebakan."""
    def __init__(self, kunci, judul, uraian, nilai, nama):
        self.kunci, self.judul, self.uraian, self.v, self.nama = kunci, judul, uraian, nilai, nama


def buat_atribut(rng, kunci, bentuk_tetap, sulit=False):
    if kunci == 'dot':
        p0, s = rng.randrange(8), rng.choice([1, 2, 3, -1, -2, -3])
        arah = 'searah' if s > 0 else 'berlawanan arah'
        if sulit and rng.random() < 0.4:      # langkah membesar: 1, 2, 3, 4 posisi
            s = rng.choice([1, -1])
            arah = 'searah' if s > 0 else 'berlawanan arah'
            return Atribut('dot', 'Titik pada cincin',
                           f'Titik hitam bergeser {arah} jarum jam dengan langkah yang bertambah: 1 posisi, lalu 2, lalu 3, lalu 4 posisi (1 posisi = 45 derajat).',
                           lambda i: (p0 + s * (i * (i + 1) // 2)) % 8, lambda v: POS_NAMA[v])
        return Atribut('dot', 'Titik pada cincin',
                       f'Titik hitam bergeser {abs(s) * 45} derajat {arah} jarum jam ({abs(s)} posisi) setiap langkah.',
                       lambda i: (p0 + s * i) % 8, lambda v: POS_NAMA[v])
    if kunci == 'isi':
        if rng.random() < 0.5:
            cyc = rng.sample(['hitam', 'putih', 'abu-abu'], 2)
            ur = f'Warna bangun tengah selang-seling {cyc[0]} dan {cyc[1]}.'
        else:
            cyc = rng.sample(['hitam', 'putih', 'abu-abu'], 3)
            ur = f'Warna bangun tengah berganti berulang: {cyc[0]}, {cyc[1]}, {cyc[2]}.'
        o = rng.randrange(len(cyc))
        return Atribut('isi', 'Warna bangun tengah', ur, lambda i: cyc[(o + i) % len(cyc)], lambda v: v)
    if kunci == 'bentuk':
        n = rng.choice([3, 4])
        cyc = rng.sample(BENTUK_POOL, n)
        o = rng.randrange(n)
        return Atribut('bentuk', 'Bentuk di tengah',
                       f'Bentuk di tengah berganti berulang: {", ".join(cyc)}.',
                       lambda i: cyc[(o + i) % n], lambda v: v)
    if kunci == 'putar':
        r0, st = rng.choice([0, 45, 90, 135, 180, 225, 270, 315]), rng.choice([45, 90, 135, -45, -90])
        arah = 'searah' if st > 0 else 'berlawanan arah'
        return Atribut('putar', f'Putaran {bentuk_tetap}',
                       f'{bentuk_tetap.capitalize()} berputar {abs(st)} derajat {arah} jarum jam setiap langkah.',
                       lambda i: (r0 + st * i) % 360, lambda v: f'putar {v} derajat')
    if kunci == 'ukuran':
        naik = rng.random() < 0.5
        k0, d = (0, 1) if naik else (5, -1)
        return Atribut('ukuran', 'Ukuran bangun tengah',
                       f'Bangun di tengah semakin {"membesar" if naik else "mengecil"} setiap langkah.',
                       lambda i: k0 + d * i, lambda v: UKURAN_NAMA[v])
    if kunci == 'arah':
        a0, st = rng.choice([0, 90, 180, 270]), rng.choice([90, -90, 180])
        arah = 'searah' if st > 0 else 'berlawanan arah'
        return Atribut('arah', 'Arah garis', f'Susunan garis berputar {abs(st)} derajat {arah} jarum jam setiap langkah.',
                       lambda i: (a0 + st * i) % 360, lambda v: f'putar {v} derajat')
    if kunci == 'banyak':
        p0, gel = rng.randrange(4), [1, 2, 3, 2]
        return Atribut('banyak', 'Banyak garis', 'Banyak garis naik lalu turun berulang: 1, 2, 3, 2, 1, 2, 3, ...',
                       lambda i: gel[(p0 + i) % 4], lambda v: f'{v} garis')
    if kunci == 'n':
        naik = rng.random() < 0.5
        return Atribut('n', 'Banyak titik', f'Banyak titik {"bertambah" if naik else "berkurang"} 1 setiap langkah.',
                       (lambda i: 1 + i) if naik else (lambda i: 5 - i), lambda v: f'{v} titik')
    if kunci == 'sisi':
        s0, st = rng.randrange(4), rng.choice([1, -1, 2])
        arah = 'searah' if st > 0 else 'berlawanan arah'
        return Atribut('sisi', 'Letak titik', f'Titik pindah {abs(st)} sisi kotak {arah} jarum jam setiap langkah.',
                       lambda i: (s0 + st * i) % 4, lambda v: ['sisi atas', 'sisi kanan', 'sisi bawah', 'sisi kiri'][v])
    raise ValueError(kunci)


def figur(state):
    if state.get('glyph'):
        pr = [('F', state.get('banyak', 2), state.get('arah', 0))]
        n = state.get('n', 2 if 'sisi' in state else 0)      # titik hanya digambar bila ikut pola
        if n:
            pr.append(('T', n, state.get('sisi', 0)))
        return tuple(sorted(pr))
    pr = []
    if 'dot' in state:
        pr += [('R',), ('D', state['dot'])]
    uk = UKURAN[state['ukuran']] if 'ukuran' in state else 0.9
    pr.append(('S', state['bentuk'], state['isi'], state.get('putar', 0), uk, 0, 0))
    return tuple(sorted(pr))


def buat_spec(rng, kunci_huruf, sulit=False, glyph=False):
    aktif = rng.sample(['arah', 'banyak', 'n', 'sisi'] if glyph else ['dot', 'isi', 'bentuk', 'putar', 'ukuran'], rng.choice([3, 3, 4] if sulit else [2, 2, 3]))
    if 'putar' in aktif and 'bentuk' in aktif:
        aktif.remove('bentuk')
    while len(aktif) < (3 if sulit else 2):
        aktif.append(next(k for k in (('arah', 'sisi', 'n') if glyph else ('dot', 'isi', 'ukuran')) if k not in aktif))
    asim = rng.choice(['segitiga', 'panah'])
    tetap_bentuk = asim if 'putar' in aktif else rng.choice(BENTUK_POOL)
    tetap_isi = rng.choice(['hitam', 'putih'])
    at = {k: buat_atribut(rng, k, tetap_bentuk, sulit) for k in aktif}

    def state(i, ganti=None):
        s = {'bentuk': tetap_bentuk, 'isi': tetap_isi, 'glyph': glyph}
        for k, a in at.items():
            s[k] = a.v(i)
        s.update(ganti or {})
        return s

    benar = state(4)
    fb = figur(benar)
    kandidat = []                                    # (state, atribut, nilai_salah, sebab)
    for k, a in at.items():
        for i, sebab in ((3, 'masih sama dengan gambar ke-4 (pola tidak dijalankan)'),
                         (5, 'terlalu maju satu langkah (itu pola gambar ke-6)'),
                         (2, 'mundur (itu pola gambar ke-3)')):
            if a.v(i) != a.v(4) and not (a.kunci == 'n' and not 1 <= a.v(i) <= 5):
                kandidat.append((state(4, {k: a.v(i)}), a, a.v(i), sebab))
    pasangan = [(x, y) for x, y in itertools.combinations(kandidat, 2) if x[1] is not y[1]]
    rng.shuffle(kandidat)
    rng.shuffle(pasangan)
    salah, lihat = [], {fb}
    for st, a, v, sebab in kandidat:
        f = figur(st)
        if f not in lihat:
            lihat.add(f)
            salah.append((st, f'{a.judul.lower()} salah ({a.nama(v)}): {sebab}'))
        if len(salah) == 4:
            break
    for x, y in pasangan:
        if len(salah) == 4:
            break
        st = state(4, {x[1].kunci: x[2], y[1].kunci: y[2]})
        f = figur(st)
        if f not in lihat:
            lihat.add(f)
            salah.append((st, f'{x[1].judul.lower()} ({x[1].nama(x[2])}) dan {y[1].judul.lower()} ({y[1].nama(y[2])}) sama-sama keliru'))
    if len(salah) < 4:
        return None
    sisi = [x for x in salah]
    rng.shuffle(sisi)
    idx = 'ABCDE'.index(kunci_huruf)
    daftar = [(s, t) for s, t in sisi]
    daftar.insert(idx, (benar, None))
    soal = [figur(state(i)) for i in range(4)]
    # tabel pembahasan
    baris = []
    for k, a in at.items():
        baris.append([a.judul] + [a.nama(a.v(i)) for i in range(5)])
    jebak = [f'pilihan {"ABCDE"[j]}, {t}.' for j, (s, t) in enumerate(daftar) if t]
    return {
        'layout': 'seri',
        'instruksi': 'Perhatikan rangkaian gambar berikut dan tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [figur(s) for s, _ in daftar], 'kunci': kunci_huruf,
        'sig': (tuple(aktif), tuple(soal)),
        'bahas': {
            'ringkas': 'Gambar ke-5 mengikuti ' + ' dan '.join(a.judul.lower() for a in at.values()) + '.',
            'aturan': f'Ada {len(at)} pola yang berjalan bersamaan.',
            'poin': [a.uraian for a in at.values()],
            'tabel': (['Pola', 'Gambar 1', 'Gambar 2', 'Gambar 3', 'Gambar 4', 'Gambar 5 (jawaban)'], baris, [1.5, 1, 1, 1, 1, 1.3], ('kolom', 5)),
            'jebakan': jebak,
        },
    }


def buat(n, seed=7):
    rng = random.Random(seed)
    kunci = list('ABCDE') * (n // 5 + 1)
    rng.shuffle(kunci)
    out, sigs = [], set()
    while len(out) < n:
        sp = buat_spec(rng, kunci[len(out)], len(out) % 2 == 1, len(out) % 4 >= 2)
        if sp and sp['sig'] not in sigs:
            sigs.add(sp['sig'])
            out.append(sp)
    return out
