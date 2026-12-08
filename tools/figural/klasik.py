"""Serial Gambar gaya soal SKD asli (tambahan tiu07).

1. Bangun bersarang: urutan susunan luar -> dalam bergeser tetap tiap langkah, siklus 3 gambar.
2. Kotak dengan simbol: seluruh isi berputar seperempat putaran tiap langkah (arah selalu sama), lalu 1 kotak hitam baru
   muncul di sudut tetap. Tiap unsur bergerak dengan aturan yang sama, tidak ada lompatan acak.
"""
import itertools, random
from kit import susun, kunci_acak

INR = {'lingkaran': 1.0, 'persegi': 0.65, 'segitiga': 0.5, 'segilima': 0.81, 'belah ketupat': 0.57}   # jari-jari lingkaran dalam / jari-jari luar


def nest(urut):
    """Bangun putih tersarang konsentris; urutan primitif = urutan gambar (luar dulu), jangan diurutkan."""
    r, pr = 0.88, []
    for b in urut:
        pr.append(('S', b, 'putih', 0, round(r / 0.38, 3), 0, 0))
        r *= 0.8 * INR[b]
    return tuple(pr)


def spec_susun(rng, huruf):
    o = rng.sample(list(INR), 3)
    s = rng.choice([1, 2])
    st = lambda i: [o[(j + s * i) % 3] for j in range(3)]
    benar = st(4)
    nm = lambda u: ' - '.join(u)
    kand = []
    for p in itertools.permutations(o):
        p = list(p)
        if p == benar:
            continue
        if p == st(0):
            why = 'masih sama dengan gambar ke-4 (siklus belum maju)'
        elif p == st(2):
            why = 'itu susunan gambar ke-3 (siklus keliru satu langkah)'
        else:
            why = f'susunan {nm(p)} tidak pernah muncul dalam siklus'
        kand.append((p, why))
    kuat = [k for k in kand if not k[1].startswith('susunan')]
    lain = [k for k in kand if k[1].startswith('susunan')]
    rng.shuffle(lain)
    salah = kuat + lain[:4 - len(kuat)]
    daftar = susun(rng, huruf, benar, salah)
    soal = [nest(st(i)) for i in range(4)]
    geser = 'bangun terluar pindah menjadi yang terdalam, bangun lainnya naik satu tingkat ke luar' if s == 1 else 'bangun terdalam pindah menjadi yang terluar, bangun lainnya turun satu tingkat ke dalam'
    return {
        'layout': 'seri', 'instruksi': 'Perhatikan rangkaian gambar berikut dan tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [nest(p) for p, _ in daftar], 'kunci': huruf, 'sig': ('n', tuple(o), s),
        'bahas': {
            'ringkas': 'Gambar ke-5 sama dengan gambar ke-2 karena pola berulang tiap 3 gambar.',
            'aturan': 'Yang berubah hanya urutan susunan bangun dari luar ke dalam.',
            'poin': [f'Setiap langkah, {geser}.', 'Pola berulang setiap 3 gambar: gambar ke-4 sama dengan gambar ke-1, sehingga gambar ke-5 sama dengan gambar ke-2.'],
            'tabel': (['Pola', 'Gambar 1', 'Gambar 2', 'Gambar 3', 'Gambar 4', 'Gambar 5 (jawaban)'], [['Susunan luar - dalam'] + [nm(st(i)) for i in range(5)]], [1.4, 1.2, 1.2, 1.2, 1.2, 1.4], ('kolom', 5)),
            'jebakan': [f'pilihan {"ABCDE"[j]}, {t}.' for j, (_, t) in enumerate(daftar) if t],
        },
    }


SUDUT = ['kiri-atas', 'kanan-atas', 'kanan-bawah', 'kiri-bawah']          # 0..3 searah jarum jam
SLOT = {(0.0, -0.72): 'tengah atas', (0.72, 0.0): 'tengah kanan', (0.0, 0.72): 'tengah bawah', (-0.72, 0.0): 'tengah kiri',
        (-0.3, -0.3): 'dalam kiri-atas', (0.3, -0.3): 'dalam kanan-atas', (0.3, 0.3): 'dalam kanan-bawah', (-0.3, 0.3): 'dalam kiri-bawah'}
SIMBOL = [('persegi', 'hitam'), ('lingkaran', 'putih'), ('segitiga', 'hitam')]
ARAH_SEGITIGA = {0: 'atas', 90: 'kanan', 180: 'bawah', 270: 'kiri'}


def putar_p(x, y, d):
    return (-y, x) if d == 1 else (y, -x)


def langkah(st, d, T, tambah=True, putar_k=True, putar_s=True):
    cs, sy = st
    if putar_k:
        cs = frozenset((c + d) % 4 for c in cs)
    if putar_s:
        sy = tuple((b, f, *(round(v, 2) + 0.0 for v in putar_p(x, y, d)), (r + 90 * d) % 360 if b == 'segitiga' else 0) for b, f, x, y, r in sy)
    return (cs | {T} if tambah else cs), sy


def gambar(st):
    cs, sy = st
    return tuple(('K', c) for c in sorted(cs)) + tuple(('S', b, f, r, 0.5, x, y) for b, f, x, y, r in sy)


def spec_putar(rng, huruf, sulit=False):
    d, T = rng.choice([1, -1]), rng.randrange(4)
    k = 3 if sulit else 2
    pos = rng.sample(list(SLOT), k)
    awal = (frozenset(rng.sample(range(4), rng.choice([0, 1, 1]))), tuple((b, f, x, y, 0) for (b, f), (x, y) in zip(SIMBOL, pos)))
    s = [awal]
    for _ in range(3):
        s.append(langkah(s[-1], d, T))
    if [len(x[0]) for x in s] != list(range(len(s[0][0]), len(s[0][0]) + 4)):      # kotak baru harus selalu menempati sudut kosong
        return None
    prev, benar = s[2], s[3]
    kand = [(langkah(prev, d, T, tambah=False), 'hanya diputar, kotak hitam baru di sudut belum ditambahkan'),
            (langkah(prev, d, T, putar_k=False, putar_s=False), 'tidak diputar, hanya menambah kotak hitam'),
            (langkah(prev, -d, T), 'diputar ke arah yang berlawanan'),
            (langkah(prev, d, T, putar_s=False), 'kotak di sudut ikut berputar tetapi simbol kecil tidak berputar'),
            (langkah(prev, d, T, putar_k=False), 'simbol kecil berputar tetapi kotak di sudut tidak ikut berputar'),
            (langkah(langkah(prev, d, T, tambah=False), d, T), 'berputar dua kali (setengah putaran), seharusnya satu kali seperempat putaran'),
            (prev, 'sama dengan gambar ke-3 (tidak ada perubahan)')]
    kand += [(langkah(prev, d, t), f'kotak hitam baru ditambahkan di sudut {SUDUT[t]}, seharusnya {SUDUT[T]}') for t in range(4) if t != T]
    rng.shuffle(kand)
    lihat, salah = {gambar(benar)}, []
    for st, why in kand:
        if gambar(st) not in lihat:
            lihat.add(gambar(st))
            salah.append((st, why))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, benar, salah)
    soal = [gambar(x) for x in s[:3]]
    arah = 'searah' if d == 1 else 'berlawanan arah'
    baris = [['Kotak hitam di sudut'] + [', '.join(SUDUT[c] for c in sorted(x[0])) or 'tidak ada' for x in s]]
    for i, (b, f) in enumerate(SIMBOL[:k]):
        sel = []
        for x in s:
            _, _, px, py, r = x[1][i]
            sel.append(SLOT[(px, py)] + (f', menunjuk {ARAH_SEGITIGA[r]}' if b == 'segitiga' else ''))
        baris.append([f'{b.capitalize()} {f}'] + sel)
    return {
        'layout': 'seri', 'instruksi': 'Perhatikan rangkaian gambar berikut dan tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [gambar(x) for x, _ in daftar], 'kunci': huruf, 'sig': ('p', tuple(soal)),
        'bahas': {
            'ringkas': f'Isi kotak berputar seperempat putaran {arah} jarum jam, lalu muncul kotak hitam baru di sudut {SUDUT[T]}.',
            'aturan': 'Ada 2 pola yang berjalan bersamaan pada setiap langkah.',
            'poin': [f'Seluruh isi kotak (kotak hitam di sudut dan semua simbol kecil) berputar seperempat putaran {arah} jarum jam.',
                     f'Setelah berputar, ditambahkan satu kotak hitam baru di sudut {SUDUT[T]}.',
                     'Terapkan dua langkah itu pada gambar ke-3 untuk mendapatkan gambar ke-4.'],
            'tabel': (['Unsur', 'Gambar 1', 'Gambar 2', 'Gambar 3', 'Gambar 4 (jawaban)'], baris, [1.5, 1.2, 1.2, 1.2, 1.4], ('kolom', 4)),
            'jebakan': [f'pilihan {"ABCDE"[j]}, {t}.' for j, (_, t) in enumerate(daftar) if t],
        },
    }


def buat(n, seed=51):
    rng = random.Random(seed)
    kunci = kunci_acak(rng, n)
    out, sigs = [], set()
    while len(out) < n:
        h = kunci[len(out)]
        sp = spec_susun(rng, h) if len(out) % 2 == 0 else spec_putar(rng, h, len(out) % 4 == 3)
        if sp and sp['sig'] not in sigs:
            sigs.add(sp['sig'])
            out.append(sp)
    return out
