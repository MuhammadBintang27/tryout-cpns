"""Buat materi TIU "Soal Cerita Numerik" (soal teks, tanpa gambar) lalu sisipkan ke backend/data/bank.json.

Jalankan dari d:/CPNS (setelah tools/extract.py, karena extract menulis ulang bank.json):
    python tools/soal_cerita.py
Seed tetap, jadi hasilnya selalu sama dan aman dijalankan ulang. Semua angka dihitung & dicek di sini.
"""
import json, math, os, random
from collections import Counter
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
ID, JUDUL, PER_TIPE = 'tiu22', 'Soal Cerita Numerik (Pekerja & Waktu)', 10
r = random.Random(2027)

PROYEK = ['Pembangunan jembatan desa', 'Pengaspalan jalan kabupaten', 'Renovasi gedung sekolah', 'Pembangunan kantor kelurahan',
          'Pemasangan pipa air bersih', 'Pembuatan saluran irigasi', 'Pengecatan gedung balai kota', 'Perbaikan tanggul sungai',
          'Pembangunan puskesmas pembantu', 'Pembangunan pasar rakyat', 'Pemasangan paving block alun-alun', 'Pembangunan gedung serbaguna']
ALASAN = ['hujan deras', 'banjir', 'kekurangan bahan bangunan', 'libur hari raya', 'perbaikan alat berat', 'cuaca buruk']
ORANG = [('Andi', 'Budi'), ('Rina', 'Sari'), ('Pak Darto', 'Pak Joko'), ('Dewi', 'Lestari'), ('Fajar', 'Galih'), ('Bu Ani', 'Bu Wati'),
         ('Hendra', 'Irfan'), ('Maya', 'Nita')]
TUGAS = ['mengecat pagar sekolah', 'mengetik sebuah laporan', 'memanen padi di sawah', 'merakit satu set lemari',
         'menjahit pesanan seragam', 'membersihkan saluran air', 'menyusun arsip kantor', 'memasang keramik sebuah ruangan']
KONSEP = 'Konsep: jumlah pekerja dan lama waktu berbanding terbalik, sehingga pekerja × hari (orang-hari) selalu tetap.'


def n(x):
    """Angka gaya Indonesia: 2400 -> 2.400."""
    return f'{x:,}'.replace(',', '.')


def fr(x):
    return str(x.numerator) if x.denominator == 1 else f'{x.numerator}/{x.denominator}'


def satu(ms):
    """1/x + 1/y ... -> teks penjumlahan pecahan beserta hasilnya."""
    return ' + '.join(ms).replace('+ −', '− ')


def kecil(p):
    return p[0].lower() + p[1:]


# ---------- tipe soal: masing-masing mengembalikan (cerita, jawaban, satuan, rumus_umum, langkah, cara_cepat) ----------
# rumus umum tidak boleh memanggil r.*, supaya angka soal tetap sama walau pembahasan diubah

RT = 'Pekerjaan yang direncanakan = jumlah pekerjaan di setiap tahap (tahap berhenti dihitung 0), dalam satuan pekerja × hari.'
RJ = 'Pekerjaan yang direncanakan = jumlah pekerjaan di setiap tahap, dalam satuan pekerja × jam per hari × hari.'
RK = 'Total pekerjaan = jumlah pekerjaan di setiap tahap. Misalkan total pekerjaan = KPK dari waktu-waktunya, supaya kecepatan tiap orang bulat.'


def percepat():
    while True:
        p1, d1 = r.randrange(8, 41), r.randrange(12, 61)
        d2 = r.randrange(d1 // 2, d1 - 1)
        w = p1 * d1
        if w % d2:
            continue
        p2 = w // d2
        ans = p2 - p1
        if 2 <= ans <= 40:
            break
    pr = r.choice(PROYEK)
    target = f'dipercepat {d1 - d2} hari' if r.random() < .5 else f'selesai dalam {d2} hari'
    cerita = f'{pr} dapat diselesaikan oleh {p1} pekerja dalam waktu {d1} hari. Jika proyek tersebut ingin {target}, banyak pekerja tambahan yang diperlukan adalah ...'
    rumus = [RT,
             f'Rencana: {p1} pekerja × {d1} hari. Kenyataan: ({p1} + x) pekerja × {d2} hari.',
             f'{p1} × {d1} = ({p1} + x) × {d2}',
             f'{n(w)} = {n(p1 * d2)} + {d2}x',
             f'{d2}x = {n(w - p1 * d2)} → x = {ans}']
    langkah = [KONSEP,
               f'Total pekerjaan = {p1} × {d1} = {n(w)} orang-hari.',
               f'Target waktu = {d2} hari, maka pekerja yang dibutuhkan = {n(w)} ÷ {d2} = {p2} orang.',
               f'Tambahan pekerja = {p2} − {p1} = {ans} orang.']
    cepat = f'Tambahan = pekerja awal × selisih hari ÷ hari baru = {p1} × {d1 - d2} ÷ {d2} = {ans}.'
    return cerita, ans, 'orang', rumus, langkah, cepat


def mulai_telat():
    while True:
        p, d = r.randrange(10, 41), r.randrange(15, 61)
        b = r.randrange(2, max(3, d // 3))
        if (p * d) % (d - b):
            continue
        ans = p * d // (d - b) - p
        if 2 <= ans <= 40:
            break
    pr = kecil(r.choice(PROYEK))
    cerita = (f'Seorang pemborong menyanggupi {pr} dalam {d} hari dengan {p} pekerja. Karena {r.choice(ALASAN)}, pekerjaan baru dapat '
              f'dimulai {b} hari setelah jadwal. Jika kemampuan setiap pekerja sama dan proyek harus tetap selesai sesuai rencana, '
              f'banyak pekerja tambahan yang diperlukan adalah ...')
    rumus = [RT,
             f'Tahap: {b} hari tertunda (0 pekerja), lalu ({p} + x) pekerja selama {d} − {b} = {d - b} hari.',
             f'{p} × {d} = 0 × {b} + ({p} + x) × {d - b}',
             f'{n(p * d)} = {n(p * (d - b))} + {d - b}x',
             f'{d - b}x = {n(p * b)} → x = {ans}']
    langkah = [KONSEP,
               f'Total pekerjaan = {p} × {d} = {n(p * d)} orang-hari.',
               f'Waktu yang tersisa = {d} − {b} = {d - b} hari.',
               f'Pekerja yang dibutuhkan = {n(p * d)} ÷ {d - b} = {p + ans} orang.',
               f'Tambahan pekerja = {p + ans} − {p} = {ans} orang.']
    cepat = f'Tambahan = pekerja × hari tertunda ÷ sisa hari = {p} × {b} ÷ {d - b} = {ans}.'
    return cerita, ans, 'orang', rumus, langkah, cepat


def berhenti():
    while True:
        p, d = r.randrange(10, 41), r.randrange(15, 61)
        a = r.randrange(3, d - 8)
        b = r.randrange(1, min(6, d - a - 3))
        sisa, hari = p * (d - a), d - a - b
        if sisa % hari:
            continue
        ans = sisa // hari - p
        if 1 <= ans <= 30:
            break
    pr = r.choice(PROYEK)
    cerita = (f'{pr} direncanakan selesai dalam {d} hari oleh {p} pekerja. Setelah dikerjakan selama {a} hari, pekerjaan '
              f'dihentikan selama {b} hari karena {r.choice(ALASAN)}. Jika kemampuan bekerja setiap orang sama dan proyek harus '
              f'selesai tepat waktu, banyak pekerja tambahan yang diperlukan adalah ...')
    rumus = [RT,
             f'Tahap: {p} pekerja × {a} hari, berhenti {b} hari (0), lalu ({p} + x) pekerja selama {d} − {a} − {b} = {hari} hari.',
             f'{p} × {d} = {p} × {a} + 0 × {b} + ({p} + x) × {hari}',
             f'{n(p * d)} = {n(p * a)} + {n(p * hari)} + {hari}x',
             f'{hari}x = {n(p * b)} → x = {ans}']
    langkah = [KONSEP,
               f'Sisa pekerjaan = {p} pekerja × ({d} − {a}) hari = {n(sisa)} orang-hari.',
               f'Sisa waktu kerja = {d} − {a} − {b} = {hari} hari (hari berhenti tidak dihitung).',
               f'Pekerja yang dibutuhkan = {n(sisa)} ÷ {hari} = {p + ans} orang.',
               f'Tambahan pekerja = {p + ans} − {p} = {ans} orang.']
    cepat = f'Tambahan = pekerja × hari berhenti ÷ sisa hari kerja = {p} × {b} ÷ {hari} = {ans}.'
    return cerita, ans, 'orang', rumus, langkah, cepat


def keluar():
    while True:
        p, d = r.randrange(12, 41), r.randrange(10, 51)
        a = r.randrange(2, d - 4)
        k = r.randrange(1, p // 2)
        sisa = p * (d - a)
        if sisa % (p - k):
            continue
        hari = sisa // (p - k)
        telat = hari - (d - a)
        if 1 <= telat <= 20:
            break
    pr = r.choice(PROYEK)
    total = r.random() < .4
    tanya = 'Proyek tersebut akhirnya selesai dalam waktu ... hari sejak dimulai.' if total else 'Keterlambatan penyelesaian proyek tersebut adalah ...'
    cerita = (f'{pr} dikerjakan oleh {p} pekerja dan direncanakan selesai dalam {d} hari. Setelah {a} hari bekerja, {k} pekerja '
              f'mengundurkan diri dan tidak diganti. {tanya}')
    rumus = [RT,
             f'Tahap: {p} pekerja × {a} hari, lalu ({p} − {k}) pekerja × h hari.',
             f'{p} × {d} = {p} × {a} + {p - k} × h',
             f'{n(p * d)} = {n(p * a)} + {p - k}h',
             f'{p - k}h = {n(sisa)} → h = {hari} hari',
             f'Selesai dalam {a} + {hari} = {a + hari} hari' + ('.' if total else f', terlambat {a + hari} − {d} = {telat} hari.')]
    langkah = [KONSEP,
               f'Sisa pekerjaan = {p} × ({d} − {a}) = {n(sisa)} orang-hari.',
               f'Sisa pekerja = {p} − {k} = {p - k} orang, sehingga sisa pekerjaan butuh {n(sisa)} ÷ {p - k} = {hari} hari.',
               f'Rencana sisa waktu hanya {d - a} hari, jadi terlambat {hari} − {d - a} = {telat} hari.']
    cepat = f'Terlambat = pekerja keluar × sisa hari rencana ÷ pekerja tersisa = {k} × {d - a} ÷ {p - k} = {telat} hari.'
    if total:
        langkah.append(f'Total waktu = {d} + {telat} = {d + telat} hari.')
        cepat += f' Total = {d} + {telat} = {d + telat}.'
        return cerita, d + telat, 'hari', rumus, langkah, cepat
    return cerita, telat, 'hari', rumus, langkah, cepat


def tambah_tengah():
    while True:
        p, d = r.randrange(8, 36), r.randrange(12, 61)
        a = r.randrange(2, d - 5)
        k = r.randrange(2, p + 1)
        sisa = p * (d - a)
        if sisa % (p + k):
            continue
        hari = sisa // (p + k)
        cepat_hari = (d - a) - hari
        if cepat_hari >= 1:
            break
    pr = r.choice(PROYEK)
    total = r.random() < .4
    tanya = 'Proyek tersebut selesai dalam waktu ... hari sejak dimulai.' if total else 'Proyek tersebut dapat selesai ... hari lebih cepat dari rencana.'
    cerita = (f'{pr} direncanakan selesai dalam {d} hari oleh {p} pekerja. Setelah {a} hari berjalan, pemborong menambah {k} pekerja '
              f'dengan kemampuan yang sama. {tanya}')
    rumus = [RT,
             f'Tahap: {p} pekerja × {a} hari, lalu ({p} + {k}) pekerja × h hari.',
             f'{p} × {d} = {p} × {a} + {p + k} × h',
             f'{n(p * d)} = {n(p * a)} + {p + k}h',
             f'{p + k}h = {n(sisa)} → h = {hari} hari',
             f'Selesai dalam {a} + {hari} = {a + hari} hari' + ('.' if total else f', lebih cepat {d} − {a + hari} = {cepat_hari} hari.')]
    langkah = [KONSEP,
               f'Sisa pekerjaan = {p} × ({d} − {a}) = {n(sisa)} orang-hari.',
               f'Pekerja sekarang = {p} + {k} = {p + k} orang, sehingga sisa pekerjaan selesai dalam {n(sisa)} ÷ {p + k} = {hari} hari.',
               f'Rencana sisa waktu {d - a} hari, jadi lebih cepat {d - a} − {hari} = {cepat_hari} hari.']
    cepat = f'Lebih cepat = pekerja tambahan × sisa hari rencana ÷ pekerja baru = {k} × {d - a} ÷ {p + k} = {cepat_hari} hari.'
    if total:
        langkah.append(f'Total waktu = {a} + {hari} = {a + hari} hari.')
        cepat += f' Total = {d} − {cepat_hari} = {a + hari}.'
        return cerita, a + hari, 'hari', rumus, langkah, cepat
    return cerita, cepat_hari, 'hari', rumus, langkah, cepat


def berhenti_tambah():
    while True:
        p, d = r.randrange(8, 36), r.randrange(15, 61)
        a = r.randrange(3, d - 6)
        b = r.randrange(1, 6)
        k = r.randrange(2, p + 1)
        sisa = p * (d - a)
        if sisa % (p + k):
            continue
        hari = sisa // (p + k)
        if hari >= 2:
            break
    pr = r.choice(PROYEK)
    total = a + b + hari
    cerita = (f'{pr} direncanakan selesai dalam {d} hari oleh {p} pekerja. Setelah {a} hari, pekerjaan terhenti {b} hari karena '
              f'{r.choice(ALASAN)}. Saat dilanjutkan, pemborong menambah {k} pekerja dengan kemampuan yang sama. Proyek tersebut '
              f'selesai dalam waktu ... hari sejak pertama kali dimulai.')
    rumus = [RT,
             f'Tahap: {p} pekerja × {a} hari, berhenti {b} hari (0), lalu ({p} + {k}) pekerja × h hari.',
             f'{p} × {d} = {p} × {a} + 0 × {b} + {p + k} × h',
             f'{n(p * d)} = {n(p * a)} + {p + k}h',
             f'{p + k}h = {n(sisa)} → h = {hari} hari',
             f'Total = {a} + {b} + {hari} = {total} hari.']
    langkah = [KONSEP,
               f'Sisa pekerjaan = {p} × ({d} − {a}) = {n(sisa)} orang-hari.',
               f'Dikerjakan {p} + {k} = {p + k} pekerja: {n(sisa)} ÷ {p + k} = {hari} hari.',
               f'Total = {a} hari awal + {b} hari berhenti + {hari} hari lanjutan = {total} hari.']
    cepat = f'Sisa hari baru = sisa hari rencana × pekerja lama ÷ pekerja baru = {d - a} × {p} ÷ {p + k} = {hari}; total = {a} + {b} + {hari} = {total}.'
    return cerita, total, 'hari', rumus, langkah, cepat


def jam_kerja():
    while True:
        p, j, d = r.randrange(6, 31), r.choice([5, 6, 7, 8]), r.randrange(10, 49)
        j2 = r.choice([x for x in (6, 7, 8, 9, 10) if x != j])
        w = p * j * d
        if r.random() < .5:  # tanya hari
            p2 = p + r.randrange(0, 11)
            if w % (p2 * j2):
                continue
            d2 = w // (p2 * j2)
            if d2 == d or d2 < 3:
                continue
            ubah = f'jam kerja menjadi {j2} jam sehari' + (f' dan jumlah pekerja menjadi {p2} orang' if p2 != p else '')
            cerita = (f'{p} pekerja yang bekerja {j} jam sehari dapat menyelesaikan {kecil(r.choice(PROYEK))} dalam {d} hari. '
                      f'Jika {ubah}, pekerjaan tersebut dapat diselesaikan dalam ... hari.')
            rumus = [RJ,
                     f'Rencana: {p} × {j} × {d}. Kenyataan: {p2} pekerja × {j2} jam × h hari.',
                     f'{p} × {j} × {d} = {p2} × {j2} × h',
                     f'{n(w)} = {p2 * j2}h → h = {d2} hari']
            langkah = [f'Konsep: pekerja × jam per hari × hari = total pekerjaan (orang-jam), dan nilainya tetap.',
                       f'Total pekerjaan = {p} × {j} × {d} = {n(w)} orang-jam.',
                       f'Lama pengerjaan baru = {n(w)} ÷ ({p2} × {j2}) = {n(w)} ÷ {p2 * j2} = {d2} hari.']
            cepat = f'H₂ = H₁ × P₁/P₂ × J₁/J₂ = {d} × {p}/{p2} × {j}/{j2} = {d2} hari (sederhanakan pecahannya dulu, baru dikalikan).'
            return cerita, d2, 'hari', rumus, langkah, cepat
        d2 = r.randrange(d // 2, d)
        if w % (j2 * d2):
            continue
        p2 = w // (j2 * d2)
        ans = p2 - p
        if not 1 <= ans <= 40:
            continue
        cerita = (f'{r.choice(PROYEK)} dapat diselesaikan {p} pekerja dalam {d} hari dengan {j} jam kerja sehari. '
                  f'Jika proyek harus selesai dalam {d2} hari dengan {j2} jam kerja sehari, banyak pekerja tambahan yang diperlukan adalah ...')
        rumus = [RJ,
                 f'Rencana: {p} × {j} × {d}. Kenyataan: ({p} + x) pekerja × {j2} jam × {d2} hari.',
                 f'{p} × {j} × {d} = ({p} + x) × {j2} × {d2}',
                 f'{n(w)} = ({p} + x) × {j2 * d2}',
                 f'{p} + x = {n(w)} ÷ {j2 * d2} = {p2} → x = {ans}']
        langkah = [f'Konsep: pekerja × jam per hari × hari = total pekerjaan (orang-jam), dan nilainya tetap.',
                   f'Total pekerjaan = {p} × {j} × {d} = {n(w)} orang-jam.',
                   f'Pekerja yang dibutuhkan = {n(w)} ÷ ({j2} × {d2}) = {n(w)} ÷ {j2 * d2} = {p2} orang.',
                   f'Tambahan pekerja = {p2} − {p} = {ans} orang.']
        cepat = f'P₂ = P₁ × J₁/J₂ × H₁/H₂ = {p} × {j}/{j2} × {d}/{d2} = {p2} (sederhanakan pecahannya dulu), tambahan = {p2} − {p} = {ans}.'
        return cerita, ans, 'orang', rumus, langkah, cepat


def kerjasama():
    while True:
        x, y = r.randrange(3, 61), r.randrange(3, 61)
        if x == y or (x * y) % (x + y):
            continue
        t = x * y // (x + y)
        if t >= 2:
            break
    a, b = r.choice(ORANG)
    tugas = r.choice(TUGAS)
    if r.random() < .5:
        cerita = f'{a} dapat {tugas} sendirian dalam {x} hari, sedangkan {b} dalam {y} hari. Jika mereka bekerja bersama-sama, pekerjaan tersebut selesai dalam ... hari.'
        k = math.lcm(x, y)
        rumus = [RK,
                 f'Total = KPK({x}, {y}) = {k} unit → {a} {k // x} unit/hari, {b} {k // y} unit/hari.',
                 f'{k} = ({k // x} + {k // y}) × t = {k // x + k // y}t',
                 f't = {k} ÷ {k // x + k // y} = {t} hari']
        langkah = [f'Dalam 1 hari, {a} menyelesaikan 1/{x} bagian dan {b} 1/{y} bagian.',
                   f'Bersama: 1/{x} + 1/{y} = {fr(F(1, x) + F(1, y))} bagian per hari.',
                   f'Waktu = 1 ÷ {fr(F(1, t))} = {t} hari.']
        cepat = f'Dua orang bersama = (x × y) ÷ (x + y) = ({x} × {y}) ÷ ({x} + {y}) = {n(x * y)} ÷ {x + y} = {t} hari.'
        return cerita, t, 'hari', rumus, langkah, cepat
    cerita = f'{a} dan {b} bersama-sama dapat {tugas} dalam {t} hari. Jika {a} sendirian dapat menyelesaikannya dalam {x} hari, {b} sendirian akan menyelesaikannya dalam ... hari.'
    k = math.lcm(x, t)
    rumus = [RK,
             f'Total = KPK({x}, {t}) = {k} unit → {a} {k // x} unit/hari, berdua {k // t} unit/hari.',
             f'{k} = ({k // x} + v) × {t} → {k // x} + v = {k // t} → v = {k // t - k // x} unit/hari (kecepatan {b}).',
             f'{b} sendirian = {k} ÷ {k // t - k // x} = {y} hari']
    langkah = [f'Bersama per hari = 1/{t} bagian, {a} per hari = 1/{x} bagian.',
               f'{b} per hari = 1/{t} − 1/{x} = {fr(F(1, t) - F(1, x))} bagian.',
               f'Waktu {b} sendirian = {y} hari.']
    cepat = f'Orang kedua = (x × t) ÷ (x − t) = ({x} × {t}) ÷ ({x} − {t}) = {n(x * t)} ÷ {x - t} = {y} hari.'
    return cerita, y, 'hari', rumus, langkah, cepat


def kerjasama_berhenti():
    while True:
        x, y = r.randrange(4, 41), r.randrange(4, 41)
        t = r.randrange(1, min(x, y))
        sisa = 1 - t * (F(1, x) + F(1, y))
        if x == y or sisa <= 0:
            continue
        lanjut_a = r.random() < .5
        s = x if lanjut_a else y
        if (sisa * s).denominator == 1 and sisa * s >= 1:
            ans = int(sisa * s)
            break
    a, b = r.choice(ORANG)
    tugas = r.choice(TUGAS)
    henti, lanjut = (b, a) if lanjut_a else (a, b)
    cerita = (f'{a} dapat {tugas} dalam {x} hari, sedangkan {b} dalam {y} hari. Mereka mengerjakannya bersama-sama selama {t} hari, '
              f'kemudian {henti} berhenti karena sakit. Sisa pekerjaan diselesaikan {lanjut} sendirian dalam ... hari.')
    k = math.lcm(x, y)
    va, vb, vl = k // x, k // y, k // s
    rumus = [RK,
             f'Total = KPK({x}, {y}) = {k} unit → {a} {va} unit/hari, {b} {vb} unit/hari.',
             f'Tahap: berdua {t} hari, lalu {lanjut} sendirian h hari.',
             f'{k} = ({va} + {vb}) × {t} + {vl} × h',
             (f'{k} = {(va + vb) * t} + h → h = {ans} hari' if vl == 1 else f'{k} = {(va + vb) * t} + {vl}h → {vl}h = {k - (va + vb) * t} → h = {ans} hari')]
    langkah = [f'Bersama per hari: 1/{x} + 1/{y} = {fr(F(1, x) + F(1, y))} bagian.',
               f'Selama {t} hari selesai {t} × {fr(F(1, x) + F(1, y))} = {fr(t * (F(1, x) + F(1, y)))} bagian.',
               f'Sisa = 1 − {fr(t * (F(1, x) + F(1, y)))} = {fr(sisa)} bagian.',
               f'{lanjut} sendirian 1/{s} bagian per hari → {fr(sisa)} × {s} = {ans} hari.']
    o = y if lanjut_a else x
    cepat = f'Sisa hari = waktu orang yang lanjut − t − t × (waktu orang yang lanjut ÷ waktu yang berhenti) = {s} − {t} − {t} × {s}/{o} = {ans} hari.'
    return cerita, ans, 'hari', rumus, langkah, cepat


def keran():
    while True:
        x, y = r.randrange(2, 25), r.randrange(2, 25)
        z = r.choice([0, r.randrange(3, 49)])
        net = F(1, x) + F(1, y) - (F(1, z) if z else 0)
        if x == y or net <= 0 or (1 / net).denominator != 1 or z in (x, y):
            continue
        ans = int(1 / net)
        if ans >= 2:
            break
    if z:
        cerita = (f'Sebuah kolam dapat diisi penuh oleh keran A dalam {x} jam dan oleh keran B dalam {y} jam. Kolam yang penuh dapat '
                  f'dikosongkan melalui saluran pembuangan C dalam {z} jam. Jika kolam kosong lalu keran A, keran B, dan saluran C dibuka '
                  f'bersamaan, kolam akan penuh dalam ... jam.')
    else:
        cerita = (f'Sebuah tandon air dapat diisi penuh oleh pipa A dalam {x} jam dan oleh pipa B dalam {y} jam. Jika kedua pipa dibuka '
                  f'bersamaan saat tandon kosong, tandon akan penuh dalam ... jam.')
    k = math.lcm(x, y, z) if z else math.lcm(x, y)
    wadah = 'kolam' if z else 'tandon'
    total = k // x + k // y - (k // z if z else 0)
    kpk = f'KPK({x}, {y}, {z})' if z else f'KPK({x}, {y})'
    rumus = [f'Isi {wadah} = jumlah air dari semua keran' + (' (saluran pembuangan bernilai negatif)' if z else '') +
             '. Misalkan isi = KPK dari waktu-waktunya, supaya debit bulat.',
             f'Isi = {kpk} = {k} liter → debit A = {k // x}, B = {k // y}' + (f', C = −{k // z}' if z else '') + ' liter/jam.',
             f'{k} = ({k // x} + {k // y}' + (f' − {k // z}' if z else '') + f') × T = {total}T',
             f'T = {k} ÷ {total} = {ans} jam']
    ms = [f'1/{x}', f'1/{y}'] + ([f'−1/{z}'] if z else [])
    langkah = [f'Per jam terisi: {satu(ms)} = {fr(net)} bagian' + (' (saluran pembuangan bernilai negatif).' if z else '.'),
               f'Waktu penuh = 1 ÷ {fr(net)} = {ans} jam.']
    if z:
        bawah = y * z + x * z - x * y
        cepat = f'T = (x × y × z) ÷ (y×z + x×z − x×y) = {n(x * y * z)} ÷ ({y * z} + {x * z} − {x * y}) = {n(x * y * z)} ÷ {bawah} = {ans} jam.'
    else:
        cepat = f'Dua keran bersama = (x × y) ÷ (x + y) = ({x} × {y}) ÷ ({x} + {y}) = {x * y} ÷ {x + y} = {ans} jam.'
    return cerita, ans, 'jam', rumus, langkah, cepat


TIPE = [percepat, mulai_telat, berhenti, keluar, tambah_tengah, berhenti_tambah, jam_kerja, kerjasama, kerjasama_berhenti, keran]


def opsi(ans):
    """Lima angka berurutan seperti soal SKD; posisi jawaban diacak (tidak boleh di bawah 1)."""
    k = min(r.randrange(5), ans - 1)
    return [ans + i - k for i in range(5)], 'ABCDE'[k]


def buat():
    soal, lihat = [], set()
    for f in TIPE:
        jadi = 0
        while jadi < PER_TIPE:
            cerita, ans, satuan, rumus, langkah, cepat = f()
            if cerita in lihat:
                continue
            lihat.add(cerita)
            vals, kunci = opsi(ans)
            assert vals.count(ans) == 1 and min(vals) >= 1 and len(set(vals)) == 5
            no = len(soal) + 1
            teks = cerita + '\n\n' + '\n'.join(f'{h}. {v}' for h, v in zip('ABCDE', vals))
            bahas = ('Rumus umum (rencana = jumlah semua tahap):\n' + '\n'.join(rumus) +
                     '\n\nLangkah demi langkah:\n' + '\n'.join(langkah) +
                     f'\n\nCara cepat: {cepat}\n\nJawaban: {kunci}. {ans} {satuan}')
            soal.append({'id': f'{ID}-{no}', 'teks': teks, 'bahas': bahas, 'kunci': kunci})
            jadi += 1
    return soal


def main():
    soal = buat()
    assert len(soal) == PER_TIPE * len(TIPE)
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    bank['TIU'] = [m for m in bank['TIU'] if m['id'] != ID] + [{'id': ID, 'judul': JUDUL, 'soal': soal}]
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))
    print(f'{len(soal)} soal ditulis ke {ID}; sebaran kunci:', dict(sorted(Counter(s["kunci"] for s in soal).items())))


if __name__ == '__main__':
    main()
