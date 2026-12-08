"""Buat materi TIU "Soal Cerita Usia" (perbandingan usia, teks tanpa gambar) lalu sisipkan ke backend/data/bank.json.

Jalankan dari d:/CPNS (setelah tools/extract.py, karena extract menulis ulang bank.json):
    python tools/usia.py
3 level (Mudah, Sedang, Susah) x 20 soal = 60 soal. Seed tetap, jadi hasilnya selalu sama. Aman dijalankan ulang (tiu29 diganti).
Setiap soal dicek dengan mencari semua pasangan usia (1..150) yang memenuhi syarat di teks: harus tepat satu pasangan,
dan jawaban dihitung dari pasangan itu, jadi kunci pasti cocok dengan teks.
"""
import json, math, os, random
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
ID, JUDUL, PER_LEVEL = 'tiu29', 'Soal Cerita Usia', 20
r = random.Random(2030)
NAMA = [('Rayanza', 'Arumi'), ('Bima', 'Citra'), ('Dimas', 'Laras'), ('Farhan', 'Nadia'), ('Galih', 'Sekar'), ('Hendra', 'Maya'),
        ('Irfan', 'Kirana'), ('Joko', 'Tiara'), ('Rafi', 'Salsabila'), ('Wahyu', 'Putri'), ('Yoga', 'Anindya'), ('Satria', 'Dewi'),
        ('Fadli', 'Rina'), ('Teguh', 'Ayu'), ('Zaki', 'Nabila')]
KELUARGA = [('Pak Darto', 'anaknya'), ('Bu Sinta', 'putrinya'), ('Pak Anwar', 'putranya'), ('Bu Wulan', 'anaknya')]


def rasio(p, q):
    return f'{p} : {q}'


def coprime_pair(lo=1, hi=9):
    while True:
        p, q = r.randint(lo, hi), r.randint(lo, hi)
        if p != q and math.gcd(p, q) == 1:
            return p, q


def waktu(sh):
    return 'sekarang' if sh == 0 else f'{abs(sh)} tahun yang lalu' if sh < 0 else f'{sh} tahun lagi'


# tiap tipe mengembalikan: teks info, predikat syarat(a, b), langkah pembahasan (dengan a, b hasil), salah{nilai: label}, dasar {k,...}
def t_jumlah(p, q, k):
    a, b = p * k, q * k
    S = a + b
    info = lambda A, B: f'Perbandingan usia {A} dan {B} adalah {rasio(p, q)}. Jika usia mereka dijumlahkan, didapatkan hasil {S} tahun.'
    ok = lambda x, y: x * q == y * p and x + y == S
    langkah = lambda A, B: [f'Jumlah bagian = {p} + {q} = {p + q}.', f'Satu bagian = {S} : {p + q} = {k} tahun.',
                            f'Usia {A} = {p} × {k} = {a} tahun; usia {B} = {q} × {k} = {b} tahun.']
    return a, b, info, ok, langkah, {k: 'memakai nilai satu bagian saja', S // p: f'membagi jumlah dengan {p}, bukan dengan {p + q}'}


def t_selisih(p, q, k):
    p, q = max(p, q), min(p, q)
    a, b = p * k, q * k
    D = a - b
    info = lambda A, B: f'Perbandingan usia {A} dan {B} adalah {rasio(p, q)}. Selisih usia mereka {D} tahun.'
    ok = lambda x, y: x * q == y * p and x - y == D
    langkah = lambda A, B: [f'Selisih bagian = {p} - {q} = {p - q}.', f'Satu bagian = {D} : {p - q} = {k} tahun.',
                            f'Usia {A} = {p} × {k} = {a} tahun; usia {B} = {q} × {k} = {b} tahun.']
    return a, b, info, ok, langkah, {k: 'memakai nilai satu bagian saja', D: 'mengira selisih usia adalah usianya'}


def t_lalu(p, q, k, n):
    """n tahun lalu perbandingan p:q; sekarang jumlah S."""
    a0, b0 = p * k, q * k
    a, b = a0 + n, b0 + n
    S = a + b
    info = lambda A, B: f'{n} tahun yang lalu, perbandingan usia {A} dan {B} adalah {rasio(p, q)}. Sekarang jumlah usia mereka {S} tahun.'
    ok = lambda x, y: x - n >= 1 and y - n >= 1 and (x - n) * q == (y - n) * p and x + y == S
    langkah = lambda A, B: [f'{n} tahun lalu, setiap orang {n} tahun lebih muda, sehingga jumlah usia saat itu = {S} - 2 × {n} = {S - 2 * n}.',
                            f'Jumlah bagian = {p} + {q} = {p + q}; satu bagian = {S - 2 * n} : {p + q} = {k} tahun.',
                            f'Usia {n} tahun lalu: {A} = {a0} tahun, {B} = {b0} tahun. Usia sekarang ditambah {n}: {A} = {a} tahun, {B} = {b} tahun.']
    return a, b, info, ok, langkah, {a0: 'menganggap perbandingan itu berlaku sekarang', S // (p + q) * p: 'membagi jumlah sekarang tanpa mengurangi 2n'}


def t_lagi(p, q, k, n):
    """Sekarang p:q; n tahun lagi r:s (tanpa jumlah/selisih)."""
    a, b = p * k, q * k
    g = math.gcd(a + n, b + n)
    rr, ss = (a + n) // g, (b + n) // g
    if (rr, ss) == (p, q) or rr == ss:
        return None
    info = lambda A, B: f'Perbandingan usia {A} dan {B} sekarang adalah {rasio(p, q)}. {n} tahun lagi, perbandingan usia mereka menjadi {rasio(rr, ss)}.'
    ok = lambda x, y: x * q == y * p and (x + n) * ss == (y + n) * rr
    coef, const = ss * p - rr * q, n * (rr - ss)
    langkah = lambda A, B: [f'Misalkan satu bagian = k, maka usia sekarang {A} = {p}k dan {B} = {q}k.',
                            f'{n} tahun lagi: ({p}k + {n}) : ({q}k + {n}) = {rr} : {ss}. Kali silang: {ss}({p}k + {n}) = {rr}({q}k + {n}).',
                            f'{ss * p}k + {ss * n} = {rr * q}k + {rr * n}, sehingga k × ({coef}) = {const}, jadi k = {k}.',
                            f'Usia sekarang: {A} = {p} × {k} = {a} tahun; {B} = {q} × {k} = {b} tahun.']
    return a, b, info, ok, langkah, {k: 'memakai nilai satu bagian saja', a + n: f'lupa mengurangi {n} tahun (usia {n} tahun lagi)'}


def t_kali(m, bb, n):
    """A = m kali B; n tahun lalu jumlah M."""
    b = bb
    a = m * b
    M = a + b - 2 * n
    info = lambda A, B: f'Usia {A} sekarang {m} kali usia {B}. {n} tahun yang lalu, jumlah usia mereka {M} tahun.'
    ok = lambda x, y: x == m * y and y - n >= 1 and (x - n) + (y - n) == M
    langkah = lambda A, B: [f'{n} tahun lalu masing-masing {n} tahun lebih muda, jadi jumlah usia sekarang = {M} + 2 × {n} = {M + 2 * n}.',
                            f'Misalkan usia {B} = y, maka usia {A} = {m}y. Jumlah: {m}y + y = {m + 1}y = {M + 2 * n}, sehingga y = {b}.',
                            f'Usia {B} = {b} tahun; usia {A} = {m} × {b} = {a} tahun.']
    return a, b, info, ok, langkah, {M // (m + 1) * m: 'memakai jumlah usia dulu tanpa menambah 2n', b - n: f'memakai usia {n} tahun yang lalu, bukan usia sekarang'}


def bangun(level):
    tipe = {'Mudah': ['jumlah', 'selisih'], 'Sedang': ['jumlah', 'selisih', 'kali'], 'Susah': ['lalu', 'lagi', 'jumlah', 'kali']}[level]
    kasus = r.choice(tipe)
    if kasus == 'jumlah':
        p, q = coprime_pair(1, 9 if level != 'Mudah' else 7)
        return t_jumlah(p, q, r.randint(2, 9))
    if kasus == 'selisih':
        p, q = coprime_pair(1, 9)
        return t_selisih(p, q, r.randint(2, 9))
    if kasus == 'lalu':
        p, q = coprime_pair(2, 9)
        return t_lalu(p, q, r.randint(2, 6), r.randint(2, 6))
    if kasus == 'lagi':
        p, q = coprime_pair(2, 9)
        return t_lagi(p, q, r.randint(2, 6), r.randint(2, 8))
    return t_kali(r.randint(2, 5), r.randint(6, 20), r.randint(2, 5))


def buat_soal(level):
    while True:
        h = bangun(level)
        if h is None:
            continue
        a, b, info, ok, langkah, salah = h
        sols = [(x, y) for x in range(1, 151) for y in range(1, 151) if ok(x, y)]
        if sols != [(a, b)]:
            continue
        pair = r.choice(NAMA) if r.random() < 0.7 else None
        if pair:
            A, B = pair if r.random() < 0.5 else pair[::-1]
        else:
            A, B = (r.choice(KELUARGA)[0], 'anaknya') if False else (None, None)
        if A is None:  # ayah/ibu - anak
            A, anak = r.choice(KELUARGA)
            B = anak
        sh = 0 if level == 'Mudah' else r.choice([0, -r.randint(2, 6), r.randint(2, 6)])
        who = r.choice([0, 1])
        nama = (A, B)[who]
        base = (a, b)[who]
        ans = base + sh
        if ans < 1:
            continue
        tanya = f'Berapa usia {nama} {waktu(sh)}?' if sh else f'Berapa usia {nama} sekarang?'
        teks = f'{info(A, B)} {tanya}'
        # pengecoh: usia orang lain pada waktu sama, lupa menggeser, geser terbalik, dan kesalahan khas tipe
        kand = {(a, b)[1 - who] + sh: 'menghitung usia orang yang satunya'}
        if sh:
            kand[base] = f'lupa menggeser waktu ({waktu(sh)})'
            kand[base - sh] = 'menggeser waktu ke arah yang salah'
            kand[(a, b)[1 - who]] = 'menghitung usia orang lain tanpa menggeser waktu'
        kand[a + b] = 'menjumlahkan usia kedua orang'
        kand[abs(a - b)] = 'memakai selisih usia'
        for v, lb in salah.items():
            kand[v + sh if v == (a, b)[who] else v] = lb
        kand = {v: lb for v, lb in kand.items() if isinstance(v, int) and v >= 1 and v != ans}
        if len(kand) < 4:
            continue
        pilih = sorted(kand, key=lambda v: (abs(v - ans), v))[:6]
        pilih = r.sample(pilih, 4)
        opsi = sorted(pilih + [ans])
        langkah_t = langkah(A, B)
        if sh:
            langkah_t.append(f'Usia {nama} {waktu(sh)} = {base} {"-" if sh < 0 else "+"} {abs(sh)} = {ans} tahun.')
        bahas = ('Konsep: Perbandingan usia: anggap angka perbandingan sebagai "bagian", cari nilai satu bagian lebih dulu, lalu kalikan.\n\nPembahasan:\n'
                 + '\n'.join(f'{i}. {s}' for i, s in enumerate(langkah_t, 1))
                 + '\nTips: 1) Tulis usia sebagai bagian (misalnya 12k dan 7k). 2) Kalau soal menyebut tahun yang lalu atau tahun lagi, geser SEMUA usia dengan jumlah tahun yang sama; '
                 'jumlah dua orang bergeser 2 × n, selisih usia tidak pernah berubah. 3) Terakhir, baca lagi apa yang ditanya: usia siapa dan kapan.\n'
                 + ''.join(f'Jebakan: nilai {v} muncul bila {kand[v]}.\n' for v in sorted(pilih))
                 + f'\nJawaban: {"ABCDE"[opsi.index(ans)]}. {ans} tahun')
        return {'id': '?', 'teks': teks + '\n\n' + '\n'.join(f'{"ABCDE"[i]}. {v} tahun' for i, v in enumerate(opsi)), 'bahas': bahas, 'kunci': 'ABCDE'[opsi.index(ans)]}


def buat():
    soal = []
    for l in ('Mudah', 'Sedang', 'Susah'):
        for _ in range(PER_LEVEL):
            q = buat_soal(l)
            q['level'] = 'Sulit' if l == 'Susah' else l  # filter level di halaman belajar
            soal.append(q)
    for n, q in enumerate(soal, 1):
        q['id'] = f'{ID}-{n}'
    return soal


def main():
    soal = buat()
    assert len({s['teks'] for s in soal}) == len(soal), 'ada soal ganda'
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    baru = {'id': ID, 'judul': JUDUL, 'soal': soal, 'kelompok': 'Numerik', 'sub': 'Soal Cerita'}
    tiu = [m for m in bank['TIU'] if m['id'] != ID]
    i = next((k for k, m in enumerate(tiu) if m['id'] == 'tiu22'), len(tiu) - 1)
    tiu.insert(i + 1, baru)
    bank['TIU'] = tiu
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(soal)} soal ditulis ke {ID}; sebaran kunci:', dict(sorted(Counter(s['kunci'] for s in soal).items())))


if __name__ == '__main__':
    main()
