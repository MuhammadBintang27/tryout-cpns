"""Impor soal TIU dari file .md (D:/Work/CPNS/TIU (Tes Intelensia Umum)) ke backend/data/bank.json.

Jalankan dari d:/CPNS:  python tools/tiu_md.py
Format soal sama dengan tools/twk_md.py ("##### N", "Kunci: X", teks + pilihan A-E, "Konsep:", "Pembahasan:").
Satu .md menggantikan materi lama (bagian Part 2 digabung). Rangkuman memakai data/rangkuman/<id>.txt. Aman dijalankan ulang.
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')
SRC = r'D:\Work\CPNS\TIU (Tes Intelensia Umum)'
MATERI = [('tiu01', 'Silogisme'), ('tiu02', 'Penalaran Analitis'), ('tiu03', 'Persamaan Nilai'),
          ('tiu04', 'Kecukupan Data'), ('tiu05', 'Pola Bilangan'), ('tiu06', 'Optimasi Biaya'),
          ('tiu10', 'Soal Cerita Argumen'), ('tiu12', 'Analogi Kata'), ('tiu13', 'Pecahan HOTS'),
          ('tiu14', 'Taksiran'), ('tiu20', 'Penalaran Induktif'), ('tiu21', 'Kuantitatif 3 Variabel')]
# id lama yang digabung ke materi di atas (Part 2 / judul ganda)
HAPUS = {'tiu15', 'tiu16', 'tiu17', 'tiu18', 'tiu19'}

# "Bulan 1 = 800; Bulan 2 = 740; ..." (satu baris) -> tabel markdown agar tampil sebagai tabel
DERET = re.compile(r'^(\w+) \d+ = [^;\n]+(?:; \1 \d+ = [^;\n]+)+$', re.M)


def tabel(m):
    kv = [p.split(' = ') for p in m.group(0).split('; ')]
    return '| ' + ' | '.join(k for k, _ in kv) + ' |\n|' + ':-:|' * len(kv) + '\n| ' + ' | '.join(v for _, v in kv) + ' |'


def baca(kode, judul):
    with open(os.path.join(SRC, judul + '.md'), encoding='utf-8') as fh:
        teks = fh.read().replace('\r\n', '\n')
    out = []
    for n, blok in enumerate(re.split(r'^##### \d+\s*$', teks, flags=re.M)[1:], 1):
        m = re.match(r'\s*Kunci:\s*([A-E])\s*\n(.*?)\n\s*(Konsep:.*)', blok, re.S)
        assert m, (judul, n)
        kunci, soal, bahas = m.group(1), DERET.sub(tabel, m.group(2).strip()), m.group(3).strip()
        opsi = dict(re.findall(r'^([A-E])\. (.+)$', soal, re.M))
        assert len(opsi) == 5 and kunci in opsi, (judul, n)
        out.append({'id': f'{kode}-{n}', 'teks': soal, 'bahas': f'{bahas}\n\nJawaban: {kunci}. {opsi[kunci]}', 'kunci': kunci})
    return out


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    ids = {k for k, _ in MATERI} | HAPUS
    baru = [{'id': k, 'judul': j, 'soal': baca(k, j)} for k, j in MATERI]
    bank['TIU'] = sorted(baru + [m for m in bank['TIU'] if m['id'] not in ids], key=lambda m: m['id'])
    for m in baru:
        print(m['id'], m['judul'], len(m['soal']))
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
