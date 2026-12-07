"""Impor soal TWK dan TKP dari file .md (D:/Work/CPNS/<kategori>) ke backend/data/bank.json.

Jalankan dari d:/CPNS:  python tools/twk_md.py
Tiap soal di .md: "##### N", "Kunci: X" (TWK) atau "Skor: A=5 B=2 ..." (TKP), teks + pilihan A-E, lalu "Konsep:", "Alasan...", "Mengapa/Penjelasan...".
Materi twk01-05 dan tkp01-06 memakai rangkuman data/rangkuman/<id>.txt yang sudah ada. Aman dijalankan ulang (materi diganti).
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
SRC = r'D:\Work\CPNS'
DIR = {'TWK': 'TWK (Tes Wawasan Kebangsaan)', 'TKP': 'TKP (Tes Karakteristik Pribadi)'}
MATERI = {
    'TWK': [('twk01', 'Bahasa Indonesia'), ('twk02', 'Bela Negara'), ('twk03', 'Integritas'),
            ('twk04', 'Nasionalisme'), ('twk05', 'Pilar Negara')],
    'TKP': [('tkp01', 'Pelayanan Publik'), ('tkp02', 'TIK'), ('tkp03', 'Anti Radikalisme'),
            ('tkp04', 'Profesionalisme'), ('tkp05', 'Jejaring Kerja'), ('tkp06', 'Sosial Budaya')],
}


def baca(kat, kode, judul):
    with open(os.path.join(SRC, DIR[kat], judul + '.md'), encoding='utf-8') as fh:
        teks = fh.read().replace('\r\n', '\n')
    out = []
    for n, blok in enumerate(re.split(r'^##### \d+\s*$', teks, flags=re.M)[1:], 1):
        m = re.match(r'\s*(?:Kunci|Skor):\s*(.+?)\s*\n(.*?)\n\s*(Konsep:.*)', blok, re.S)
        assert m, (judul, n)
        kunci, soal, bahas = m.group(1), m.group(2).strip(), m.group(3).strip()
        opsi = dict(re.findall(r'^([A-E])\. (.+)$', soal, re.M))
        assert len(opsi) == 5, (judul, n)
        s = {'id': f'{kode}-{n}', 'teks': soal}
        if kat == 'TWK':
            assert kunci in opsi, (judul, n)
            s.update(bahas=f'{bahas}\n\nJawaban: {kunci}. {opsi[kunci]}', kunci=kunci)
        else:
            skor = {h: int(v) for h, v in re.findall(r'([A-E])=(\d)', kunci)}
            assert sorted(skor) == list(opsi) and sorted(skor.values()) == [1, 2, 3, 4, 5], (judul, n)
            s.update(bahas=bahas, skor=skor)
        out.append(s)
    return out


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    for kat, materi in MATERI.items():
        ids = {k for k, _ in materi}
        baru = [{'id': k, 'judul': j, 'soal': baca(kat, k, j)} for k, j in materi]
        bank[kat] = baru + [m for m in bank[kat] if m['id'] not in ids]
        for m in baru:
            print(m['id'], m['judul'], len(m['soal']))
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
