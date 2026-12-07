"""Kerangka bersama soal figural buatan sendiri: gambar bentuk, tata letak soal/pembahasan, PDF -> WebP terpotong.

Satu gambar (figur) = daftar primitif (hashable, urutan tidak penting):
  ('S', bentuk, isi, putar, ukuran, dx, dy)  bentuk di dalam kotak; dx,dy dalam satuan setengah kotak
  ('R',)                                      cincin
  ('D', posisi)                               titik di cincin, posisi 0-7 searah jarum jam dari atas
  ('C', jarum_pendek, jarum_panjang)          jam (derajat searah jarum jam dari atas)
"""
import io, math, os
import pymupdf
from PIL import Image

INK = (0.06, 0.06, 0.06)
NAVY = (0.0, 0.42, 0.42)        # teal: judul, kepala tabel, huruf pilihan
ORANGE = (0.87, 0.96, 0.92)    # mint: sorot jawaban
RED = (0.0, 0.42, 0.42)        # tanda tanya
GREY = (0.0, 0.42, 0.42)
BINGKAI = (0.0, 0.42, 0.42)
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


def gambar_figur(page, cx, cy, half, prims):
    """Kotak berisi figur; (cx,cy) pusat, half = setengah sisi kotak."""
    sh = page.new_shape()
    sh.draw_rect(pymupdf.Rect(cx - half, cy - half, cx + half, cy + half))
    sh.finish(color=BINGKAI, width=1.2)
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
    sh.draw_rect(pymupdf.Rect(cx - half, cy - half, cx + half, cy + half))
    sh.finish(color=BINGKAI, width=1.2)
    sh.commit()
    page.insert_text((cx - 6, cy + 9), '?', fontsize=28, fontname='hebo', color=RED)


def panah_kecil(page, cx, cy):
    sh = page.new_shape()
    sh.draw_polyline([(cx - 4, cy - 7), (cx + 3, cy), (cx - 4, cy + 7)])
    sh.finish(color=GREY, width=1.6, closePath=False)
    sh.commit()


def huruf(page, cx, y, h):
    sh = page.new_shape()
    sh.draw_circle((cx, y + 8), 8)
    sh.finish(color=NAVY, fill=NAVY)
    sh.commit()
    page.insert_text((cx - 3.6, y + 11.5), h, fontsize=10, fontname='hebo', color=(1, 1, 1))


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


def halaman_soal(doc, spec):
    page = doc.new_page(width=W, height=1000)
    y = 14
    y = paragraf(page, 16, y, W - 32, spec['instruksi'], 11.5)
    y += 8
    lay = spec['layout']
    if lay == 'seri':
        half, gap = 48, 26
        tot = 5 * 2 * half + 4 * gap
        x0 = (W - tot) / 2
        for i in range(5):
            cx = x0 + half + i * (2 * half + gap)
            if i < 4:
                gambar_figur(page, cx, y + half, half, spec['soal'][i])
            else:
                tanya(page, cx, y + half, half)
            if i < 4:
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
        tot = 3 * 2 * half
        x0 = (W - tot) / 2
        for r in range(3):
            for c in range(3):
                cx, cy = x0 + half + c * 2 * half, y + half + r * 2 * half
                if (r, c) == (2, 2):
                    tanya(page, cx, cy, half)
                else:
                    gambar_figur(page, cx, cy, half, spec['soal'][r * 3 + c])
        y += 6 * half + 16
        y = baris_opsi(page, y, spec['opsi'], 46, 26)
    elif lay == 'beda':
        y = baris_opsi(page, y, spec['opsi'], 62, 22, kolom=3)
    page.set_cropbox(pymupdf.Rect(0, 0, W, y + 6))
    return page


def halaman_bahas(doc, spec):
    page = doc.new_page(width=W, height=1000)
    b = spec['bahas']
    y = 14
    half = 38
    gambar_figur(page, 16 + half, y + half, half, spec['opsi'][ord(spec['kunci']) - 65])
    tx = 16 + 2 * half + 18
    ty = y + 14
    ty = baris_tebal(page, tx, ty, W - tx - 16, f"Jawaban: pilihan {spec['kunci']}.", b['ringkas'], 11.5)
    y += 2 * half + 12
    page.insert_text((16, y + 16), 'Pembahasan', fontsize=13, fontname='hebo', color=NAVY)
    y += 24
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
        simpan(halaman_soal(doc, sp), os.path.join(img_dir, kode, f'q{n}.webp'))  # render sebelum halaman berikut dibuat
        simpan(halaman_bahas(doc, sp), os.path.join(img_dir, kode, f'p{n}.webp'))
        out.append({'id': f'{kode}-{n}', 'q': f'{kode}/q{n}.webp', 'p': f'{kode}/p{n}.webp', 'kunci': sp['kunci']})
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
