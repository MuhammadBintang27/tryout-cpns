"""Kerangka bersama soal figural buatan sendiri: gambar bentuk, tata letak soal/pembahasan, PDF -> WebP terpotong.

Satu gambar (figur) = daftar primitif (hashable, urutan tidak penting):
  ('S', bentuk, isi, putar, ukuran, dx, dy)  bentuk di dalam kotak; dx,dy dalam satuan setengah kotak
  ('R',)                                      cincin
  ('K', sudut)                                kotak hitam di sudut kotak (0 kiri-atas, searah jarum jam)
  ('D', posisi)                               titik di cincin, posisi 0-7 searah jarum jam dari atas
  ('C', jarum_pendek, jarum_panjang)          jam (derajat searah jarum jam dari atas)
"""
import io, math, os
import pymupdf
from PIL import Image

INK = (0.06, 0.06, 0.06)
NAVY = (0.24, 0.20, 0.55)       # indigo: judul, kepala tabel, huruf pilihan
ORANGE = (1.0, 0.93, 0.74)     # kuning muda: sorot jawaban
RED = (0.93, 0.50, 0.08)       # jingga: tanda tanya
GREY = (0.24, 0.20, 0.55)
BINGKAI = (0.62, 0.60, 0.82)
TINT = (0.95, 0.95, 1.0)       # latar kotak gambar
JEBAKAN = (0.72, 0.2, 0.3)
ISI = {'hitam': INK, 'putih': (1, 1, 1), 'abu-abu': (0.66, 0.68, 0.72)}
W = 620
POS_NAMA = ['atas', 'kanan-atas', 'kanan', 'kanan-bawah', 'bawah', 'kiri-bawah', 'kiri', 'kiri-atas']
BENTUK = {'segitiga': 3, 'persegi': 4, 'segilima': 5, 'segienam': 6}
ASIMETRIS = ['segitiga', 'panah']


def titik(bentuk, cx, cy, r, rot):
    """Daftar titik poligon (None bila lingkaran)."""
    if bentuk == 'lingkaran':
        return None
    if bentuk in BENTUK:
        n = BENTUK[bentuk]
        a0 = {3: -90, 4: 45, 5: -90, 6: 0}[n]
        rr = r * (0.92 if n == 4 else 1)
        p = [(rr * math.cos(math.radians(a0 + 360 * k / n)), rr * math.sin(math.radians(a0 + 360 * k / n))) for k in range(n)]
    elif bentuk == 'belah ketupat':
        p = [(0, -r), (0.7 * r, 0), (0, r), (-0.7 * r, 0)]
    elif bentuk == 'bintang':
        p = []
        for k in range(10):
            rr = r if k % 2 == 0 else r * 0.45
            a = math.radians(-90 + 36 * k)
            p.append((rr * math.cos(a), rr * math.sin(a)))
    elif bentuk == 'plus':
        t = r * 0.34
        p = [(-t, -r), (t, -r), (t, -t), (r, -t), (r, t), (t, t), (t, r), (-t, r), (-t, t), (-r, t), (-r, -t), (-t, -t)]
    elif bentuk == 'panah':
        p = [(0, -r), (0.8 * r, 0.1 * r), (0.3 * r, 0.1 * r), (0.3 * r, r), (-0.3 * r, r), (-0.3 * r, 0.1 * r), (-0.8 * r, 0.1 * r)]
    else:
        raise ValueError(bentuk)
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    return [(cx + x * c - y * s, cy + x * s + y * c) for x, y in p]


def gambar_bentuk(page, bentuk, isi, rot, r, cx, cy):
    sh = page.new_shape()
    p = titik(bentuk, cx, cy, r, rot)
    if p is None:
        sh.draw_circle((cx, cy), r)
        sh.finish(color=INK, fill=ISI[isi], width=1.3)
    else:
        sh.draw_polyline(p)
        sh.finish(color=INK, fill=ISI[isi], width=1.3, closePath=True)
    sh.commit()


def _potong(p, q, r):
    """Potong ruas p-q ke persegi panjang r (Liang-Barsky); None bila di luar."""
    t0, t1, dx, dy = 0.0, 1.0, q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - r.x0), (dx, r.x1 - p[0]), (-dy, p[1] - r.y0), (dy, r.y1 - p[1])):
        if pp == 0:
            if qq < 0:
                return None
            continue
        t = qq / pp
        if pp < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    return None if t0 > t1 else ((p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy))


def pola_isi(page, rects, pola, jarak=4.2):
    """Arsir 'garis' (satu arah) atau 'kisi' (dua arah) di dalam persegi panjang."""
    sh = page.new_shape()
    for r in rects:
        d = r.width + r.height + 10
        for k in range(int(d / jarak) + 1):
            c = k * jarak
            for naik in ((True,) if pola == 'garis' else (True, False)):
                p = (r.x0 - 5, r.y0 + c - 5)
                q = (p[0] + d, p[1] - d) if naik else (p[0] + d, p[1] + d)
                if not naik:
                    p = (r.x0 - 5, r.y0 - d + c)
                    q = (p[0] + d, p[1] + d)
                seg = _potong(p, q, r)
                if seg:
                    sh.draw_line(*seg)
    sh.finish(color=INK, width=0.7)
    sh.commit()


def _potong_poli(p, q, pts):
    """Potong ruas p-q ke poligon cembung (Cyrus-Beck)."""
    luas = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
    sg = 1 if luas > 0 else -1
    t0, t1, dx, dy = 0.0, 1.0, q[0] - p[0], q[1] - p[1]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        ex, ey = b[0] - a[0], b[1] - a[1]
        num = sg * (ex * (p[1] - a[1]) - ey * (p[0] - a[0]))
        den = sg * (ex * dy - ey * dx)
        if abs(den) < 1e-9:
            if num < 0:
                return None
            continue
        t = -num / den
        if den > 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
    return None if t0 > t1 else ((p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy))


def pola_poli(page, pts, pola, jarak=4.2):
    """Arsir 'garis'/'kisi' di dalam poligon cembung."""
    x0, y0 = min(p[0] for p in pts), min(p[1] for p in pts)
    d = (max(p[0] for p in pts) - x0) + (max(p[1] for p in pts) - y0) + 10
    sh = page.new_shape()
    for k in range(int(d / jarak) + 1):
        c = k * jarak
        arah = [((x0 - 5, y0 + c - 5), (x0 - 5 + d, y0 + c - 5 - d))]
        if pola == 'kisi':
            arah.append(((x0 - 5, y0 - d + c), (x0 - 5 + d, y0 + c)))
        for p, q in arah:
            seg = _potong_poli(p, q, pts)
            if seg:
                sh.draw_line(*seg)
    sh.finish(color=INK, width=0.7)
    sh.commit()


def poligon_penuh(bentuk, cx, cy, r, rot):
    return titik(bentuk, cx, cy, r, rot)


def gambar_hati(page, cx, cy, r, isi):
    p = []
    for k in range(40):
        t = 2 * math.pi * k / 40
        p.append((cx + r * 16 * math.sin(t) ** 3 / 17, cy - r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17 + r * 0.05))
    sh = page.new_shape()
    sh.draw_polyline(p)
    sh.finish(color=INK, fill=ISI[isi], width=1.3, closePath=True)
    sh.commit()


def gambar_ikon(page, cx, cy, half, pr):
    t = pr[0]
    if t == 'Q':                       # lingkaran 4 sektor; sektor 0..3 searah jarum jam mulai kanan-atas
        _, sek, inti = pr
        r = 0.72 * half
        for q in sek:
            pts = [(cx, cy)] + [(cx + r * math.cos(math.radians(-90 + 90 * q + 90 * i / 16)), cy + r * math.sin(math.radians(-90 + 90 * q + 90 * i / 16))) for i in range(17)]
            sh = page.new_shape()
            sh.draw_polyline(pts)
            sh.finish(color=INK, fill=INK, width=0.8, closePath=True)
            sh.commit()
        sh = page.new_shape()
        sh.draw_circle((cx, cy), r)
        sh.draw_line((cx - r, cy), (cx + r, cy))
        sh.draw_line((cx, cy - r), (cx, cy + r))
        sh.finish(color=INK, width=1.3)
        if inti != 'tanpa':
            sh.draw_circle((cx, cy), 0.1 * half)
            sh.finish(color=INK, fill=ISI[inti], width=1.1)
        sh.commit()
    elif t == 'H':
        _, isi, uk, dx, dy = pr
        gambar_hati(page, cx + dx * half, cy + dy * half, uk * half, isi)
    elif t == 'B':                      # batang dua bagian: kiri/atas dan kanan/bawah
        _, a, b, pj, tegak = pr
        w, h = pj * half, 0.3 * half
        if tegak:
            w, h = h, w
        bag = [pymupdf.Rect(cx - w, cy - h, cx, cy + h), pymupdf.Rect(cx, cy - h, cx + w, cy + h)]
        if tegak:
            bag = [pymupdf.Rect(cx - w, cy - h, cx + w, cy), pymupdf.Rect(cx - w, cy, cx + w, cy + h)]
        for rc, pl in zip(bag, (a, b)):
            sh = page.new_shape()
            sh.draw_rect(rc)
            sh.finish(color=INK, fill=INK if pl == 'hitam' else (1, 1, 1), width=1.3)
            sh.commit()
            if pl in ('garis', 'kisi'):
                pola_isi(page, [rc], pl)
        sh = page.new_shape()
        sh.draw_rect(pymupdf.Rect(cx - w, cy - h, cx + w, cy + h))
        sh.finish(color=INK, width=1.5)
        sh.commit()
    elif t == 'F':                      # kipas garis dari satu titik, tiap ujung bertitik; sudut dari atas searah jarum jam
        _, k, ang, ujung = pr
        for off in {1: [0], 2: [-38, 38], 3: [-55, 0, 55], 4: [-66, -22, 22, 66], 5: [-70, -35, 0, 35, 70]}[k]:
            a = math.radians(ang + off)
            x0, y0 = cx, cy + 0.05 * half
            x1, y1 = x0 + 0.5 * half * math.sin(a), y0 - 0.5 * half * math.cos(a)
            sh = page.new_shape()
            sh.draw_line((x0, y0), (x1, y1))
            sh.finish(color=INK, width=1.8)
            if ujung != 'tanpa':
                sh.draw_circle((x1, y1), 0.1 * half)
                sh.finish(color=INK, fill=INK if ujung == 'hitam' else (1, 1, 1), width=1.5)
            sh.commit()
    elif t == 'N':                      # bangun bersusun: luar berpola, dalam berputar, titik pengiring
        _, luar, pl, dlm, pd, sat, rot = pr
        po = titik(luar, cx, cy, 0.66 * half, 0)
        sh = page.new_shape()
        sh.draw_polyline(po)
        sh.finish(color=INK, fill=INK if pl == 'hitam' else (1, 1, 1), width=1.5, closePath=True)
        sh.commit()
        if pl in ('garis', 'kisi'):
            pola_poli(page, po, pl)
            sh = page.new_shape()
            sh.draw_polyline(po)
            sh.finish(color=INK, width=1.5, closePath=True)
            sh.commit()
        pi = titik(dlm, cx, cy, 0.32 * half, rot)
        sh = page.new_shape()
        sh.draw_polyline(pi)
        sh.finish(color=(1, 1, 1) if (pd == 'hitam' and pl == 'hitam') else INK, fill=INK if pd == 'hitam' else (1, 1, 1), width=1.5, closePath=True)
        sh.commit()
        if pd == 'garis':
            pola_poli(page, pi, 'garis', 3.4)
            sh = page.new_shape()
            sh.draw_polyline(pi)
            sh.finish(color=INK, width=1.5, closePath=True)
            sh.commit()
        for (dx, dy) in [(-0.82, -0.82), (0.82, -0.82), (0.82, 0.82)][:sat]:
            sh = page.new_shape()
            sh.draw_circle((cx + dx * half, cy + dy * half), 0.1 * half)
            sh.finish(color=INK, fill=INK)
            sh.commit()
    elif t == 'X':                      # salib berpola
        _, pl, uk, inti = pr
        r, k = uk * half, 0.34 * uk * half
        rects = [pymupdf.Rect(cx - k, cy - r, cx + k, cy + r), pymupdf.Rect(cx - r, cy - k, cx + r, cy + k)]
        sh = page.new_shape()
        sh.draw_polyline(titik('plus', cx, cy, r, 0))
        sh.finish(color=INK, fill=INK if pl == 'hitam' else (1, 1, 1), width=1.4, closePath=True)
        sh.commit()
        if pl in ('garis', 'kisi'):
            pola_isi(page, rects, pl)
            sh = page.new_shape()
            sh.draw_polyline(titik('plus', cx, cy, r, 0))
            sh.finish(color=INK, width=1.4, closePath=True)
            sh.commit()
        if inti != 'tanpa':
            sh = page.new_shape()
            sh.draw_circle((cx, cy), 0.13 * half)
            sh.finish(color=INK, fill=(1, 1, 1) if inti == 'putih' else INK, width=1.2)
            sh.commit()


def gambar_figur(page, cx, cy, half, prims):
    """Kotak berisi figur; (cx,cy) pusat, half = setengah sisi kotak."""
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(cx - half, cy - half, cx + half, cy + half), radius=0.1)
    sh.finish(color=BINGKAI, fill=TINT, width=1.4)
    sh.commit()
    for pr in prims:
        t = pr[0]
        if t == 'S':
            _, b, isi, rot, uk, dx, dy = pr
            gambar_bentuk(page, b, isi, rot, 0.38 * half * uk, cx + dx * half, cy + dy * half)
        elif t == 'R':
            sh = page.new_shape()
            sh.draw_circle((cx, cy), 0.78 * half)
            sh.finish(color=INK, width=1.0)
            sh.commit()
        elif t == 'D':
            a = math.radians(-90 + 45 * pr[1])
            sh = page.new_shape()
            sh.draw_circle((cx + 0.78 * half * math.cos(a), cy + 0.78 * half * math.sin(a)), 0.07 * half)
            sh.finish(color=INK, fill=INK)
            sh.commit()
        elif t == 'K':                 # kotak hitam di sudut (0 kiri-atas, searah jarum jam)
            sx, sy = [(-1, -1), (1, -1), (1, 1), (-1, 1)][pr[1]]
            xa, xb, ya, yb = sorted((cx + sx * 0.5 * half, cx + sx * 0.9 * half)) + sorted((cy + sy * 0.5 * half, cy + sy * 0.9 * half))
            sh = page.new_shape()
            sh.draw_rect(pymupdf.Rect(xa, ya, xb, yb))
            sh.finish(color=INK, fill=INK)
            sh.commit()
        elif t == 'L':                 # kumpulan garis (x1, y1, x2, y2) dalam satuan setengah kotak
            for x1, y1, x2, y2 in pr[1]:   # satu shape per garis: kalau digabung, jalur otomatis ditutup dan muncul garis palsu
                sh = page.new_shape()
                sh.draw_line((cx + x1 * half, cy + y1 * half), (cx + x2 * half, cy + y2 * half))
                sh.finish(color=INK, width=1.6, lineCap=1, closePath=False)
                sh.commit()
        elif t == 'P':                 # poligon berisi warna: ('P', isi, ((x, y), ...)) dalam satuan setengah kotak
            sh = page.new_shape()
            sh.draw_polyline([(cx + x * half, cy + y * half) for x, y in pr[2]])
            sh.finish(color=INK, fill=ISI[pr[1]], width=1.3, closePath=True)
            sh.commit()
        elif t in 'QHBXFN':
            gambar_ikon(page, cx, cy, half, pr)
        elif t == 'C':
            sh = page.new_shape()
            sh.draw_circle((cx, cy), 0.82 * half)
            sh.finish(color=INK, width=1.0)
            for k in range(12):
                a = math.radians(30 * k)
                sh.draw_line((cx + 0.74 * half * math.sin(a), cy - 0.74 * half * math.cos(a)),
                             (cx + 0.82 * half * math.sin(a), cy - 0.82 * half * math.cos(a)))
            sh.finish(color=INK, width=0.8)
            for ang, pj, lebar in ((pr[1], 0.42, 3.2), (pr[2], 0.68, 1.6)):
                a = math.radians(ang)
                sh.draw_line((cx, cy), (cx + pj * half * math.sin(a), cy - pj * half * math.cos(a)))
                sh.finish(color=INK, width=lebar)
            sh.draw_circle((cx, cy), 0.04 * half)
            sh.finish(color=INK, fill=INK)
            sh.commit()


def tanya(page, cx, cy, half):
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(cx - half, cy - half, cx + half, cy + half), radius=0.1)
    sh.finish(color=RED, fill=(1.0, 0.97, 0.9), width=1.4, dashes='[4 3] 0')
    sh.commit()
    page.insert_text((cx - 6, cy + 9), '?', fontsize=28, fontname='hebo', color=RED)


def panah_kecil(page, cx, cy):
    sh = page.new_shape()
    sh.draw_polyline([(cx - 4, cy - 7), (cx + 3, cy), (cx - 4, cy + 7)])
    sh.finish(color=RED, width=2.2, closePath=False)
    sh.commit()


def huruf(page, cx, y, h):
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(cx - 11, y - 1, cx + 11, y + 17), radius=0.35)
    sh.finish(color=NAVY, fill=NAVY)
    sh.commit()
    page.insert_text((cx - 3.8, y + 12), h, fontsize=10.5, fontname='hebo', color=(1, 1, 1))


def bungkus(teks, fontname, ukuran, lebar):
    baris, cur = [], ''
    for kata in teks.split():
        coba = (cur + ' ' + kata).strip()
        if pymupdf.get_text_length(coba, fontname=fontname, fontsize=ukuran) <= lebar or not cur:
            cur = coba
        else:
            baris.append(cur)
            cur = kata
    return baris + [cur] if cur else baris


def paragraf(page, x, y, lebar, teks, ukuran=10.5, font='helv', warna=(0.1, 0.1, 0.1), jarak=1.4):
    """Tulis teks berbungkus mulai y (atas); kembalikan y berikutnya."""
    for b in bungkus(teks, font, ukuran, lebar):
        y += ukuran * jarak
        page.insert_text((x, y - ukuran * 0.25), b, fontsize=ukuran, fontname=font, color=warna)
    return y + 3


def baris_tebal(page, x, y, lebar, awal, sisa, ukuran=10.5, warna_awal=(0.1, 0.1, 0.1)):
    """Teks 'awal' tebal diikuti 'sisa' biasa dalam satu paragraf."""
    lw = pymupdf.get_text_length(awal + ' ', fontname='hebo', fontsize=ukuran)
    kata = sisa.split()
    baris, cur = [], ''
    first = True
    lim = lebar - lw
    for k in kata:
        coba = (cur + ' ' + k).strip()
        if pymupdf.get_text_length(coba, fontname='helv', fontsize=ukuran) <= (lim if first else lebar) or not cur:
            cur = coba
        else:
            baris.append(cur)
            first = False
            cur = k
    baris.append(cur)
    y += ukuran * 1.4
    page.insert_text((x, y - ukuran * 0.25), awal, fontsize=ukuran, fontname='hebo', color=warna_awal)
    page.insert_text((x + lw, y - ukuran * 0.25), baris[0], fontsize=ukuran, fontname='helv', color=(0.1, 0.1, 0.1))
    for b in baris[1:]:
        y += ukuran * 1.4
        page.insert_text((x, y - ukuran * 0.25), b, fontsize=ukuran, fontname='helv', color=(0.1, 0.1, 0.1))
    return y + 3


def tabel(page, x, y, lebar, kepala, baris, bobot, tebal_kolom=0, sorot=None):
    """Tabel sederhana; sorot = indeks baris atau kolom (('baris'|'kolom', i)) yang diberi warna."""
    tot = sum(bobot)
    kol = [lebar * b / tot for b in bobot]
    xs = [x + sum(kol[:i]) for i in range(len(kol))]
    ukuran = 9.5
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(x, y, x + lebar, y + 20))
    sh.finish(color=NAVY, fill=NAVY)
    sh.commit()
    for i, t in enumerate(kepala):
        tw = pymupdf.get_text_length(t, fontname='hebo', fontsize=ukuran)
        page.insert_text((xs[i] + (kol[i] - tw) / 2, y + 14), t, fontsize=ukuran, fontname='hebo', color=(1, 1, 1))
    y += 20
    for r, sel in enumerate(baris):
        lines = [bungkus(str(c), 'helv', ukuran, kol[i] - 8) for i, c in enumerate(sel)]
        h = max(len(l) for l in lines) * 12.5 + 7
        sh = page.new_shape()
        for i in range(len(sel)):
            hi = sorot and ((sorot[0] == 'baris' and sorot[1] == r) or (sorot[0] == 'kolom' and sorot[1] == i))
            sh.draw_rect(pymupdf.Rect(xs[i], y, xs[i] + kol[i], y + h))
            sh.finish(color=(0.78, 0.86, 0.84), fill=ORANGE if hi else (1, 1, 1), width=0.6)
        sh.commit()
        for i, ls in enumerate(lines):
            fn = 'hebo' if (i == tebal_kolom or (sorot and sorot[0] == 'baris' and sorot[1] == r)) else 'helv'
            for j, t in enumerate(ls):
                tw = pymupdf.get_text_length(t, fontname=fn, fontsize=ukuran)
                page.insert_text((xs[i] + (kol[i] - tw) / 2, y + 13 + 12.5 * j), t, fontsize=ukuran, fontname=fn, color=(0.1, 0.1, 0.1))
        y += h
    return y + 6


def baris_opsi(page, y, prims_opsi, half, jarak, kolom=5):
    """Pilihan A-E dalam baris (kolom per baris); huruf di atas kotak. Kembalikan y akhir."""
    n = len(prims_opsi)
    for start in range(0, n, kolom):
        grup = prims_opsi[start:start + kolom]
        tot = len(grup) * 2 * half + (len(grup) - 1) * jarak
        x0 = (W - tot) / 2
        for i, pr in enumerate(grup):
            cx = x0 + half + i * (2 * half + jarak)
            huruf(page, cx, y, 'ABCDE'[start + i])
            gambar_figur(page, cx, y + 20 + half, half, pr)
        y += 20 + 2 * half + 14
    return y


def kepala(page, y, label, teks=None, lebar_teks=None):
    """Pil indigo berisi label + garis tipis; kembalikan y berikutnya."""
    tw = pymupdf.get_text_length(label, fontname='hebo', fontsize=10) + 20
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(16, y, 16 + tw, y + 20), radius=0.5)
    sh.finish(color=NAVY, fill=NAVY)
    sh.draw_line((22 + tw, y + 10), (W - 16, y + 10))
    sh.finish(color=BINGKAI, width=0.8)
    sh.commit()
    page.insert_text((26, y + 14), label, fontsize=10, fontname='hebo', color=(1, 1, 1))
    return y + 28


def halaman_soal(doc, spec, n=0):
    page = doc.new_page(width=W, height=1000)
    y = 14  # tanpa pil "SOAL n": nomor sudah ditampilkan aplikasi
    y = paragraf(page, 16, y, W - 32, spec['instruksi'], 11, 'helv', (0.18, 0.16, 0.38))
    y += 8
    lay = spec['layout']
    if lay == 'seri':
        n = len(spec['soal']) + 1
        half, gap = (48 if n == 5 else 56), 26
        tot = n * 2 * half + (n - 1) * gap
        x0 = (W - tot) / 2
        for i in range(n):
            cx = x0 + half + i * (2 * half + gap)
            if i < n - 1:
                gambar_figur(page, cx, y + half, half, spec['soal'][i])
            else:
                tanya(page, cx, y + half, half)
            if i < n - 1:
                panah_kecil(page, cx + half + gap / 2, y + half)
        y += 2 * half + 12
        y = baris_opsi(page, y, spec['opsi'], 48, 26)
    elif lay == 'analogi':
        half, gap, gap2 = 46, 30, 54
        tot = 4 * 2 * half + 2 * gap + gap2
        x0 = (W - tot) / 2
        xs = [x0 + half, x0 + 3 * half + gap, x0 + 5 * half + gap + gap2, x0 + 7 * half + 2 * gap + gap2]
        for i, cx in enumerate(xs):
            if i < 3:
                gambar_figur(page, cx, y + half, half, spec['soal'][i])
            else:
                tanya(page, cx, y + half, half)
        for cx in (xs[0] + half + gap / 2, xs[2] + half + gap / 2):
            panah_kecil(page, cx, y + half)
        y += 2 * half + 14
        y = baris_opsi(page, y, spec['opsi'], 48, 26)
    elif lay == 'matriks':
        half = 40
        st = 2 * half + 8
        x0 = (W - (3 * st - 8)) / 2
        for r in range(3):
            for c in range(3):
                cx, cy = x0 + half + c * st, y + half + r * st
                if (r, c) == (2, 2):
                    tanya(page, cx, cy, half)
                else:
                    gambar_figur(page, cx, cy, half, spec['soal'][r * 3 + c])
        y += 6 * half + 32
        y = baris_opsi(page, y, spec['opsi'], 46, 26)
    elif lay == 'beda':
        y = baris_opsi(page, y, spec['opsi'], 62, 22, kolom=3)
    page.set_cropbox(pymupdf.Rect(0, 0, W, y + 6))
    return page


def halaman_bahas(doc, spec, n=0):
    page = doc.new_page(width=W, height=1000)
    b = spec['bahas']
    y = 14  # tanpa pil "PEMBAHASAN n"
    half = 38
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(10, y - 4, W - 10, y + 2 * half + 4), radius=0.08)
    sh.finish(color=(0.93, 0.7, 0.2), fill=ORANGE, width=1)
    sh.commit()
    gambar_figur(page, 20 + half, y + half, half, spec['opsi'][ord(spec['kunci']) - 65])
    tx = 20 + 2 * half + 18
    ty = y + 14
    ty = baris_tebal(page, tx, ty, W - tx - 16, f"Jawaban: pilihan {spec['kunci']}.", b['ringkas'], 11.5)
    y += 2 * half + 12
    y += 4
    y = paragraf(page, 16, y, W - 32, b['aturan'], 10.5)
    for i, p in enumerate(b['poin'], 1):
        y = baris_tebal(page, 24, y, W - 48, f'{i}.', p, 10.5)
    y += 4
    if b.get('tabel'):
        k, bar, bob, sorot = b['tabel']
        y = tabel(page, 16, y, W - 32, k, bar, bob, 0, sorot)
    for j in b['jebakan']:
        y = baris_tebal(page, 16, y, W - 32, 'Jebakan:', j, 9.3, JEBAKAN)
    page.set_cropbox(pymupdf.Rect(0, 0, W, y + 6))
    return page


def pangkas(im, pad=12):
    from PIL import ImageChops
    bg = Image.new('RGB', im.size, (255, 255, 255))
    kotak = ImageChops.difference(im.convert('RGB'), bg).convert('L').point(lambda v: 255 if v > 12 else 0).getbbox()
    x0, y0, x1, y1 = kotak
    return im.crop((max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, im.width), min(y1 + pad, im.height)))


def simpan(page, path, zoom=1.7):
    pm = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    im = Image.open(io.BytesIO(pm.tobytes('png')))
    pangkas(im).save(path, 'WEBP', quality=85)


def buat_materi(kode, judul, specs, pdf_dir, img_dir):
    """Tulis PDF (2 halaman per soal: soal, pembahasan) dan WebP terpotong; kembalikan entri bank."""
    os.makedirs(os.path.join(img_dir, kode), exist_ok=True)
    os.makedirs(pdf_dir, exist_ok=True)
    doc = pymupdf.open()
    out = []
    for n, sp in enumerate(specs, 1):
        simpan(halaman_soal(doc, sp, n), os.path.join(img_dir, kode, f'q{n}.webp'))  # render sebelum halaman berikut dibuat
        simpan(halaman_bahas(doc, sp, n), os.path.join(img_dir, kode, f'p{n}.webp'))
        out.append({'id': f'{kode}-{n}', 'q': f'{kode}/q{n}.webp', 'p': f'{kode}/p{n}.webp', 'kunci': sp['kunci'], **({'level': sp['level']} if sp.get('level') else {})})
    doc.save(os.path.join(pdf_dir, f'{judul}.pdf'))
    return {'id': kode, 'judul': judul, 'soal': out}


def susun(rng, huruf, benar, salah):
    """Letakkan jawaban benar di huruf kunci di antara 4 pengecoh (acak); kembalikan 5 pasangan (nilai, keterangan|None)."""
    s = list(salah)
    rng.shuffle(s)
    s.insert('ABCDE'.index(huruf), (benar, None))
    return s


def kunci_acak(rng, n):
    k = list('ABCDE') * (n // 5 + 1)
    rng.shuffle(k)
    return k[:n]


def tingkat(specs):
    """Beri spec['level'] dari spec['skor'] (kerumitan): sepertiga terendah Mudah, tengah Sedang, tertinggi Sulit. Urutan spec tidak berubah."""
    urut = sorted(range(len(specs)), key=lambda i: (specs[i]['skor'], i))
    for r, i in enumerate(urut):
        specs[i]['level'] = ('Mudah', 'Sedang', 'Sulit')[3 * r // len(specs)]
    return specs
