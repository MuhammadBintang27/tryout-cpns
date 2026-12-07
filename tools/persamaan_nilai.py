"""Buat materi TIU "Persamaan Nilai" (soal teks, tanpa gambar) lalu sisipkan ke backend/data/bank.json.

Jalankan dari d:/CPNS (setelah tools/extract.py, karena extract menulis ulang bank.json):
    python tools/persamaan_nilai.py
8 tipe x 3 level (mudah, sedang, susah) x 20 soal = 480 soal. Tipe baru ditambah di belakang supaya nomor soal lama tetap. Seed tetap, jadi hasilnya selalu sama.
Setiap ruas dihitung ulang dari teksnya (hitung) supaya angka yang tertulis pasti cocok dengan kunci.
Pembahasan materi tiu03 (Persamaan Nilai dari .md, jalankan tools/tiu_md.py dulu) ikut diganti ke gaya yang sama.
Rangkumannya memakai backend/data/rangkuman/tiu03.txt (materi "(Part 2)" ikut materi utamanya).
"""
import json, math, os, random, re
from collections import Counter
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
ID, JUDUL, PER_LEVEL = 'tiu23', 'Persamaan Nilai (Part 2)', 20
LEVEL = ['Mudah', 'Sedang', 'Susah']
r = random.Random(2028)
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
BALIK = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
CAMPUR = {'⅓': '1/3', '⅔': '2/3', '¼': '1/4', '½': '1/2', '¾': '3/4'}


def n(x):
    """Angka gaya Indonesia: 2400 -> 2.400, 12.5 -> 12,5."""
    i, f = divmod(F(x), 1)
    s = f'{int(i):,}'.replace(',', '.')
    if f:
        assert (f * 10000).denominator == 1, x
        s += ',' + str(int(f * 10000)).zfill(4).rstrip('0')
    return s


def fr(q):
    return str(q.numerator) if q.denominator == 1 else f'{q.numerator}/{q.denominator}'


def sup(m):
    return str(m).translate(SUP)


def akar(x):
    a, b = math.isqrt(x.numerator), math.isqrt(x.denominator)
    return F(a, b) if a * a == x.numerator and b * b == x.denominator else math.sqrt(x)


def hitung(t):
    """Hitung ulang teks satu ruas ("37,5% × 1.280", "√8 × √18", "(2²)⁵") secara eksak."""
    s = t.replace('.', '').replace(',', '.').replace('×', '*').replace('÷', '/').replace('−', '-')
    s = re.sub(r'(\d+)([⅓⅔¼½¾])', lambda m: f'({m[1]}+{CAMPUR[m[2]]})', s)
    s = re.sub(r'\d+(?:\.\d+)?', lambda m: f"F('{m[0]}')", s)
    s = re.sub(r"√(F\('[^']*'\))", r'A(\1)', s)
    s = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda m: '**' + m[0].translate(BALIK), s)
    return eval(s.replace('%', '/100'), {'F': F, 'A': akar})


def S(t, v, how=None, ud=None, nd=None, sat=None, bk=None):
    """Satu ruas. ud = digit satuan yang bisa didapat tanpa menghitung penuh; nd = (pembilang, penyebut) untuk kali silang;
    sat = (faktor digit, pembagi) untuk menuliskan saringan digit satuan; bk = bentuk sederhana untuk cara cepat langkah 2."""
    v, h = F(v), hitung(t)
    assert abs(h - v) < 1e-9 if isinstance(h, float) else h == v, (t, v, h)
    return {'t': t, 'v': v, 'how': how or f'{t} = {n(v)}', 'ud': ud, 'nd': nd, 'sat': sat, 'bk': bk}


def fk(*xs):
    """Faktor perkalian untuk saringan: (ekspresi digit, nilai, majemuk?, angka asli)."""
    return [(str(x % 10), x % 10, False, n(x)) for x in xs]


def ek(e):
    """Ekspresi digit majemuk untuk saringan, misalnya "7 − 3" atau "4 × 6 + 9"."""
    return [(e, eval(e.replace('×', '*').replace('−', '-').replace('²', '**2')), True, None)]


def pas(V, ra, rb):
    """Pasangan faktor a × b = V dengan a di ra dan b di rb."""
    if F(V).denominator != 1 or V < 4:
        return None
    V = int(V)
    c = [(a, V // a) for a in range(ra[0], ra[1] + 1) if V % a == 0 and rb[0] <= V // a <= rb[1]]
    if c:
        a, b = r.choice(c)
        return (a, b) if r.random() < .5 else (b, a)


def geser(V, lv):
    """Nilai salah yang dekat V. Susah: selisih kelipatan 10, supaya saringan digit satuan tidak menolong."""
    d = r.randint(1, 9) if lv == 0 or (lv == 1 and r.random() < .5) else 10 * r.randint(1, 4)
    W = V + r.choice((-1, 1)) * d
    return W if W > 1 else V + d


def kali(ra, rb):
    """a × b"""
    def f(V):
        p = pas(V, ra, rb)
        if p:
            return S(f'{n(p[0])} × {n(p[1])}', V, nd=(p[0] * p[1], 1), sat=(fk(*p), []), bk=('kali', *p))
    return f


def bagi(dr):
    """c ÷ d dengan hasil bagi bulat"""
    def f(V):
        d = r.randint(*dr)
        if V.denominator == 1 and V * d <= 999_999:
            c = int(V) * d
            return S(f'{n(c)} ÷ {n(d)}', V, nd=(c, d), sat=(fk(c), [d]), bk=('bagi', c, d))
    return f


# ---------- tipe 1: kali dan bagi ----------
DES = [F(1, 2), F(1, 4), F(1, 5), F(1, 8), F(3, 2), F(5, 2), F(5, 4)]


def kb_kali(lv):
    return kali(*[((2, 9), (11, 999)), ((11, 99), (11, 99)), ((11, 99), (11, 999))][lv])


def kb_bagi(lv):
    def f(V):
        if lv == 2 and r.random() < .4:
            d = r.choice(DES)
            c = V * d
            return S(f'{n(c)} ÷ {n(d)}', V, f'{n(c)} ÷ {n(d)} = {n(c)} × {fr(1 / d)} = {n(V)}')
        d = r.randint(*[(2, 9), (3, 25), (6, 40)][lv])
        c = int(V) * d
        if c <= 999_999:
            return S(f'{n(c)} ÷ {d}', V, nd=(c, d), sat=(fk(c), [d]), bk=('bagi', c, d))
    return f


def kb_kalibagi(V):
    c = r.randint(3, 12)
    p = pas(V * c, (11, 99), (11, 9999))
    if not p:
        return None
    a, b = p
    if a % c == 0:
        how = f'{n(a)} ÷ {c} = {n(a // c)}, lalu {n(a // c)} × {n(b)} = {n(V)}'
    elif b % c == 0:
        how = f'{n(b)} ÷ {c} = {n(b // c)}, lalu {n(a)} × {n(b // c)} = {n(V)}'
    else:
        how = f'{n(a)} × {n(b)} = {n(a * b)}, lalu ÷ {c} = {n(V)}'
    return S(f'{n(a)} × {n(b)} ÷ {c}', V, how, nd=(a * b, c), sat=(fk(a, b), [c]), bk=('kalibagi', a, b, c))


def g_kb(lv):
    return [lambda: r.randint(12, 99) * r.randint(2, 9), lambda: r.randint(11, 99) * r.randint(11, 50),
            lambda: r.randint(12, 99) * r.randint(12, 99)][lv]


KB = [[(g_kb(0), kb_kali(0), kb_bagi(0))],
      [(g_kb(1), kb_kali(1), kb_bagi(1)), (g_kb(1), kb_kalibagi, kb_kali(1))],
      [(g_kb(2), kb_kalibagi, kb_bagi(2)), (g_kb(2), kb_kali(2), kb_bagi(2)), (g_kb(2), kb_kalibagi, kb_kalibagi)]]


# ---------- tipe 2: tambah dan kurang ----------
SK = [1, 1, 100]  # susah memakai desimal dua angka di belakang koma


def tk(bentuk, lv):
    s = SK[lv]

    def f(V):
        u = V * s
        if u.denominator != 1:
            return None
        u = int(u)
        if bentuk == 'tambah':
            a = r.randint(u // 5, u * 4 // 5)
            xs, ops = [a, u - a], ['+']
        elif bentuk == 'kurang':
            b = r.randint(u // 10 + 1, u)
            xs, ops = [u + b, b], ['−']
        else:
            c = r.randint(u // 10 + 1, u // 2)
            a = r.randint((u + c) // 5, (u + c) * 4 // 5)
            xs, ops = ([a, u + c - a, c], ['+', '−']) if r.random() < .5 or a <= c else ([a, c, u + c - a], ['−', '+'])
        if min(xs) < 2 or (s > 1 and any(x % 10 == 0 for x in xs)):
            return None
        t = n(F(xs[0], s)) + ''.join(f' {o} {n(F(x, s))}' for o, x in zip(ops, xs[1:]))
        e = f'{xs[0] % 10}' + ''.join(f' {o} {x % 10}' for o, x in zip(ops, xs[1:]))
        bk = (bentuk, F(xs[0], s), F(xs[1], s)) if bentuk != 'tiga' else None
        return S(t, V, ud=u % 10, nd=(u, 1) if s == 1 else None, sat=(ek(e), []), bk=bk)
    return f


def tk_alt(lv):
    def f(V):
        if lv < 2:
            return geser(V, lv)
        d = F(r.choice([10, 100, 1000]), 100) * r.randint(1, 3)  # ±0,1 / ±1 / ±10: angka perseratus tetap
        W = V + r.choice((-1, 1)) * d
        return W if W > 1 else V + d
    return f


def g_tk(lv):
    return [lambda: r.randint(150, 999), lambda: r.randint(1000, 9999), lambda: F(r.randint(10001, 99999), 100)][lv]


TK = [[(g_tk(0), tk('tambah', 0), tk('tambah', 0), tk_alt(0)), (g_tk(0), tk('tambah', 0), tk('kurang', 0), tk_alt(0))],
      [(g_tk(1), tk('tambah', 1), tk('kurang', 1), tk_alt(1)), (g_tk(1), tk('kurang', 1), tk('kurang', 1), tk_alt(1)),
       (g_tk(1), tk('tiga', 1), tk('tambah', 1), tk_alt(1))],
      [(g_tk(2), tk('tiga', 2), tk('tiga', 2), tk_alt(2)), (g_tk(2), tk('tambah', 2), tk('tiga', 2), tk_alt(2)),
       (g_tk(2), tk('kurang', 2), tk('tiga', 2), tk_alt(2))]]


# ---------- tipe 3: pecahan, desimal, persen ----------
PP0 = [(F(1, 2), ['50%', '1/2', '0,5']), (F(1, 4), ['25%', '1/4', '0,25']), (F(3, 4), ['75%', '3/4', '0,75']),
       (F(1, 5), ['20%', '1/5', '0,2']), (F(2, 5), ['40%', '2/5', '0,4']), (F(1, 10), ['10%', '1/10', '0,1'])]
PP1 = [(F(1, 8), ['12,5%', '1/8', '0,125']), (F(3, 8), ['37,5%', '3/8', '0,375']), (F(5, 8), ['62,5%', '5/8', '0,625']),
       (F(7, 8), ['87,5%', '7/8', '0,875']), (F(3, 5), ['60%', '3/5', '0,6']), (F(4, 5), ['80%', '4/5', '0,8']),
       (F(3, 20), ['15%', '3/20', '0,15']), (F(6, 5), ['120%', '6/5', '1,2']), (F(3, 2), ['150%', '3/2', '1,5'])]
PP2 = [(F(1, 3), ['33⅓%', '1/3']), (F(2, 3), ['66⅔%', '2/3']), (F(1, 6), ['16⅔%', '1/6']), (F(5, 6), ['83⅓%', '5/6']),
       (F(1, 40), ['2,5%', '1/40', '0,025']), (F(5, 4), ['125%', '1¼', '1,25']), (F(9, 4), ['225%', '2¼', '2,25']),
       (F(7, 40), ['17,5%', '7/40', '0,175']), (F(1, 16), ['6,25%', '1/16', '0,0625'])]
PPK = [PP0, PP0 + PP1, PP1 + PP2]
DD = [F(1, 5), F(1, 4), F(2, 5), F(1, 2), F(1, 25), F(1, 20), F(2, 25), F(3, 25), F(6, 5), F(1, 8)]


def kali_pecahan(q, t, N, V):
    """Penjelasan bentuk "t × N" dengan t bernilai pecahan q."""
    if t != fr(q):
        return f'{t} × {n(N)} = {fr(q)} × {n(N)} = {n(V)}'
    if q.numerator == 1:
        return f'{t} × {n(N)} = {n(N)} ÷ {q.denominator} = {n(V)}'
    return f'{t} × {n(N)} = {n(N)} ÷ {q.denominator} × {q.numerator} = {n(V)}'


def pp_kali(lv):
    def f(V):
        for _ in range(30):
            q, bentuk = r.choice(PPK[lv])
            N = V / q
            if N.denominator == 1 and 2 <= N <= 99_999 and N != V:
                t = r.choice(bentuk)
                return S(f'{t} × {n(N)}', V, kali_pecahan(q, t, N, V))
    return f


def pp_bagi(V):
    d = r.choice(DD)
    c, k = V * d, 10 ** len(n(d).split(',')[1])
    return S(f'{n(c)} ÷ {n(d)}', V, f'{n(c)} ÷ {n(d)} = {n(c * k)} ÷ {n(d * k)} = {n(V)}')


def pp_dua(V):
    for _ in range(30):
        (q1, b1), (q2, b2) = r.sample(PPK[2], 2)
        N = V / (q1 * q2)
        if N.denominator == 1 and 2 <= N <= 99_999:
            return S(f'{r.choice(b1)} × {r.choice(b2)} × {n(N)}', V, f'{fr(q1)} × {fr(q2)} × {n(N)} = {n(V)}')


def pp_alt(V):
    W = V + r.choice((-1, 1)) * r.randint(1, max(2, int(V) // 8))
    return W if W > 1 else V + 1


def g_pp(lv):
    return [lambda: r.randint(5, 200), lambda: r.randint(10, 600), lambda: r.randint(10, 1500)][lv]


PP = [[(g_pp(0), pp_kali(0), pp_kali(0), pp_alt)],
      [(g_pp(1), pp_kali(1), pp_kali(1), pp_alt), (g_pp(1), pp_kali(1), pp_bagi, pp_alt)],
      [(g_pp(2), pp_dua, pp_kali(2), pp_alt), (g_pp(2), pp_kali(2), pp_kali(2), pp_alt), (g_pp(2), pp_dua, pp_bagi, pp_alt)]]


# ---------- tipe 4: pangkat dan akar ----------
TRIPEL = [(20, 21, 29), (12, 35, 37), (9, 40, 41), (28, 45, 53), (11, 60, 61), (33, 56, 65), (16, 63, 65), (48, 55, 73),
          (13, 84, 85), (36, 77, 85), (39, 80, 89), (65, 72, 97), (15, 20, 25), (18, 24, 30), (21, 28, 35), (24, 32, 40),
          (10, 24, 26), (15, 36, 39), (7, 24, 25), (8, 15, 17), (24, 45, 51), (30, 40, 50), (20, 48, 52)]


def pa_kuadrat(V):
    k = math.isqrt(int(V)) if V.denominator == 1 else 0
    if k > 1 and k * k == V:
        return S(f'{k}²', V, f'{k}² = {n(V)}', ud=int(V) % 10, sat=(fk(k, k), []))


def pa_kubik(V):
    k = round(float(V) ** (1 / 3))
    if k > 1 and k ** 3 == V:
        return S(f'{k}³', V, f'{k}³ = {n(V)}', ud=int(V) % 10, sat=(fk(k, k, k), []))


def pa_kali(V):
    p = pas(V, (2, 99), (2, 999))
    if p and p[0] != p[1]:
        return S(f'{n(p[0])} × {n(p[1])}', V, ud=int(V) % 10, sat=(fk(*p), []), bk=('kali', *p))


def pa_tambah(V):
    a = r.randint(2, int(V) - 2)
    return S(f'{a} + {int(V) - a}', V, ud=int(V) % 10, sat=(ek(f'{a % 10} + {(int(V) - a) % 10}'), []), bk=('tambah', a, int(V) - a))


def pa_akar(V):
    if V.denominator == 1 and 2 < V <= 316:
        N = V * V
        return S(f'√{n(N)}', V, f'√{n(N)} = {n(V)}, karena {n(V)}² = {n(N)}')


def pa_selisih(V):
    V = int(V)
    c = []
    for p in range(1, math.isqrt(V) + 1):
        q = V // p
        if V % p == 0 and (q - p) % 2 == 0 and q - p >= 4 and (q + p) // 2 <= 150:
            c.append(((q + p) // 2, (q - p) // 2))
    if c:
        a, b = r.choice(c)
        return S(f'{a}² − {b}²', V, f'{a}² − {b}² = ({a} + {b}) × ({a} − {b}) = {a + b} × {a - b} = {n(V)}', ud=V % 10,
                 sat=(ek(f'{a % 10}² − {b % 10}²'), []))


def pa_jum(V):
    V = int(V)
    c = [(a, math.isqrt(V - a * a)) for a in range(2, math.isqrt(V) + 1)
         if math.isqrt(V - a * a) ** 2 == V - a * a and 2 <= math.isqrt(V - a * a) < a]
    if c:
        a, b = r.choice(c)
        return S(f'{a}² + {b}²', V, f'{a}² + {b}² = {n(a * a)} + {n(b * b)} = {n(V)}', ud=V % 10,
                 sat=(ek(f'{a % 10}² + {b % 10}²'), []))


def pa_pangkat(base):
    def f(V):
        e = round(math.log(V, base))
        if base ** e != V or e < 4:
            return None
        j, m = r.choice([(j, e // j) for j in range(1, e) if e % j == 0 and e // j >= 2])
        B = base ** j
        how = f'{B}{sup(m)}' if j == 1 else f'{B}{sup(m)} = ({base}{sup(j)}){sup(m)} = {base}{sup(e)}'
        return S(f'{n(B)}{sup(m)}', V, how)
    return f


def pa_akarkali(V):
    V = int(V)
    for s in r.sample([2, 3, 5, 6, 7, 10], 6):
        p = pas(V // s, (1, 30), (1, 30)) if V % s == 0 else None
        if p and p[0] != p[1] and s * max(p) ** 2 <= 2000:
            a, b = s * p[0] ** 2, s * p[1] ** 2
            return S(f'√{n(a)} × √{n(b)}', V, f'√{n(a)} × √{n(b)} = √{n(a * b)} = {n(V)}')


def kali_basis(base):
    def f(V):
        return V * base if r.random() < .5 else V / base
    return f


def dekat(k):
    def f(V):
        return V + r.choice((-1, 1)) * r.randint(1, k)
    return f


def tetangga_kuadrat(V):
    return (math.isqrt(int(V)) + r.choice((-1, 1))) ** 2


def g_selisih():
    a = r.randint(20, 99)
    return a * a - r.randint(5, a - 5) ** 2


PA = [[(lambda: r.randint(11, 30) ** 2, pa_kuadrat, pa_kali), (lambda: r.randint(11, 40), pa_akar, pa_tambah, dekat(3)),
       (lambda: r.randint(3, 12) ** 3, pa_kubik, pa_kali)],
      [(g_selisih, pa_selisih, pa_kali), (lambda: r.randint(20, 99), pa_akar, pa_kali, dekat(5)),
       (lambda: 2 ** r.randint(6, 12), pa_pangkat(2), pa_pangkat(2), kali_basis(2)),
       (lambda: r.randint(15, 40) ** 2, pa_kuadrat, pa_selisih)],
      [(lambda: r.choice(TRIPEL)[2] ** 2, pa_jum, pa_kuadrat, tetangga_kuadrat),
       (lambda: r.randint(6, 60), pa_akarkali, pa_akar, dekat(3)),
       (lambda: 3 ** r.randint(4, 10), pa_pangkat(3), pa_pangkat(3), kali_basis(3)),
       (g_selisih, pa_selisih, pa_selisih)]]


# ---------- tipe 5: operasi campuran ----------
def co_kt(dr, er, gr, tanda):
    """d × e ± g"""
    def f(V):
        g = r.randint(*gr)
        p = pas(V - g if tanda == '+' else V + g, dr, er)
        if p:
            d, e = p
            t = f'{n(d)} × {n(e)} {tanda} {n(g)}'
            return S(t, V, f'{t} = {n(d * e)} {tanda} {n(g)} = {n(V)}', ud=int(V) % 10, sat=(ek(f'{d % 10} × {e % 10} {tanda} {g % 10}'), []))
    return f


def co_kurung(sr, tanda):
    """(p ± q) × s"""
    def f(V):
        s = r.randint(*sr)
        if V % s or V // s < 5:
            return None
        m = int(V) // s
        if tanda == '+':
            p = r.randint(1, m - 1)
            t, e = f'({n(p)} + {n(m - p)}) × {s}', f'({p % 10} + {(m - p) % 10}) × {s % 10}'
        else:
            q = r.randint(2, m)
            t, e = f'({n(m + q)} − {n(q)}) × {s}', f'({(m + q) % 10} − {q % 10}) × {s % 10}'
        return S(t, V, f'{t} = {n(m)} × {s} = {n(V)}', ud=int(V) % 10, sat=(ek(e), []))
    return f


def co_bagi(V):
    k, h = r.randint(2, 60), r.randint(2, 9)
    if V - k >= 2:
        t = f'{n((V - k) * h)} ÷ {h} + {k}'
        return S(t, V, f'{t} = {n(V - k)} + {k} = {n(V)}')


TRIK = {99: lambda a: f'{n(a)} × 100 − {n(a)} = {n(a * 100)} − {n(a)}',
        101: lambda a: f'{n(a)} × 100 + {n(a)} = {n(a * 100)} + {n(a)}',
        25: lambda a: f'{n(a)} × 100 ÷ 4 = {n(a * 100)} ÷ 4',
        125: lambda a: f'{n(a)} × 1.000 ÷ 8 = {n(a * 1000)} ÷ 8',
        11: lambda a: f'{n(a)} × 10 + {n(a)} = {n(a * 10)} + {n(a)}'}


def trik(k):
    def f(V):
        if V % k == 0:
            a = int(V) // k
            return S(f'{n(a)} × {k}', V, f'{n(a)} × {k} = {TRIK[k](a)} = {n(V)}', ud=int(V) % 10, sat=(fk(a, k), []))
    return f


def distributif(V):
    if V % 100 == 0:
        a, b = int(V) // 100, r.randint(11, 89)
        return S(f'{n(a)} × {b} + {n(a)} × {100 - b}', V, f'{n(a)} × ({b} + {100 - b}) = {n(a)} × 100 = {n(V)}', ud=0,
                 sat=(ek(f'{a % 10} × {b % 10} + {a % 10} × {(100 - b) % 10}'), []))


def ratusan(V):
    x = int(V) // 100 + 1
    y = 100 * x - int(V)
    if 0 < y < 100:
        return S(f'{n(100 * x)} − {y}', V, ud=int(V) % 10, sat=(ek(f'0 − {y % 10}'), []))


CO = [[(lambda: r.randint(30, 400), co_kt((2, 9), (11, 60), (2, 30), '+'), co_kt((2, 9), (11, 60), (2, 30), '−')),
       (lambda: r.randint(30, 400), co_kt((2, 9), (11, 60), (2, 30), '+'), co_kurung((2, 9), '+'))],
      [(lambda: r.randint(200, 3000), co_bagi, co_kt((11, 40), (11, 99), (11, 99), '+')),
       (lambda: r.randint(200, 3000), co_kurung((3, 25), '−'), co_kt((11, 40), (11, 99), (11, 99), '−')),
       (lambda: r.randint(200, 3000), co_kt((11, 40), (11, 99), (11, 99), '+'), co_kurung((3, 25), '+')),
       (lambda: 11 * r.randint(12, 99), trik(11), co_kt((2, 9), (11, 199), (2, 30), '+'))],
      [(lambda: 99 * r.randint(12, 99), trik(99), ratusan),
       (lambda: 101 * r.randint(12, 99), trik(101), co_kt((11, 60), (11, 999), (11, 99), '+')),
       (lambda: 25 * r.randint(12, 199), trik(25), co_kurung((3, 25), '+')),
       (lambda: 125 * r.randint(8, 99), trik(125), co_kt((11, 60), (11, 999), (11, 99), '−')),
       (lambda: 100 * r.randint(12, 99), distributif, co_kurung((11, 40), '−'))]]


# ---------- tipe 6: perkalian murni, tipe 7: pembagian murni ----------
KK = [[(lambda: r.randint(11, 99) * r.randint(11, 60), kali((11, 99), (11, 99)), kali((11, 99), (11, 199)))],
      [(lambda: r.randint(100, 499) * r.randint(100, 499), kali((100, 499), (100, 999)), kali((100, 499), (100, 999)))],
      [(lambda: r.randint(12, 99) * r.randint(1000, 4000), kali((11, 99), (1000, 9999)), kali((100, 999), (100, 9999)))]]
BB = [[(lambda: r.randint(11, 60), bagi((11, 60)), bagi((11, 60)))],
      [(lambda: r.randint(20, 99), bagi((21, 99)), bagi((21, 99)))],
      [(lambda: r.randint(100, 400), bagi((100, 250)), bagi((100, 250)))]]


# ---------- tipe 8: tiap pilihan A-E boleh memakai operasi berbeda ----------
def campur(lv):
    ops = [kali(*[((2, 9), (11, 199)), ((11, 99), (11, 99)), ((11, 99), (100, 999))][lv]),
           bagi([(2, 9), (3, 25), (11, 60)][lv]), tk('tambah', 0), tk('kurang', 0)]
    g = [lambda: r.randint(50, 999), lambda: r.randint(200, 5000), lambda: r.randint(1000, 50000)][lv]
    return [(g, a, b) for i, a in enumerate(ops) for b in ops[i:]]


# ---------- penyusun soal ----------
TIPE = [
    ('Kali dan Bagi', KB,
     'Ubah pembagian menjadi perkalian dengan kali silang: a × b sama dengan c ÷ d berarti a × b × d harus sama dengan c. '
     'Pembagi desimal: ÷ 0,5 = × 2, ÷ 0,25 = × 4, ÷ 0,2 = × 5, ÷ 0,125 = × 8, ÷ 1,25 = × 4/5, ÷ 1,5 = × 2/3, ÷ 2,5 = × 2/5.',
     lambda lv: 'kali silang dulu, lalu bandingkan digit satuannya'),
    ('Tambah dan Kurang', TK,
     'Kompensasi. Pada penjumlahan, kalau satu angka naik k, angka lain harus turun k (487 + 365 = 500 + 352). '
     'Pada pengurangan, kedua angka naik atau turun bersama (812 − 297 = 815 − 300). Bandingkan selisih antarangka, tidak perlu menghitung total.',
     lambda lv: 'jumlahkan atau kurangkan angka ' + ('perseratusnya' if lv == 2 else 'satuannya') + ' saja'),
    ('Pecahan, Desimal, Persen', PP,
     'Ubah semuanya ke pecahan dulu (12,5% = 1/8, 0,375 = 3/8, 33⅓% = 1/3, 1,25 = 5/4), lalu bagi angka bulatnya dengan penyebut '
     'sebelum dikali pembilang. Pembagian desimal: geser koma pembilang dan penyebut sama banyak (4,8 ÷ 0,06 = 480 ÷ 6).', None),
    ('Pangkat dan Akar', PA,
     'Pakai sifat pangkat: a² − b² = (a + b)(a − b), (aᵐ)ⁿ = aᵐˣⁿ, √a × √b = √(a × b). Untuk akar, lihat angka satuannya: '
     'kuadrat berakhiran 1 → akar berakhiran 1/9, 4 → 2/8, 9 → 3/7, 6 → 4/6, 5 → 5, 0 → 0. Bilangan berakhiran 2, 3, 7, 8 pasti bukan kuadrat.',
     lambda lv: 'digit satuan kuadrat cukup dari digit satuan bilangannya'),
    ('Operasi Campuran', CO,
     'Kerjakan kali dan bagi dulu, baru tambah dan kurang, kecuali ada kurung. Trik: × 99 = × 100 lalu kurangi sekali, '
     '× 101 = × 100 lalu tambah sekali, × 11 = × 10 lalu tambah sekali, × 25 = × 100 ÷ 4, × 125 = × 1.000 ÷ 8, a × b + a × c = a × (b + c).',
     lambda lv: 'kerjakan digit satuannya saja, mengikuti urutan operasi'),
    ('Perkalian', KK,
     'Rasio berlawanan: kalau satu faktor dikali k, faktor lainnya harus dibagi k (49 × 54 = 147 × 18, karena 49 × 3 = 147 dan 54 ÷ 3 = 18). '
     'Kalau kelipatannya tidak kelihatan, cari faktor yang sama (365 × 105 = 219 × 175, karena 365 = 5 × 73, 219 = 3 × 73, 105 = 3 × 35, 175 = 5 × 35).',
     lambda lv: 'kalikan digit satuan kedua faktor di tiap ruas'),
    ('Pembagian', BB,
     'Rasio searah: c ÷ d sama dengan e ÷ f kalau c dan e dikali bilangan yang sama dengan d dan f '
     '(684 ÷ 38 = 468 ÷ 26, karena 684 : 468 = 38 : 26 = 19 : 13). Atau kali silang: c × f harus sama dengan e × d. Kalau angkanya kecil, langsung bagi saja.',
     lambda lv: 'kali silang dulu, lalu bandingkan digit satuannya'),
    ('Kali, Bagi, Tambah, Kurang', [campur(0), campur(1), campur(2)],
     'Setiap pilihan bisa memakai operasi berbeda. Mulai dari pilihan yang paling cepat: tambah-kurang (kompensasi), lalu kali-kali (rasio berlawanan), '
     'terakhir yang ada pembagiannya (kali silang: c ÷ d sama dengan X berarti c = X × d).',
     lambda lv: 'kali silang dulu kalau ada pembagian, lalu bandingkan digit satuannya'),
]
TANYA = {'sama': ['Pasangan bentuk hitung yang nilainya sama adalah ...', 'Pasangan bentuk hitung yang bernilai tepat sama adalah ...',
                  'Pasangan bentuk hitung yang hasilnya sama adalah ...'],
         'benar': ['Pernyataan yang benar adalah ...'],
         'tidak': ['Pasangan bentuk hitung yang TIDAK menunjukkan nilai yang sama adalah ...']}


def pasangan(resep, lv, jujur):
    gen, tl, tr, *alt = resep
    for _ in range(300):
        V = F(gen())
        L = tl(V)
        if not L:
            continue
        W = V if jujur else (alt[0](V) if alt else geser(V, lv))
        R = tr(F(W))
        # "14 × 53" vs "53 × 14" cuma ditukar urutannya, terlalu gampang
        if R and sorted(L['t'].split(' × ')) != sorted(R['t'].split(' × ')) and (L['v'] == R['v']) == jujur:
            return (R, L) if r.random() < .5 else (L, R)
    raise RuntimeError(f'resep {tl.__name__}/{tr.__name__} level {lv} gagal')


def cocok(L, R):
    """Hasil saringan digit satuan: True/False, atau None kalau bentuknya tidak bisa disaring."""
    if L['nd'] and R['nd']:
        return L['nd'][0] * R['nd'][1] % 10 == R['nd'][0] * L['nd'][1] % 10
    if L['ud'] is not None and R['ud'] is not None:
        return L['ud'] == R['ud']


def gabung(xs):
    return xs[0] if len(xs) == 1 else xs[0] + ' dan ' + xs[1] if len(xs) == 2 else ', '.join(xs[:-1]) + ', dan ' + xs[-1]


def tampil(items):
    """Teks satu ruas di langkah saringan beserta angka akhirannya."""
    if len(items) == 1 and not items[0][2]:
        return f'{items[0][3]} (akhiran {items[0][1]})', items[0][1]
    e = items[0][0] if len(items) == 1 else ' × '.join(f'({x[0]})' if x[2] else x[0] for x in items)
    v = math.prod(x[1] for x in items)
    return (f'{e} = {v} (akhiran {v % 10})' if v >= 0 else f'{e} → akhiran {v % 10}'), v % 10


def silang(L, R):
    """Saringan digit satuan satu pilihan (pembagi dipindah ke ruas seberang = kali silang)."""
    if not (L['sat'] and R['sat']):
        return None
    if min(L['v'], R['v']) > 0 and max(L['v'], R['v']) >= 5 * min(L['v'], R['v']):  # beda jauh: kelihatan tanpa menghitung
        return L['t'], R['t'], False, f"ruas {'kiri' if L['v'] < R['v'] else 'kanan'} jauh lebih kecil"
    ta, da = tampil(L['sat'][0] + fk(*R['sat'][1]))
    tb, db = tampil(R['sat'][0] + fk(*L['sat'][1]))
    assert (da == db) == cocok(L, R), (L['t'], R['t'])
    return ta, tb, da == db, ''


def hasil(ok):
    return ' → sama' if ok else ' → tidak sama'


# Coret ala manusia: hanya pakai ciri habis dibagi yang dihafal (10, 2/4/8, 5/25, 3/9, 11, 7) dan kelipatan yang kelihatan (dobel, tiga kali).
CIRI = [(10, 100), (2, 8), (5, 25), (3, 9), (11, 11), (7, 7)]  # (faktor, batas pangkat yang masih gampang dilihat)
MAKS = {7: 140, 11: 999}  # habis dibagi 7 / 11 hanya kelihatan untuk angka kecil
KECIL = [2, 5, 3, 11, 7]
# angka yang biasanya sudah hafal: perkalian tabel 3–12, kuadrat 13–32, pangkat tiga 5–12
HAFAL = {}
for a in range(3, 13):
    for b in range(a, 13):
        HAFAL.setdefault(a * b, []).append((a, b))
for k in range(13, 33):
    HAFAL.setdefault(k * k, []).append((k, k))
for k in range(5, 13):
    HAFAL.setdefault(k ** 3, []).append((k, k, k))


def kali_teks(xs):
    xs = [x for x in xs if x != 1] or [1]
    return ' × '.join(n(x) for x in xs)


def alasan_coret(p, g, x, y):
    if p == 10:
        return f'{n(x)} dan {n(y)} sama-sama berakhiran {"00" if g == 100 else "0"}'
    if p == 2:
        return f'{n(x)} dan {n(y)} sama-sama genap' if g == 2 else f'{n(x)} dan {n(y)} sama-sama habis dibagi {g}'
    if p == 3:
        return f'jumlah digit {n(x)} dan {n(y)} sama-sama habis dibagi {g}'
    return f'{n(x)} dan {n(y)} sama-sama habis dibagi {g}'


def bagian(x, p, batas):
    """Pangkat p terbesar (sampai batas) yang membagi x."""
    g = 1
    while x % (g * p) == 0 and g * p <= batas:
        g *= p
    return g


NL = chr(10)


def pec(g, q):
    return n(g) if q == 1 else f'{n(g)} × {n(q)}'


def potong(kiri, kanan, silang=False):
    """Coret faktor yang sama di kedua ruas, ditulis sebagai rantai persamaan dengan penjelasan di dalam kurung."""
    L, R, rantai = list(kiri), list(kanan), []
    sama = lambda: sorted(x for x in L if x != 1) == sorted(x for x in R if x != 1)

    def bentuk(ex=None):
        ex = ex or {}
        f = lambda xs, k: ' × '.join(ex.get((k, i)) or n(x) for i, x in enumerate(xs) if x != 1 or (k, i) in ex) or '1'
        return f'{f(L, 0)} = {f(R, 1)}'

    def tulis(ket=''):
        rantai.append(bentuk() + (f' ({ket})' if ket else ''))

    def coret(g, i, j, ket, ex):
        """Satu baris: bentuk terurai → bentuk setelah faktor g dicoret, penjelasan di kurung."""
        cg = n(g)  # faktor yang dicoret diberi ~~...~~ (frontend menampilkannya sebagai coretan)
        ex = {k: '~~' + cg + '~~' + v[len(cg):] for k, v in ex.items()}
        for k in ((0, i), (1, j)):
            ex.setdefault(k, '~~' + cg + '~~')
        terurai = bentuk(ex)
        L[i] //= g
        R[j] //= g
        rantai.append(f'{terurai} → {bentuk()} ({ket}, coret {n(g)})')

    def timpang():
        """Kedua ruas beda jauh (5 kali lipat atau lebih): kelihatan tidak sama tanpa menghitung."""
        pl, pr = math.prod(L), math.prod(R)
        return max(pl, pr) >= 5 * min(pl, pr)

    def alasan_timpang():
        kecil, besar = ('kiri', 'kanan') if math.prod(L) < math.prod(R) else ('kanan', 'kiri')
        return f'ruas {kecil} jauh lebih kecil daripada ruas {besar}' + hasil(False)

    if timpang():  # sudah timpang sebelum dicoret
        return bentuk() + ': ' + alasan_timpang()
    tulis('kali silang' if silang else '')
    satu_ = lambda xs: math.prod(x % 10 for x in xs) % 10
    langsung = False

    def mudah():
        """Sisa gampang dihitung di kepala: tiap ruas satu angka, atau dua faktor dengan faktor kecil (79 × 5)."""
        for xs in (L, R):
            f = [x for x in xs if x != 1]
            if len(f) > 2 or (len(f) == 2 and (min(f) > 10 or math.prod(f) > 2000)):
                return False
        return True

    while not sama():
        if len(rantai) > 1 and (timpang() or satu_(L) != satu_(R)):  # timpang atau satuan sudah beda setelah dikecilkan: tidak perlu dicoret sampai habis
            break
        if len(rantai) > 1 and mudah():  # mis. 395 = 79 × 5: langsung dihitung, tidak perlu dicoret lagi
            langsung = True
            break
        # 1. kelipatan yang kelihatan: sama persis, dobel, tiga kali, empat kali
        jelas = [(i, j) for i, x in enumerate(L) for j, y in enumerate(R)
                 if x > 1 and y > 1 and max(x, y) % min(x, y) == 0 and max(x, y) // min(x, y) <= 4]
        if jelas:
            i, j = min(jelas, key=lambda c: max(L[c[0]], R[c[1]]) // min(L[c[0]], R[c[1]]))
            x, y = L[i], R[j]
            g = min(x, y)
            besar = max(x, y)
            ex = {} if x == y else {((0, i) if x > y else (1, j)): pec(g, besar // g)}
            coret(g, i, j, f'{n(besar)} = {pec(g, besar // g)}', ex)
            continue
        # 1b. dua angka yang perbandingannya kecil (720 : 480 = 3 : 2): bagi dengan faktor persekutuannya
        pas = [(math.gcd(x, y), i, j) for i, x in enumerate(L) for j, y in enumerate(R)
               if x > 1 and y > 1 and math.gcd(x, y) > 1 and max(x, y) // math.gcd(x, y) <= 6]
        if pas:
            g, i, j = max(pas)
            x, y = L[i], R[j]
            coret(g, i, j, f'{n(x)} = {pec(g, x // g)}, {n(y)} = {pec(g, y // g)}', {(0, i): pec(g, x // g), (1, j): pec(g, y // g)})
            continue
        # 2. angka hafalan (144 = 12 × 12, 56 = 7 × 8), dipecah lalu dicoret
        pecah = next(((k, i, f, a, j) for k, xs, ys in ((0, L, R), (1, R, L)) for i, x in enumerate(xs) for f in HAFAL.get(x, ())
                      for a in f for j, y in enumerate(ys)
                      if y > 1 and max(a, y) % min(a, y) == 0 and max(a, y) // min(a, y) <= 4), None)
        if pecah:
            k, i, f, a, j = pecah
            xs = L if k == 0 else R
            x = xs[i]
            xs[i:i + 1] = list(f)
            tulis(f'{n(x)} = {kali_teks(f)}')
            continue
        # 3. ciri habis dibagi
        for p, batas in CIRI:
            calon = [(min(bagian(x, p, batas), bagian(y, p, batas)), i, j) for i, x in enumerate(L) for j, y in enumerate(R)
                     if max(x, y) <= MAKS.get(p, x + y)]
            if not calon:
                continue
            g, i, j = max(calon)
            if g > 1:
                x, y = L[i], R[j]
                coret(g, i, j, f'{alasan_coret(p, g, x, y)}' + ''.join(f', {n(v)} = {pec(g, v // g)}' for v in (x, y) if v != g),
                      {(0, i): pec(g, x // g), (1, j): pec(g, y // g)})
                break
        else:
            break
    awal = '' if len(rantai) > 1 else 'Tidak ada faktor yang gampang dicoret. '
    sisa = f'Sisa {kali_teks(L)} dan {kali_teks(R)}'
    if sama():
        return NL.join(rantai) + NL + sisa + hasil(True)
    if timpang():
        return NL.join(rantai) + NL + sisa + ': ' + alasan_timpang()
    if langsung:
        hit = '; '.join(f'{kali_teks(xs)} = {n(math.prod(xs))}' for xs in (L, R) if len([x for x in xs if x != 1]) > 1)
        return NL.join(rantai) + NL + sisa + (f', tinggal dihitung: {hit}' if hit else '') + hasil(math.prod(L) == math.prod(R))
    ujung = None
    # satuan lagi setelah dikecilkan: angka 0 dan 5 sudah hilang, jadi saringan satuan berguna kembali
    sl, sr = math.prod(x % 10 for x in L) % 10, math.prod(x % 10 for x in R) % 10
    if sl != sr:
        sat = lambda xs: ' × '.join(n(x) for x in xs if x != 1)
        ujung = f'Cek satuan: {sat(L)} berakhiran {sl}, {sat(R)} berakhiran {sr}, beda' + hasil(False)
    for p in ([] if ujung else KECIL):
        x = next((x for x in L + R if x % p == 0 and x <= MAKS.get(p, x)), None)
        if x and (all(y % p for y in R) if x in L else all(y % p for y in L)):
            ruas, lain = ('kiri', 'kanan') if x in L else ('kanan', 'kiri')
            ujung = f'{sisa}; {n(x)} di ruas {ruas} habis dibagi {p}, ruas {lain} tidak' + hasil(False)
            break
    pl, pr = math.prod(L), math.prod(R)
    dl, dr = math.prod(x % 100 for x in L) % 100, math.prod(x % 100 for x in R) % 100
    if not ujung and dl != dr and max(pl, pr) >= 10_000:
        dua = lambda xs: ' × '.join(f'{x % 100:02d}' for x in xs if x != 1)
        ujung = f'{sisa}. Cek 2 digit terakhir: {dua(L)} berakhiran {dl:02d}, {dua(R)} berakhiran {dr:02d}, beda' + hasil(False)
    if not ujung:
        hit = '; '.join(f'{kali_teks(xs)} = {n(math.prod(xs))}' for xs in (L, R) if len([x for x in xs if x != 1]) > 1)
        ujung = f'{sisa}, tinggal dihitung: {hit}' + hasil(pl == pr)
    return NL.join(rantai) + NL + awal + ujung


def kali_bagi(bk):
    """(faktor yang dikali, pembagi) dari bentuk perkalian/pembagian."""
    if bk[0] == 'kali':
        return list(bk[1:]), []
    if bk[0] == 'bagi':
        return [bk[1]], [bk[2]]
    if bk[0] == 'kalibagi':
        return list(bk[1:3]), [bk[3]]


def geser_teks(k):
    return f'naik {n(abs(k))}' if k > 0 else f'turun {n(abs(k))}'


def kompensasi(bentuk, a, b, c, d):
    """a ± b vs c ± d: tambah = naik-turun berlawanan, kurang = naik-turun bersama."""
    if bentuk == 'tambah':
        x, x2, y, y2 = min([(a, b, c, d), (a, b, d, c), (b, a, c, d), (b, a, d, c)], key=lambda t: abs(t[0] - t[2]))
        k = y - x
        if k == 0:
            return f'{n(x)} ada di kedua ruas, jadi {n(x2)} harus sama dengan {n(y2)}' + hasil(x2 == y2)
        e = x2 - k
        return (f'{n(x)} {geser_teks(k)} jadi {n(y)}, maka {n(x2)} harus {geser_teks(-k)} = {n(e)}'
                + ('' if e == y2 else f', tetapi yang tertulis {n(y2)}') + hasil(e == y2))
    k = c - a
    if k == 0:
        return f'{n(a)} ada di kedua ruas, jadi {n(b)} harus sama dengan {n(d)}' + hasil(b == d)
    e = b + k
    return (f'{n(a)} {geser_teks(k)} jadi {n(c)}, maka {n(b)} juga harus {geser_teks(k)} = {n(e)}'
            + ('' if e == d else f', tetapi yang tertulis {n(d)}') + hasil(e == d))


def cek(L, R):
    """Cara cepat untuk satu pilihan; kalau tidak ada bentuk khusus, tampilkan hitungan kedua ruas."""
    bl, br = L['bk'], R['bk']
    t = None
    if bl and br:
        ml, mr = kali_bagi(bl), kali_bagi(br)
        if ml and mr:
            kiri, kanan = ml[0] + mr[1], mr[0] + ml[1]
            t = potong(kiri, kanan, bool(ml[1] or mr[1]))
        elif bl[0] == br[0]:
            t = kompensasi(bl[0], *bl[1:], *br[1:])
    t = t or f'{L["how"]}; {R["how"]}' + hasil(L['v'] == R['v'])
    assert t.endswith(hasil(L['v'] == R['v'])), t
    return t


def rasio(p, q):
    """p/q sebagai "dikali 3", "dibagi 2", atau "dikali 4/3"."""
    return f'dikali {p}' if q == 1 else f'dibagi {q}' if p == 1 else f'dikali {p}/{q}'


def sederhana(a, c):
    """Perbandingan c/a, kalau cukup sederhana untuk dilihat (pembilang dan penyebut paling besar 12) dan bukan 1."""
    q = F(c, a)
    return q if q != 1 and max(q.numerator, q.denominator) <= 12 else None


def cepat_khusus(L, R):
    """Cara cepat khusus pasangan yang sama nilainya (perkalian murni atau pembagian murni); None kalau tidak ada bentuk sederhana."""
    bl, br = L['bk'], R['bk']
    if not (bl and br and bl[0] == br[0] and bl[0] in ('kali', 'bagi')):
        return None
    a, b = bl[1:], br[1:]
    if bl[0] == 'bagi':
        if L['v'].denominator == 1:
            return f'pasangan benar memiliki hasil bagi {n(L["v"])} pada kedua ruas. Uji dengan perkalian silang: a × d = c × b.'
        q = sederhana(a[0], b[0])
        if q and a[1] * q == b[1]:
            return (f'{n(a[0])} menjadi {n(b[0])} ({rasio(q.numerator, q.denominator)}), maka {n(a[1])} harus '
                    f'{rasio(q.numerator, q.denominator)} menjadi {n(b[1])}. Karena pembilang dan penyebut berubah dengan perbandingan sama, nilai bagi tetap sama.')
        return None
    if len(a) == 2 and len(b) == 2:
        calon = [(sederhana(x, y), x, y, z, w) for x, y, z, w in ((a[0], b[0], a[1], b[1]), (a[0], b[1], a[1], b[0]))]
        calon = [c for c in calon if c[0]]
        if not calon:
            return None
        q, x, y, z, w = min(calon, key=lambda c: max(c[0].numerator, c[0].denominator))
        return (f'{n(x)} menjadi {n(y)} ({rasio(q.numerator, q.denominator)}), maka {n(z)} harus '
                f'{rasio(q.denominator, q.numerator)} menjadi {n(w)}. Karena faktor yang naik dan turun saling meniadakan, hasil kali tetap sama.')
    if len(a) == 3 and len(b) == 3:
        for u in a:
            if u in b:
                sa, sb = list(a), list(b)
                sa.remove(u)
                sb.remove(u)
                calon = [((x, y), (z, w)) for (x, y), (z, w) in (((sa[0], sb[0]), (sa[1], sb[1])), ((sa[0], sb[1]), (sa[1], sb[0])))
                         if x != y and z != w and sederhana(x, y) and sederhana(z, w)]
                if calon:
                    (x, y), (z, w) = min(calon, key=lambda c: max(sederhana(*c[0]).numerator, sederhana(*c[0]).denominator))
                    return (f'faktor {n(x)} menjadi {n(y)} dan faktor {n(z)} menjadi {n(w)} saling meniadakan, '
                            f'sedangkan faktor {n(u)} tidak berubah, sehingga hasil kali tetap sama.')
    return None


def bahas_dari(ops, ki, mode, lv, cepat, cara):
    """Pembahasan lengkap (saring digit satuan, cek cara cepat, jawaban) dari lima pasang ruas."""
    kunci = 'ABCDE'[ki]
    sar = [silang(L, R) for L, R in ops]
    tanda = lambda h: ' ✓' if h == kunci else ''
    if cara and None not in sar:
        gugur = [h for h, x in zip('ABCDE', sar) if not x[2]]
        sisa = [h for h in 'ABCDE' if h not in gugur]
        bahas = (f'Langkah 1, saring digit satuan:\nCaranya: {cara(lv)}.\n' +
                 '\n'.join(f'{h}. {a} dan {b} → {"lolos" if ok else "gugur"}{" (" + ket + ")" if ket else ""}' for h, (a, b, ok, ket) in zip('ABCDE', sar)))
        if mode == 'tidak' and gugur:
            bahas += f'\nHanya {kunci} yang gugur, jadi {kunci} pasti tidak sama. Langsung ketemu, tidak perlu langkah 2.'
            cek_ini = []
        elif mode != 'tidak' and len(sisa) == 1:
            bahas += f'\nHanya {kunci} yang lolos, jadi itu jawabannya. Langkah 2 cukup untuk memastikan.'
            cek_ini = sisa
        else:
            bahas += f'\n{gabung(gugur)} gugur, sisa {gabung(sisa)}.' if gugur else '\nSemua pilihan lolos (akhirannya cocok), jadi lanjut ke langkah 2.'
            cek_ini = sisa
        if cek_ini:
            bahas += '\n\nLangkah 2, cek yang lolos dengan cara cepat:\n' + '\n'.join(
                f'{h}. {cek(*ops["ABCDE".index(h)])}{tanda(h)}' for h in cek_ini)
    else:
        bahas = 'Cek kedua ruas setiap pilihan:\n' + '\n'.join(f'{h}. {cek(L, R)}{tanda(h)}' for h, (L, R) in zip('ABCDE', ops))
    L, R = ops[ki]
    if L['v'] == R['v']:
        cepat = cepat_khusus(L, R) or cepat
    bahas += (f'\n\nCara cepat: {cepat}\n\nJawaban: {kunci}. {L["t"]} '
              f'{"sama dengan" if L["v"] == R["v"] else "tidak sama dengan"} {R["t"]}')
    return tabelkan(bahas)


def satu(nama, resep, lv, cepat, cara):
    mode = r.choices(['sama', 'benar', 'tidak'], [6, 2, 2])[0]
    ki, ops = r.randrange(5), []
    for i in range(5):
        jujur = (i == ki) != (mode == 'tidak')
        while True:
            L, R = pasangan(r.choice(resep), lv, jujur)
            if all(L['t'] not in (a['t'], b['t']) and R['t'] not in (a['t'], b['t']) for a, b in ops):
                break
        assert not jujur or cocok(L, R) is not False, (L, R)
        ops.append((L, R))
    kunci = 'ABCDE'[ki]
    teks = (f'{nama} · {LEVEL[lv]}:\n{r.choice(TANYA[mode])}\n\n' +
            '\n'.join(f'{h}. {L["t"]} sama dengan {R["t"]}' for h, (L, R) in zip('ABCDE', ops)))
    bahas = bahas_dari(ops, ki, mode, lv, cepat, cara)
    return teks, bahas, kunci


SARING = re.compile(r'^([A-E])\. (.+) dan (.+) → (gugur|lolos)(?: \((.+)\))?$')
DUA_RUAS = re.compile(r'^([A-E])\. ([^;]+); ([^;]+?) → (sama|tidak sama)( ✓)?$')
TABEL = [(SARING, lambda m: [m[1], m[2], m[3], m[4].capitalize() + (f' ({m[5]})' if m[5] else '')]),
         (DUA_RUAS, lambda m: [m[1], m[2], m[3], m[4].capitalize() + (' ✓' if m[5] else '')])]


KAND = re.compile(r'^[A-E]\. [^→;]+$')                    # judul satu pilihan: bentuk awal (tanpa panah)
COR = re.compile(r'^([^→(]+?) → ([^(]+?) \((.+)\)$')       # "terurai → hasil (keterangan, coret g)"
URAI = re.compile(r'^([^→(;:]+?) \(([^()]+)\)$')           # "bentuk (77 = 7 × 11)": angka diuraikan dulu


def rantai_tabel(ls, i):
    """Judul satu pilihan + langkah coretnya -> (banyak baris terpakai, baris tabel markdown), atau None kalau bukan rantai."""
    if not KAND.match(ls[i]):
        return None
    j, baris = i + 1, []
    while j < len(ls):
        c, u = COR.match(ls[j]), URAI.match(ls[j])
        if c:
            baris.append([c[1], c[2], c[3]])
        elif u and '=' in u[1] and '=' in u[2]:
            baris.append([u[1], '–', u[2]])
        else:
            break
        j += 1
    if not any(b[1] != '–' for b in baris):
        return None
    return j - i, [ls[i], '| Sebelum dicoret | Sesudah dicoret | Keterangan |', '|:-:|:-:|:-:|'] + ['| ' + ' | '.join(b) + ' |' for b in baris]


def tabelkan(bahas):
    """Baris pilihan yang bentuknya seragam (minimal 2 berurutan) dan langkah coret ditulis sebagai tabel markdown."""
    ls, out, i = bahas.split(NL), [], 0
    while i < len(ls):
        rt = rantai_tabel(ls, i)
        if rt:
            out += rt[1]
            i += rt[0]
            continue
        for pola, isi in TABEL:
            j, baris = i, []
            while j < len(ls) and pola.match(ls[j]):
                baris.append(isi(pola.match(ls[j])))
                j += 1
            if len(baris) >= 2:
                out += ['| Pilihan | Ruas kiri | Ruas kanan | Hasil |', '|:-:|:-:|:-:|:-:|'] + ['| ' + ' | '.join(b) + ' |' for b in baris]
                i = j
                break
        else:
            out.append(ls[i])
            i += 1
    return NL.join(out)


def sisi(t):
    """Satu ruas soal Persamaan Nilai dari .md (tiu03): "a × b", "a × b × c", atau "c ÷ d"."""
    x = [int(v.replace('.', '')) for v in re.findall(r'\d[\d.]*', t)]
    if ' ÷ ' in t:
        v = F(x[0], x[1])
        how = None if (v * 10000).denominator == 1 else f'{t} ≈ {n(F(round(float(v) * 1000), 1000))}'  # hasil bagi tidak habis
        return S(t, v, how, nd=(x[0], x[1]), sat=(fk(x[0]), [x[1]]), bk=('bagi', x[0], x[1]))
    return S(t, math.prod(x), nd=(math.prod(x), 1), sat=(fk(*x), []), bk=('kali', *x))


def ganti_md(materi):
    """Pembahasan materi tiu03 (dari .md) diganti gaya Part 2. Kunci dihitung ulang dan harus sama dengan kunci .md,
    kalau tidak soalnya dilewati (pembahasan .md dipertahankan) dan idnya dilaporkan."""
    ok, lain = 0, []
    for s in materi['soal']:
        opsi = re.findall(r'^[A-E]\. (.+)$', s['teks'], re.M)
        ops = [tuple(sisi(x) for x in o.split(' sama dengan ')) for o in opsi]
        sama = [i for i, (L, R) in enumerate(ops) if L['v'] == R['v']]
        if len(sama) == 1:
            mode, ki = 'sama', sama[0]
        elif len(sama) == 4:
            mode, ki = 'tidak', next(i for i in range(5) if i not in sama)
        else:
            lain.append(s['id'])
            continue
        if 'ABCDE'[ki] != s['kunci']:
            lain.append(s['id'])
            continue
        tipe = TIPE[6 if any(' ÷ ' in o for o in opsi) else 5]
        s['bahas'] = bahas_dari(ops, ki, mode, 1, tipe[2], tipe[3])
        ok += 1
    return ok, lain


def buat():
    soal, lihat = [], set()
    for nama, resep, cepat, cara in TIPE:
        for lv in range(3):
            jadi = 0
            while jadi < PER_LEVEL:
                teks, bahas, kunci = satu(nama, resep[lv], lv, cepat, cara)
                if teks in lihat:
                    continue
                lihat.add(teks)
                soal.append({'id': f'{ID}-{len(soal) + 1}', 'teks': teks, 'bahas': bahas, 'kunci': kunci})
                jadi += 1
    return soal


# Pembahasan yang ditulis manual (gaya guru) ada di tools/pembahasan_tiu23/*.txt, tiap soal diawali baris "##### tiu23-321".
# Kalau ada, dipakai menggantikan pembahasan template. Setiap hitungan "a × b = c" di dalamnya dicek ulang.
TULIS = os.path.join(ROOT, 'tools', 'pembahasan_tiu23')
HITUNGAN = re.compile(r'[\d(√][\d.,()×÷+−²³⁴⁵⁶⁷⁸⁹⁰¹√%/ ]*(?:=[\d.,()×÷+−²³⁴⁵⁶⁷⁸⁹⁰¹√%/ ]+)+')


def cek_tulisan(sid, teks, kunci):
    assert f'\nJawaban: {kunci}.' in teks, f'{sid}: kunci harus {kunci}'
    for m in HITUNGAN.finditer(teks):
        # ", " dan ". " memisahkan kalimat (koma desimal dan titik ribuan tidak pernah diikuti spasi)
        for seg in re.split(r'[,.]\s', m[0] + ' '):
            ruas = [x.strip(' ,.') for x in seg.split('=')]
            if len(ruas) < 2:
                continue
            if ruas[0].count('(') > ruas[0].count(')'):  # "kelipatan 56 (112 = 2 × 56"
                ruas[0] = ruas[0][ruas[0].rindex('(') + 1:]
            if ruas[-1].count(')') > ruas[-1].count('('):
                ruas[-1] = ruas[-1][:ruas[-1].rindex(')')]
            try:
                nilai = [hitung(x) for x in ruas]
            except Exception as e:
                raise AssertionError(f'{sid}: tidak bisa dihitung "{seg}" ({e})')
            assert all(abs(v - nilai[0]) < 1e-9 for v in nilai), f'{sid}: hitungan salah "{seg}"'


def pakai_tulisan(soal):
    tulis = {}
    for f in sorted(os.listdir(TULIS)) if os.path.isdir(TULIS) else []:
        with open(os.path.join(TULIS, f), encoding='utf-8') as fh:
            bagian = re.split(r'^##### (tiu23-\d+)[ \t]*$', fh.read().replace('\r\n', '\n'), flags=re.M)
        for sid, teks in zip(bagian[1::2], bagian[2::2]):
            assert sid not in tulis, f'{sid} ditulis dua kali'
            tulis[sid] = teks.strip()
    ada = {s['id']: s for s in soal}
    for sid, teks in tulis.items():
        cek_tulisan(sid, teks, ada[sid]['kunci'])
        ada[sid]['bahas'] = teks
    return len(tulis)


def main():
    soal = buat()
    print('pembahasan tulisan manual:', pakai_tulisan(soal))
    assert len(soal) == PER_LEVEL * 3 * len(TIPE)
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    bank['TIU'] = [m for m in bank['TIU'] if m['id'] != ID] + [{'id': ID, 'judul': JUDUL, 'soal': soal}]
    md = next((m for m in bank['TIU'] if m['id'] == 'tiu03'), None)  # hasil tools/tiu_md.py
    if md:
        ok, lain = ganti_md(md)
        print(f'pembahasan tiu03 gaya Part 2: {ok} soal; dilewati (kunci/bentuk tidak cocok): {lain}')
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(soal)} soal ditulis ke {ID}; sebaran kunci:', dict(sorted(Counter(s["kunci"] for s in soal).items())))


if __name__ == '__main__':
    main()
