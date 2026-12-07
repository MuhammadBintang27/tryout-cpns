"""Potong soal & pembahasan dari PDF menjadi gambar WebP + backend/data/bank.json.

Jalankan dari d:/CPNS:  python tools/extract.py
Setelah itu jalankan tools/soal_cerita.py (bank.json ditulis ulang, materi soal teks ikut hilang).
Diagnosa tanpa render gambar:  NORENDER=1 python tools/extract.py TIU
"""
import io, json, os, re, sys, glob
import pymupdf
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'Soal', '1800++ SOAL SKD LENGKAP 2027')
OUT = os.path.join(ROOT, 'backend', 'data')
ZOOM = 1.7
CATS = {'TWK': 'TWK (Tes Wawasan Kebangsaan)', 'TIU': 'TIU (Tes Intelensia Umum)', 'TKP': 'TKP (Tes Karakteristik Pribadi)'}

SPLIT = re.compile(r'^(BAGIAN2.*PEMBAHASAN|PEMBAHASAN|KunciJawaban|KunciSkor)')
SECTION = re.compile(r'^(BAGIAN|PEMBAHASAN|Soal\s*\d+\s*[–-]\s*\d+\s*$|B A G I A N)')


def page_lines(page):
    out = []
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp:
                continue
            t = ''.join(s['text'] for s in l['spans']).strip()
            bold = 'Bold' in sp[0]['font'] or (sp[0]['flags'] & 16) > 0
            out.append(dict(x=l['bbox'][0], y0=l['bbox'][1], t=t, bold=bold))
    out.sort(key=lambda L: (round(L['y0']), L['x']))
    return out


def content_box(page, lines):
    """Batas atas/bawah isi halaman (tanpa header & footer)."""
    H = page.rect.height
    top = [L['y0'] + 12 for L in lines if L['y0'] < 0.065 * H]
    bot = [L['y0'] for L in lines if L['y0'] > 0.93 * H]
    return (max(top) + 2 if top else 0.03 * H), (min(bot) - 3 if bot else 0.97 * H)


def trim(img, pad=14):
    """Buang ruang putih kosong di bawah & kanan (soal terakhir di halaman)."""
    box = Image.eval(img.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if not box:
        return img
    return img.crop((0, 0, min(img.width, box[2] + pad), min(img.height, box[3] + pad)))


def anchor_num(L, style):
    t = L['t']
    if style == 'alone':
        return int(t) if L['bold'] and re.fullmatch(r'\d{1,3}', t) else None
    # "12.", "12.KOMPAS", "12. Jawaban B" — tapi bukan baris daftar kunci "12. B"
    m = re.match(r'^(\d{1,3})\.(?!\s*[A-E]\s*$)(?!\d)', t)
    return int(m.group(1)) if m else None


class Doc:
    def __init__(self, path):
        self.doc = pymupdf.open(path)
        self.pages = []
        for p in self.doc:
            lines = page_lines(p)
            top, bot = content_box(p, lines)
            self.pages.append(dict(lines=lines, top=top, bot=bot, W=p.rect.width))
        self.split = next(i for i in range(1, len(self.pages))
                          if any(SPLIT.match(L['t'].replace(' ', '')) for L in self.pages[i]['lines']))

    def slots(self, start, end, mid):
        """Urutan baca: (halaman, kolom). mid=None berarti satu kolom."""
        for pi in range(start, end):
            for c in ((0,) if mid is None else (0, 1)):
                yield pi, c

    def col_lines(self, pi, c, mid):
        return [L for L in self.pages[pi]['lines'] if mid is None or (L['x'] >= mid) == (c == 1)]

    def find_run(self, start, end, style, mid, first):
        run, k = [], first
        for pi, c in self.slots(start, end, mid):
            for L in self.col_lines(pi, c, mid):
                xo = L['x'] - (mid if c else 0)
                if xo < (80 if c == 0 else 30) and anchor_num(L, style) == k:
                    run.append((pi, c, L['y0'] - 4))
                    k += 1
        return run

    def best_run(self, start, end):
        best, bmid, bfirst = [], None, 1
        for style in ('alone', 'dot'):
            for first in (1, 51):  # shortcut: Figural Abstrak bernomor 51-100; tambah di sini kalau ada file lain
                for mid in (None, 'auto'):
                    m = None
                    if mid == 'auto':
                        # kolom kanan: anchor bernomor di sekitar tengah halaman
                        xs = [L['x'] for p in self.pages[start:end] for L in p['lines']
                              if anchor_num(L, style) and 0.45 * p['W'] < L['x'] < 0.6 * p['W']]
                        if len(xs) < 5:
                            continue
                        m = min(xs) - 6
                    run = self.find_run(start, end, style, m, first)
                    if len(run) > len(best):
                        best, bmid, bfirst = run, m, first
        return best, bmid, bfirst

    def segments(self, a, b, mid):
        """Potongan (halaman, kolom, y0, y1) dari anchor a sampai sebelum anchor b (None = akhir kolom)."""
        slots = list(self.slots(a[0], (b[0] if b else a[0]) + 1, mid))
        si = slots.index((a[0], a[1]))
        ei = slots.index((b[0], b[1])) if b else si
        segs = []
        for i in range(si, ei + 1):
            pi, c = slots[i]
            pg = self.pages[pi]
            y0 = a[2] if i == si else pg['top']
            y1 = b[2] if (b and i == ei) else pg['bot']
            # judul bagian yang nyelip sebelum soal berikutnya tidak ikut
            for L in self.col_lines(pi, c, mid):
                if y0 + 12 < L['y0'] < y1 and SECTION.match(L['t']):
                    y1 = L['y0'] - 4
                    break
            if y1 - y0 > 10:
                segs.append((pi, c, y0, y1))
        return segs

    def render(self, segs, mid, path):
        parts = []
        for pi, c, y0, y1 in segs:
            r = self.doc[pi].rect
            x0, x1 = (r.x0 + 22, r.x1 - 18) if mid is None else ((r.x0 + 22, mid - 2) if c == 0 else (mid - 6, r.x1 - 18))
            pix = self.doc[pi].get_pixmap(matrix=pymupdf.Matrix(ZOOM, ZOOM), clip=pymupdf.Rect(x0, y0, x1, y1))
            parts.append(Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGB'))
        img = Image.new('RGB', (max(p.width for p in parts), sum(p.height for p in parts)), 'white')
        y = 0
        for p in parts:
            img.paste(p, (0, y))
            y += p.height
        trim(img).save(path, 'WEBP', quality=72, method=6)

    def text(self, segs, mid):
        return [(pi, L) for pi, c, y0, y1 in segs for L in self.col_lines(pi, c, mid) if y0 <= L['y0'] < y1]

    def kunci_list(self):
        text = '\n'.join(L['t'] for p in self.pages[self.split:self.split + 3] for L in p['lines'])
        m = re.search(r'Kunci (Jawaban|Skor)', text)
        if not m:
            return {}
        out = {}
        for n, c in re.findall(r'(?<![\d.])(\d{1,3})\.\s*\(?([A-Ea-e])\b', text[m.end():m.end() + 4000]):
            out.setdefault(int(n), c.upper())  # kemunculan pertama = tabel kunci; sesudahnya teks langkah
        return out


def tkp_scores(lines):
    """Tabel skor TKP: huruf opsi A-E di kolom kiri, skor 1-5 di baris yang sama (y terdekat)."""
    nums = [(pi, L) for pi, L in lines if re.fullmatch(r'[1-5]', L['t']) and L['x'] > 150]
    sc = {}
    for pi, L in lines:
        if re.fullmatch(r'[A-E]', L['t']) and L['t'] not in sc:
            near = [(abs(N['y0'] - L['y0']), int(N['t'])) for pj, N in nums if pj == pi and abs(N['y0'] - L['y0']) < 30]
            if near:
                sc[L['t']] = min(near)[1]
    return sc if sorted(sc) == list('ABCDE') and sorted(sc.values()) == [1, 2, 3, 4, 5] else None


JUDUL = {'TIK': 'TIK', 'ANALOGI KATA Part 2': 'Analogi Kata (Part 2)', 'KECUKUPAN DATA part 2': 'Kecukupan Data (Part 2)',
         'KUANTITATIF 3 Variabel': 'Kuantitatif 3 Variabel', 'SOAL PECAHAN HOTS': 'Pecahan HOTS', 'POLA BILANGAN PART 2': 'Pola Bilangan (Part 2)'}


def nice_title(name):
    t = re.sub(r'^\d+\.\s*', '', name)
    t = re.sub(r'\s*\((new update|1)\)|\s*revisi', '', t, flags=re.I).strip()
    if t in JUDUL:
        return JUDUL[t]
    return t.title() if t.isupper() or t.islower() else t


def process(cat, path):
    name = os.path.basename(path)[:-4]
    num = int(re.match(r'(\d+)', name).group(1))
    fid = f'{cat.lower()}{num:02d}'
    d = Doc(path)
    qa, qmid, first = d.best_run(0, d.split)
    pa, pmid, _ = d.best_run(d.split, len(d.pages))
    kl = d.kunci_list()
    n = min(len(qa), len(pa))
    problems = [] if len(qa) == len(pa) else [f'JUMLAH {len(qa)}!={len(pa)}']
    os.makedirs(os.path.join(OUT, 'img', fid), exist_ok=True)
    items = []
    for i in range(n):
        qs = d.segments(qa[i], qa[i + 1] if i + 1 < len(qa) else None, qmid)
        ps = d.segments(pa[i], pa[i + 1] if i + 1 < len(pa) else None, pmid)
        item = {'id': f'{fid}-{i + 1}', 'q': f'{fid}/q{i + 1}.webp', 'p': f'{fid}/p{i + 1}.webp'}
        if not os.environ.get('NORENDER'):
            d.render(qs, qmid, os.path.join(OUT, 'img', item['q']))
            d.render(ps, pmid, os.path.join(OUT, 'img', item['p']))
        ptext = d.text(ps, pmid)
        no = first + i
        if cat == 'TKP':
            sc = tkp_scores(ptext)
            if not sc:
                problems.append(f'skor#{no}')
            elif kl.get(no) and sc[kl[no]] != 5:
                problems.append(f'skor5#{no}')
            item['skor'] = sc
        else:
            j = ' '.join(L['t'] for _, L in ptext)
            mm = re.search(r'Jawaban\s*[:：]?\s*\(?([A-Ea-e])\b', j)
            # jawaban di pembahasan soal itu sendiri lebih dipercaya daripada tabel kunci
            key = mm.group(1).upper() if mm else kl.get(no)
            if mm and kl.get(no) and key != kl[no]:
                problems.append(f'beda#{no}:{kl[no]}/{key}')
            if not key:
                problems.append(f'kunci#{no}')
            item['kunci'] = key
        items.append(item)
    print(f'{fid:6} {nice_title(name)[:26]:26} soal={len(qa):3} pemb={len(pa):3} kunci={len(kl):3} mulai={first} kol={qmid is not None}/{pmid is not None}',
          ' '.join(problems[:10]), file=sys.stderr)
    judul = 'Taksiran (Part 2)' if fid == 'tiu19' else nice_title(name)  # dua file bernama "TAKSIRAN"
    return {'id': fid, 'judul': judul, 'soal': items}


def main():
    only = sys.argv[1:]
    bank = {}
    for cat, folder in CATS.items():
        files = sorted(glob.glob(os.path.join(SRC, folder, '*.pdf')), key=lambda f: int(re.match(r'\d+', os.path.basename(f)).group()))
        bank[cat] = [process(cat, f) for f in files if not only or any(o in f for o in only)]
    if not only:
        with open(os.path.join(OUT, 'bank.json'), 'w', encoding='utf-8') as fh:
            json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
