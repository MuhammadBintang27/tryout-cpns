"""Generator Figural Abstrak (tiu11): analogi transformasi, seri jam, seri kelompok bangun di cincin."""
import itertools, random
from kit import susun, kunci_acak, POS_NAMA
from serial import BENTUK_POOL

SL = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]      # kiri-atas, kanan-atas, kanan-bawah, kiri-bawah
OPS = {
    'cw': ('diputar seperempat putaran searah jarum jam', lambda f: [f[3], f[0], f[1], f[2]]),
    'ccw': ('diputar seperempat putaran berlawanan arah jarum jam', lambda f: [f[1], f[2], f[3], f[0]]),
    'r180': ('diputar setengah putaran', lambda f: [f[2], f[3], f[0], f[1]]),
    'fh': ('dicerminkan kiri-kanan', lambda f: [f[1], f[0], f[3], f[2]]),
    'fv': ('dicerminkan atas-bawah', lambda f: [f[3], f[2], f[1], f[0]]),
    'inv': ('warna hitam dan putih ditukar', lambda f: [(b, {'hitam': 'putih', 'putih': 'hitam'}.get(c, c)) for b, c in f]),
}


def terap(f, ops):
    for o in ops:
        f = OPS[o][1](f)
    return f


def fig_slot(f):
    return tuple(sorted(('S', b, c, 0, 0.5, dx, dy) for (b, c), (dx, dy) in zip(f, SL)))


def nama_ops(ops):
    return ' lalu '.join(OPS[o][0] for o in ops)


def spec_analogi(rng, huruf, sulit=False):
    ops = rng.sample(list(OPS), 2 if sulit else 1)      # soal SKD asli: 1-2 aturan
    if set(ops) & {'cw', 'ccw', 'r180', 'fh', 'fv'} == set() and len(ops) == 1 and ops[0] != 'inv':
        return None

    def acak():
        return [(b, rng.choice(['hitam', 'putih', 'hitam', 'abu-abu'])) for b in rng.sample(BENTUK_POOL, 4)]

    A, C = acak(), acak()
    B, D = terap(A, ops), terap(C, ops)
    if fig_slot(A) == fig_slot(B) or fig_slot(C) == fig_slot(D) or fig_slot(A) == fig_slot(C):
        return None
    lain = [list(x) for n in (1, 2) for x in itertools.permutations(OPS, n) if list(x) != ops]
    rng.shuffle(lain)
    lihat, salah = {fig_slot(D)}, []
    for o in lain:
        f = fig_slot(terap(C, o))
        if f not in lihat and (set(o) & set(ops) or len(salah) >= 2):
            lihat.add(f)
            salah.append((terap(C, o), o))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, D, salah)
    baris = []
    for j, (f, o) in enumerate(daftar):
        baris.append(['ABCDE'[j], 'Aturan benar: ' + nama_ops(ops) if o is None else 'Hanya ' + nama_ops(o), 'Tepat' if o is None else 'Salah'])
    soal = [fig_slot(A), fig_slot(B), fig_slot(C)]
    return {
        'layout': 'analogi', 'instruksi': 'Gambar 1 berubah menjadi gambar 2 mengikuti suatu aturan. Terapkan aturan yang sama pada gambar 3, lalu pilih gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [fig_slot(f) for f, _ in daftar], 'kunci': huruf, 'sig': ('a', tuple(soal), tuple(ops)),
        'bahas': {
            'ringkas': f'Aturannya: gambar {nama_ops(ops)}.',
            'aturan': 'Bandingkan posisi dan warna tiap bangun pada gambar 1 dan gambar 2 untuk menemukan aturannya.',
            'poin': [f'Dari gambar 1 ke gambar 2, susunan bangun {nama_ops(ops)}.', 'Terapkan aturan yang sama persis pada gambar 3; bentuk bangun tidak berubah, hanya posisi dan/atau warnanya.'],
            'tabel': (['Pilihan', 'Aturan yang menghasilkan gambar', 'Hasil'], baris, [0.8, 5, 0.9], ('baris', 'ABCDE'.index(huruf))),
            'jebakan': ['pengecoh dibuat dari aturan lain atau hanya sebagian aturan, sehingga sekilas mirip dengan jawaban.'],
        },
    }


# Analogi gambar bersusun: bangun besar + bangun kecil di sudut. Sel = (bentuk_besar, isi_besar, bentuk_kecil, isi_kecil, sudut)
SUDUT = [(-0.62, -0.62), (0.62, -0.62), (0.62, 0.62), (-0.62, 0.62)]
BAL = {'hitam': 'putih', 'putih': 'hitam'}
KOMP = {
    'inv_besar': ('warna bangun besar ditukar hitam-putih', lambda c: (c[0], BAL[c[1]], c[2], c[3], c[4])),
    'inv_kecil': ('warna bangun kecil ditukar hitam-putih', lambda c: (c[0], c[1], c[2], BAL[c[3]], c[4])),
    'sat_cw': ('bangun kecil pindah satu sudut searah jarum jam', lambda c: (c[0], c[1], c[2], c[3], (c[4] + 1) % 4)),
    'sat_180': ('bangun kecil pindah ke sudut seberang', lambda c: (c[0], c[1], c[2], c[3], (c[4] + 2) % 4)),
    'tukar_bentuk': ('bentuk bangun besar dan kecil bertukar (warna tetap di tempatnya)', lambda c: (c[2], c[1], c[0], c[3], c[4])),
    'tukar_warna': ('warna bangun besar dan kecil bertukar (bentuk tetap)', lambda c: (c[0], c[3], c[2], c[1], c[4])),
}


def fig_komp(c):
    return (('S', c[0], c[1], 0, 0.95, 0, 0), ('S', c[2], c[3], 0, 0.42, SUDUT[c[4]][0], SUDUT[c[4]][1]))


def terap_k(c, ops):
    for o in ops:
        c = KOMP[o][1](c)
    return c


def nama_k(ops):
    return ' lalu '.join(KOMP[o][0] for o in ops)


BGN = ['segitiga', 'persegi', 'segilima', 'segienam', 'belah ketupat']
PL = ['putih', 'garis', 'kisi', 'hitam']
PD = ['putih', 'hitam', 'garis']
# Sel susun = (luar, pola_luar, dalam, pola_dalam, titik, putar)
SUSUN = {
    'tukar_bentuk': ('bangun luar dan bangun dalam bertukar bentuk (pola tetap di tempatnya)', lambda c: (c[2], c[1], c[0], c[3], c[4], c[5])),
    'pola_luar': ('pola bangun luar maju satu langkah (polos, garis, kisi, hitam, lalu kembali polos)', lambda c: (c[0], PL[(PL.index(c[1]) + 1) % 4], c[2], c[3], c[4], c[5])),
    'pola_dalam': ('pola bangun dalam maju satu langkah (polos, hitam, garis, lalu kembali polos)', lambda c: (c[0], c[1], c[2], PD[(PD.index(c[3]) + 1) % 3], c[4], c[5])),
    'titik': ('titik di sudut bertambah satu (setelah 3 kembali ke 0)', lambda c: (c[0], c[1], c[2], c[3], (c[4] + 1) % 4, c[5])),
}


def fig_susun(c):
    return (('N', c[0], c[1], c[2], c[3], c[4], c[5]),)


def spec_susun(rng, huruf, sulit=False):
    return spec_komposit(rng, huruf, sulit, SUSUN, fig_susun,
                         lambda: (rng.choice(BGN), rng.choice(PL), rng.choice(BGN), rng.choice(PD), rng.randrange(4), 0))   # putaran kecil bangun dalam dibuang: tidak terbedakan mata


def spec_komposit(rng, huruf, sulit=False, KOMP=KOMP, fig_komp=fig_komp, acak_fn=None):
    terap_k = lambda c, ops: __import__('functools').reduce(lambda x, o: KOMP[o][1](x), ops, c)
    nama_k = lambda ops: ' lalu '.join(KOMP[o][0] for o in ops)
    ops = rng.sample(list(KOMP), 2 if sulit else 1)

    def acak():
        if acak_fn:
            return acak_fn()
        b1, b2 = rng.sample(BENTUK_POOL, 2)
        return (b1, rng.choice(['hitam', 'putih']), b2, rng.choice(['hitam', 'putih']), rng.randrange(4))

    A, C = acak(), acak()
    B, D = terap_k(A, ops), terap_k(C, ops)
    if fig_komp(A) == fig_komp(B) or fig_komp(C) == fig_komp(D) or fig_komp(A) == fig_komp(C):
        return None
    semua = [list(x) for n in (1, 2, 3) for x in itertools.permutations(KOMP, n)]
    if any(fig_komp(terap_k(A, o)) == fig_komp(B) and fig_komp(terap_k(C, o)) != fig_komp(D) for o in semua):      # aturan harus tertebak dari gambar 1 -> 2
        return None
    lihat, salah = {fig_komp(D)}, []
    rng.shuffle(semua)
    for o in semua:
        f = terap_k(C, o)
        if fig_komp(f) not in lihat and (set(o) & set(ops) or len(salah) >= 2):
            lihat.add(fig_komp(f))
            salah.append((f, o))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, D, salah)
    baris = [['ABCDE'[j], 'Aturan benar: ' + nama_k(ops) if o is None else 'Hanya ' + nama_k(o), 'Tepat' if o is None else 'Salah'] for j, (f, o) in enumerate(daftar)]
    soal = [fig_komp(A), fig_komp(B), fig_komp(C)]
    return {
        'layout': 'analogi', 'instruksi': 'Gambar 1 berubah menjadi gambar 2 mengikuti suatu aturan. Terapkan aturan yang sama pada gambar 3, lalu pilih gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [fig_komp(f) for f, _ in daftar], 'kunci': huruf, 'sig': ('k' + str(len(KOMP)), tuple(soal), tuple(ops)),
        'bahas': {
            'ringkas': f'Aturannya: {nama_k(ops)}.',
            'aturan': 'Bandingkan tiap bagian gambar (bentuk, pola, warna, titik, dan putarannya) pada gambar 1 dan gambar 2.',
            'poin': [f'Dari gambar 1 ke gambar 2: {nama_k(ops)}.', 'Terapkan aturan yang sama persis pada gambar 3.'],
            'tabel': (['Pilihan', 'Aturan yang menghasilkan gambar', 'Hasil'], baris, [0.8, 5, 0.9], ('baris', 'ABCDE'.index(huruf))),
            'jebakan': ['pengecoh dibuat dari aturan lain atau hanya sebagian aturan, sehingga sekilas mirip dengan jawaban.'],
        },
    }



def nama_jam(a):
    return f'arah jam {int(a // 30) or 12}'


def spec_jam(rng, huruf, sulit=False):
    d1, d2 = rng.choice([30, 60, 90, -30, -60, -90]), rng.choice([30, 60, 90, 120, -30, -60, -90])
    a1, a2 = rng.randrange(12) * 30, rng.randrange(12) * 30
    acc = sulit and rng.random() < 0.5            # jarum panjang: langkah bertambah tiap gambar
    if acc and abs(d2) > 60:
        d2 = 30

    def v(i, ganti=None):
        h, m = (a1 + d1 * i) % 360, (a2 + d2 * (i * (i + 1) // 2 if acc else i)) % 360
        return (h, m)

    benar = v(4)
    fig = lambda hm: (('C', hm[0], hm[1]),)
    kand = []
    for i, ket in ((3, 'masih sama dengan gambar ke-4'), (5, 'terlalu maju satu langkah (itu gambar ke-6)'), (2, 'mundur (itu gambar ke-3)')):
        kand.append(((v(i)[0], benar[1]), f'jarum pendek salah: {ket}'))
        kand.append(((benar[0], v(i)[1]), f'jarum panjang salah: {ket}'))
        kand.append((v(i), f'kedua jarum salah: {ket}'))
    rng.shuffle(kand)
    lihat, salah = {fig(benar)}, []
    for hm, why in kand:
        if fig(hm) not in lihat:
            lihat.add(fig(hm))
            salah.append((hm, why))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, benar, salah)
    soal = [fig(v(i)) for i in range(4)]
    ar = lambda d: 'searah' if d > 0 else 'berlawanan arah'
    baris = [['Jarum pendek'] + [nama_jam(v(i)[0]) for i in range(5)], ['Jarum panjang'] + [nama_jam(v(i)[1]) for i in range(5)]]
    return {
        'layout': 'seri', 'instruksi': 'Perhatikan rangkaian jam berikut dan tentukan jam yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [fig(hm) for hm, _ in daftar], 'kunci': huruf, 'sig': ('j', tuple(soal)),
        'bahas': {
            'ringkas': f'Jam ke-5: jarum pendek {nama_jam(benar[0])}, jarum panjang {nama_jam(benar[1])}.',
            'aturan': 'Ada 2 pola yang berjalan bersamaan, satu untuk tiap jarum.',
            'poin': [f'Jarum pendek bergeser {abs(d1) // 30} angka {ar(d1)} jarum jam setiap langkah (dari {nama_jam(a1)} ke {nama_jam(a1 + d1)}, dan seterusnya).',
                     (f'Jarum panjang bergeser {abs(d2) // 30} angka {ar(d2)} jarum jam pada langkah pertama, lalu {2 * abs(d2) // 30}, {3 * abs(d2) // 30}, dan {4 * abs(d2) // 30} angka (langkahnya bertambah).' if acc else f'Jarum panjang bergeser {abs(d2) // 30} angka {ar(d2)} jarum jam setiap langkah (dari {nama_jam(a2)} ke {nama_jam(a2 + d2)}, dan seterusnya).')],
            'tabel': (['Jarum', 'Gambar 1', 'Gambar 2', 'Gambar 3', 'Gambar 4', 'Gambar 5 (jawaban)'], baris, [1.4, 1, 1, 1, 1, 1.4], ('kolom', 5)),
            'jebakan': [f'pilihan {"ABCDE"[j]}, {t}.' for j, (_, t) in enumerate(daftar) if t],
        },
    }


def spec_cincin(rng, huruf, sulit=False):
    n = rng.choice([3, 4] if sulit else [2, 3])
    bt = rng.sample(BENTUK_POOL, n)
    pos0 = rng.sample(range(8), n)
    isi0 = [rng.choice(['hitam', 'putih']) for _ in range(n)]
    s = rng.choice([1, 2, 3, -1, -2, -3])
    balik = rng.random() < (0.75 if sulit else 0.5)

    def v(i, geser=None, tanpa_balik=False):
        g = s * i if geser is None else geser
        out = []
        for b, p, f in zip(bt, pos0, isi0):
            ff = f if (not balik or tanpa_balik or i % 2 == 0) else ('putih' if f == 'hitam' else 'hitam')
            out.append((b, (p + g) % 8, ff))
        return tuple(out)

    def fig(st):
        import math
        pr = [('R',)]
        for b, p, f in st:
            a = math.radians(-90 + 45 * p)
            pr.append(('S', b, f, 0, 0.34, round(0.78 * math.cos(a), 3), round(0.78 * math.sin(a), 3)))
        return tuple(sorted(pr))

    benar = v(4)
    kand = [(v(3), 'masih sama dengan gambar ke-4 (pola tidak dijalankan)'), (v(5), 'terlalu maju satu langkah (itu gambar ke-6)'),
            (v(2), 'mundur (itu gambar ke-3)'), (v(4, tanpa_balik=True), 'posisi benar tetapi warna tidak berganti')]
    kand += [(v(4, geser=s * 4 + d), 'langkah putaran tidak sesuai pola') for d in (1, -1, 2)]
    rng.shuffle(kand)
    lihat, salah = {fig(benar)}, []
    for st, why in kand:
        if fig(st) not in lihat:
            lihat.add(fig(st))
            salah.append((st, why))
        if len(salah) == 4:
            break
    if len(salah) < 4:
        return None
    daftar = susun(rng, huruf, benar, salah)
    soal = [fig(v(i)) for i in range(4)]
    if len(set(soal)) < 4:
        return None
    ar = 'searah' if s > 0 else 'berlawanan arah'
    poin = [f'Semua bangun bergeser {abs(s)} posisi {ar} jarum jam pada cincin setiap langkah.']
    if balik:
        poin.append('Warna tiap bangun berganti hitam dan putih setiap langkah.')
    baris = [[b] + [f'{POS_NAMA[v(i)[k][1]]}, {v(i)[k][2]}' for i in range(5)] for k, b in enumerate(bt)]
    return {
        'layout': 'seri', 'instruksi': 'Perhatikan rangkaian gambar berikut dan tentukan gambar yang tepat untuk menggantikan tanda tanya.',
        'soal': soal, 'opsi': [fig(st) for st, _ in daftar], 'kunci': huruf, 'sig': ('c', tuple(soal)),
        'bahas': {
            'ringkas': 'Gambar ke-5 melanjutkan pergeseran bangun pada cincin' + (' dan pergantian warna.' if balik else '.'),
            'aturan': 'Ada 2 pola yang berjalan bersamaan.' if len(poin) == 2 else 'Polanya sebagai berikut.',
            'poin': poin,
            'tabel': (['Bangun', 'Gambar 1', 'Gambar 2', 'Gambar 3', 'Gambar 4', 'Gambar 5 (jawaban)'], baris, [1.2, 1, 1, 1, 1, 1.3], ('kolom', 5)),
            'jebakan': [f'pilihan {"ABCDE"[j]}, {t}.' for j, (_, t) in enumerate(daftar) if t],
        },
    }


def buat(n, seed=31):
    rng = random.Random(seed)
    kunci = kunci_acak(rng, n)
    jenis = [spec_analogi] * (n * 2 // 5) + [spec_komposit] * (n // 8) + [spec_susun] * (n // 5) + [spec_cincin] * (n - n * 2 // 5 - n // 8 - n // 5)
    out, sigs = [], set()
    for fn in jenis:
        for _ in range(500):
            sp = fn(rng, kunci[len(out)], len(out) % 2 == 1)
            if sp and sp['sig'] not in sigs:
                sigs.add(sp['sig'])
                out.append(sp)
                break
        else:
            raise RuntimeError(fn.__name__)
    # campur urutan jenis, kunci tetap mengikuti huruf yang sudah dibuat
    rng.shuffle(out)
    return out


if __name__ == '__main__':
    print(len(buat(60)))
