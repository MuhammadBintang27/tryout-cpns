"""TIU: ganti soal yang masih dekat dengan PDF sumber. Taksiran (tiu14) dan sewa dua paket (tiu06)
dibangkitkan ulang dengan angka dan konteks baru; Soal Cerita Argumen (tiu10) ditulis tangan.
Jalankan dari d:/CPNS: python tools/ganti_tiu.py"""
import json, random, math

BANK = 'backend/data/bank.json'
H = 'ABCDE'


def rp(n):
    return 'Rp' + f'{int(n):,}'.replace(',', '.')


def titik(n):
    return f'{int(n):,}'.replace(',', '.')


# ---------- tiu14: taksiran ----------
KONSEP14 = 'Taksiran: bulatkan bilangan yang sulit ke bilangan terdekat yang mudah dihitung, hitung dengan bilangan bulat itu, lalu pilih opsi yang selisihnya paling kecil.'


def opsi_terdekat(v, R, rng):
    """Cari langkah s dan lima opsi menaik sehingga v dan R sama-sama paling dekat ke opsi r."""
    for s in sorted({a * 10 ** k for k in range(0, 7) for a in (1, 2, 5, 25 // 10 or 1)} | {25, 250, 2500, 25000}):
        r = round(v / s) * s
        if r <= 0 or abs(v - r) >= s / 2 * 0.8 or abs(R - r) >= s / 2 * 0.8 or s < max(1, abs(R - v) * 2):
            continue
        k = rng.randint(0, 4)
        mulai = r - k * s
        if mulai <= 0:
            continue
        return s, r, [mulai + i * s for i in range(5)]
    return None


def taksiran(n, rng):
    while True:
        tipe = n % 5
        if tipe == 0:  # kuadrat
            c = rng.choice([100, 200, 300, 400, 500, 600]) + rng.choice([0, 0, 50])
            d = rng.randint(1, 6); N = c - d if rng.random() < .5 else c + d
            teks = f'Nilai yang paling mendekati hasil dari ${N}^2$ adalah ...'
            v, R = N * N, c * c
            langkah = f'Bulatkan ${N}\\approx{c}$. Maka ${c}^2={titik(R)}$.'
            konsep = KONSEP14 + ' Untuk kuadrat, bulatkan bilangan lalu kuadratkan.'
        elif tipe == 1:  # jumlah-selisih
            a, b, c2 = [rng.choice([1000, 2000, 3000, 4000, 5000, 6000, 7000]) for _ in range(3)]
            da, db, dc = [rng.randint(-60, 60) for _ in range(3)]
            A, B, C = a + da, b + db, c2 + dc
            teks = f'Nilai yang paling mendekati hasil dari ${titik(A)} + {titik(B)} - {titik(C)}$ adalah ...'
            v, R = A + B - C, a + b - c2
            langkah = f'Bulatkan ${titik(A)}\\approx{titik(a)}$, ${titik(B)}\\approx{titik(b)}$, dan ${titik(C)}\\approx{titik(c2)}$. Maka ${titik(a)}+{titik(b)}-{titik(c2)}={titik(R)}$.'
            konsep = KONSEP14
        elif tipe == 2:  # perkalian
            a, b = rng.choice([20, 30, 40, 50, 60, 70, 80]), rng.choice([10, 20, 30, 40, 50])
            A, B = a + rng.choice([-2, -1, 1, 2]), b + rng.choice([-2, -1, 1, 2])
            teks = f'Nilai yang paling mendekati hasil dari ${A} \\times {B}$ adalah ...'
            v, R = A * B, a * b
            langkah = f'Bulatkan ${A}\\approx{a}$ dan ${B}\\approx{b}$. Maka ${a}\\times{b}={titik(R)}$.'
            konsep = KONSEP14
        elif tipe == 3:  # pembagian
            m = rng.choice([20, 30, 40, 50, 60]); q = rng.choice([100, 150, 200, 250, 300, 400])
            M = m + rng.choice([-1, 1, 2]); Nn = m * q + rng.randint(-90, 90)
            teks = f'Nilai yang paling mendekati hasil dari ${titik(Nn)} : {M}$ adalah ...'
            v, R = Nn / M, q
            langkah = f'Bulatkan ${titik(Nn)}\\approx{titik(m * q)}$ dan ${M}\\approx{m}$. Maka ${titik(m * q)}:{m}={titik(q)}$.'
            konsep = KONSEP14
        else:  # persen
            p = rng.choice([10, 20, 25, 40, 50, 60, 75]); base = rng.choice([800, 1200, 1600, 2000, 2400, 3200, 4000])
            P = p + rng.choice([-1, 1]); Nn = base + rng.randint(-40, 40)
            teks = f'Nilai yang paling mendekati hasil dari ${P}\\%$ dari ${titik(Nn)}$ adalah ...'
            v, R = P * Nn / 100, p * base / 100
            langkah = f'Bulatkan ${P}\\%\\approx{p}\\%$ dan ${titik(Nn)}\\approx{titik(base)}$. Maka ${p}\\%\\times{titik(base)}={titik(R)}$.'
            konsep = KONSEP14
        got = opsi_terdekat(v, R, rng)
        if got:
            s, r, ops = got
            return teks, ops, r, v, R, langkah, konsep
        n += 1


def bangun14(sid, n):
    rng = random.Random(f'tiu14-baru-{n}')
    teks, ops, r, v, R, langkah, konsep = taksiran(n, rng)
    kunci = H[ops.index(r)]
    body = teks + '\n\n' + '\n'.join(f'{H[i]}. {titik(o)}' for i, o in enumerate(ops))
    bahas = (f'Konsep: {konsep}\n\nPembahasan:\n\n- {langkah}\n- Nilai {titik(R)} paling dekat dengan pilihan {titik(r)} '
             f'(hasil sebenarnya sekitar {titik(round(v))}).\n\nJawaban: {kunci}. {titik(r)}')
    return {'id': sid, 'teks': body, 'bahas': bahas, 'kunci': kunci}


# ---------- tiu06: sewa dua paket ----------
KONTEKS06 = [
    ('Penyedia layanan menawarkan dua paket sewa genset', 'genset', 'hari', 'Paket Ringan', 'Paket Berkala', 8000, 2000, 16000),
    ('Sebuah toko menawarkan dua paket sewa kamera dokumentasi', 'kamera', 'hari', 'Paket Harian', 'Paket Langganan', 12000, 4000, 20000),
    ('Perusahaan jasa menawarkan dua paket sewa mesin cetak', 'mesin cetak', 'hari', 'Paket Lepas', 'Paket Bulanan', 15000, 5000, 35000),
    ('Pengelola gedung menawarkan dua paket sewa aula pertemuan', 'aula', 'jam', 'Paket Per Jam', 'Paket Tetap', 40000, 25000, 90000),
    ('Penyedia ruang kerja bersama menawarkan dua paket sewa meja', 'meja kerja', 'hari', 'Paket Santai', 'Paket Rutin', 30000, 18000, 60000),
    ('Bengkel alat berat menawarkan dua paket sewa pemadat tanah', 'pemadat tanah', 'hari', 'Paket Biasa', 'Paket Proyek', 50000, 30000, 100000),
    ('Perusahaan multimedia menawarkan dua paket sewa studio rekaman', 'studio rekaman', 'jam', 'Paket Sesekali', 'Paket Produksi', 70000, 45000, 150000),
    ('Penyedia peralatan lapangan menawarkan dua paket sewa tenda', 'tenda', 'hari', 'Paket Singkat', 'Paket Panjang', 35000, 20000, 75000),
    ('Koperasi menawarkan dua paket sewa traktor tangan', 'traktor tangan', 'hari', 'Paket Ekonomis', 'Paket Musiman', 45000, 25000, 80000),
]


def bangun06(sid, n, idx):
    rng = random.Random(f'tiu06-baru-{n}')
    awal, alat, sat, p1, p2, t1, t2, a2 = KONTEKS06[idx]
    t1 += 1000 * rng.randint(0, 3); a2 += 5000 * rng.randint(0, 2)
    u = (a2) / (t1 - t2)              # batas: a2 + t2*u < t1*u
    ans = math.floor(u) + 1
    mulai = max(1, ans - rng.randint(0, 4))
    ops = [mulai + i for i in range(5)]
    teks = (f'{awal} dengan biaya tetap per bulan ditambah biaya per {sat} seperti pada tabel berikut.\n\n'
            f'| Paket | Biaya tetap | Biaya per {sat} |\n|:-:|:-:|:-:|\n| {p1} | Rp0 | {rp(t1)} |\n| {p2} | {rp(a2)} | {rp(t2)} |\n\n'
            f'Pemakaian minimum (dalam {sat}, bilangan bulat) per bulan agar {p2} lebih hemat daripada {p1} adalah ...\n\n'
            + '\n'.join(f'{H[i]}. {o}' for i, o in enumerate(ops)))
    kunci = H[ops.index(ans)]
    bahas = (f'Konsep: Optimasi biaya: hitung biaya total semua alternatif secara lengkap (termasuk biaya tetap, syarat minimal, dan kemungkinan membeli melebihi kebutuhan), lalu pilih yang termurah.\n\n'
             f'Pembahasan:\n1. {p2} lebih hemat bila {rp(a2)} + {rp(t2)} x u < {rp(t1)} x u.\n'
             f'2. {rp(a2)} < ({rp(t1)} - {rp(t2)}) x u = {rp(t1 - t2)} x u, sehingga u > {a2 / (t1 - t2):.4f}.\n'
             f'3. Bilangan bulat terkecil yang memenuhi adalah {ans}.\n'
             f'Jebakan: nilai {ans - 1} muncul bila membulatkan ke bawah, padahal pada nilai itu biayanya belum lebih hemat.\n\n'
             f'Jawaban: {kunci}. {ans}')
    return {'id': sid, 'teks': teks, 'bahas': bahas, 'kunci': kunci}


# ---------- tiu10: argumen ----------
KONSEP10 = 'Penalaran argumen (asumsi): asumsi adalah syarat tak tertulis yang harus benar agar alasan dapat mengarah ke kesimpulan.'
ARG = {
36: ('Dinas perikanan membagikan alat tangkap ramah lingkungan secara gratis kepada nelayan kecil, dengan keyakinan bahwa hasil tangkapan nelayan akan bertahan stabil dalam jangka panjang.',
     ['Semua nelayan kecil di daerah itu mau menerima alat tangkap tersebut.', 'Alat tangkap sejenis belum pernah dibagikan di daerah lain.', 'Alat tangkap yang ramah lingkungan membantu stok ikan tetap lestari sehingga hasil tangkapan terjaga.', 'Nelayan besar akan berhenti menangkap ikan di perairan tersebut.', 'Harga ikan di pasar akan tetap sama dalam waktu lama.'], 'C',
     'Agar hasil tangkapan stabil, alat tangkap itu harus menjaga kelestarian stok ikan. Pilihan lain tidak menghubungkan alat tangkap dengan kestabilan hasil.'),
26: ('Sebuah kelurahan mewajibkan setiap rumah memilah sampah rumah tangga, dengan alasan bahwa volume sampah yang dikirim ke tempat pembuangan akhir akan berkurang.',
     ['Warga yang tidak memilah sampah akan dikenai denda yang besar.', 'Sampah yang sudah terpilah dapat diolah atau didaur ulang sehingga tidak semuanya dibuang.', 'Tempat pembuangan akhir di kelurahan itu sudah penuh.', 'Petugas kebersihan akan bekerja lebih lama setiap harinya.', 'Semua jenis sampah rumah tangga dapat didaur ulang.'], 'B',
     'Volume sampah akhir berkurang hanya bila sampah terpilah benar-benar diolah. Pilihan lain tidak menghubungkan pemilahan dengan pengurangan volume.'),
22: ('Rektor sebuah universitas menyatakan bahwa mewajibkan mahasiswa baru mengikuti program mentoring akan menurunkan angka putus kuliah pada tahun pertama.',
     ['Mahasiswa baru di universitas itu belum pernah mengikuti kegiatan serupa.', 'Pendampingan melalui mentoring membantu mahasiswa mengatasi kesulitan yang menyebabkan putus kuliah.', 'Semua mahasiswa yang putus kuliah berasal dari luar kota.', 'Biaya kuliah di universitas itu akan diturunkan tahun depan.', 'Jumlah dosen akan ditambah dua kali lipat.'], 'B',
     'Penurunan putus kuliah mensyaratkan bahwa mentoring menjawab penyebab putus kuliah. Pilihan lain tidak menyentuh hubungan itu.'),
49: ('Seorang pelatih renang berpendapat bahwa menambah sesi latihan teknik napas menjelang kejuaraan akan memperbaiki catatan waktu atletnya.',
     ['Atlet lain dari klub berbeda tidak berlatih teknik napas.', 'Teknik napas yang lebih baik membuat atlet berenang lebih efisien sehingga waktunya lebih cepat.', 'Kejuaraan akan diadakan di kolam yang lebih panjang.', 'Sesi latihan lain akan dikurangi seluruhnya.', 'Semua atlet di klub itu memiliki tinggi badan yang sama.'], 'B',
     'Catatan waktu membaik bila teknik napas memang menambah efisiensi berenang. Pilihan lain tidak menghubungkan latihan dengan catatan waktu.'),
31: ('Kepala puskesmas memutuskan membuka layanan pendaftaran daring untuk mengurangi antrean pasien pada pagi hari.',
     ['Sebagian besar pasien mau dan mampu memakai pendaftaran daring.', 'Puskesmas lain sudah lebih dahulu menutup layanan pendaftaran langsung.', 'Jumlah dokter di puskesmas itu akan ditambah.', 'Pasien yang datang pada pagi hari akan dikenai biaya tambahan.', 'Antrean pada siang hari tidak akan berubah.'], 'A',
     'Antrean berkurang hanya bila cukup banyak pasien benar-benar memakai pendaftaran daring. Pilihan lain tidak menjadi syarat penurunan antrean.'),
47: ('Sebuah perpustakaan kota memperpanjang jam buka hingga pukul sembilan malam, dengan keyakinan bahwa jumlah pengunjung dari kalangan pekerja akan meningkat.',
     ['Para pekerja baru dapat berkunjung setelah jam kerja mereka berakhir.', 'Perpustakaan lain tutup lebih awal pada hari yang sama.', 'Koleksi buku perpustakaan akan ditambah dua kali lipat.', 'Pengunjung pelajar akan berkurang pada sore hari.', 'Biaya listrik perpustakaan tidak akan bertambah.'], 'A',
     'Pekerja baru akan datang bila waktu luang mereka bertepatan dengan jam buka tambahan. Pilihan lain tidak menjelaskan pertambahan pengunjung pekerja.'),
45: ('Pengelola pasar tradisional memasang tempat cuci tangan di setiap pintu masuk, dengan alasan bahwa risiko penularan penyakit di pasar akan menurun.',
     ['Pembeli dan pedagang memanfaatkan tempat cuci tangan sebelum dan sesudah beraktivitas.', 'Pasar tradisional lain sudah memiliki fasilitas yang sama sejak lama.', 'Jumlah pengunjung pasar akan berlipat dalam waktu dekat.', 'Pedagang akan diwajibkan mengenakan seragam khusus.', 'Harga barang di pasar akan turun mulai bulan depan.'], 'A',
     'Penurunan risiko penularan bergantung pada pemakaian tempat cuci tangan oleh orang-orang di pasar. Pilihan lain tidak berkaitan dengan risiko tersebut.'),
46: ('Sebuah sekolah menengah memberlakukan kewajiban membawa botol minum sendiri, dengan alasan bahwa sampah botol plastik di sekolah akan berkurang.',
     ['Siswa membeli minuman dalam kemasan plastik lebih jarang bila membawa botol sendiri.', 'Kantin sekolah akan menutup penjualan minuman selamanya.', 'Siswa di sekolah lain tidak membawa botol minum.', 'Harga botol minum pribadi cenderung lebih mahal dari botol kemasan.', 'Sampah jenis lain di sekolah akan meningkat.'], 'A',
     'Sampah botol berkurang bila siswa benar-benar mengurangi pembelian minuman kemasan. Pilihan lain tidak menghubungkan kebijakan dengan pengurangan sampah.'),
27: ('Dinas pariwisata menyatakan bahwa pemberian diskon tiket masuk pada hari kerja akan meningkatkan jumlah wisatawan lokal ke taman wisata.',
     ['Hari libur nasional akan dipindahkan ke hari kerja.', 'Sebagian wisatawan lokal memiliki waktu berkunjung pada hari kerja dan tertarik pada harga lebih murah.', 'Wisatawan asing akan berhenti berkunjung ke taman wisata.', 'Tiket masuk pada akhir pekan akan dinaikkan dua kali lipat.', 'Taman wisata akan menambah wahana baru tahun depan.'], 'B',
     'Peningkatan wisatawan membutuhkan adanya orang yang bisa datang pada hari kerja dan terpengaruh diskon. Pilihan lain tidak menjadi syarat logis.'),
48: ('Kepala sekolah mengusulkan agar jam pelajaran pertama dimulai pukul 08.00, bukan 07.00, karena yakin kemampuan siswa menyerap pelajaran akan meningkat.',
     ['Siswa yang cukup tidur lebih mampu memusatkan perhatian pada pelajaran.', 'Sekolah lain sudah memulai pelajaran lebih pagi.', 'Orang tua siswa lebih menyukai jadwal masuk pukul tujuh.', 'Jumlah jam pelajaran per hari akan ditambah.', 'Guru dapat mengajar lebih banyak mata pelajaran.'], 'A',
     'Kemampuan menyerap pelajaran meningkat bila siswa memperoleh tidur cukup. Pilihan lain tidak menghubungkan jam masuk dengan penyerapan pelajaran.'),
50: ('Seorang kepala desa memutuskan membangun lampu penerangan jalan bertenaga surya, dengan keyakinan bahwa angka kecelakaan malam hari di desanya akan menurun.',
     ['Jalan yang lebih terang membuat pengendara dan pejalan kaki lebih mudah melihat satu sama lain pada malam hari.', 'Lampu bertenaga surya lebih murah daripada lampu listrik biasa.', 'Desa tetangga tidak memiliki lampu jalan sama sekali.', 'Jumlah kendaraan yang melintas malam hari akan berlipat.', 'Warga desa akan lebih sering keluar rumah pada malam hari.'], 'A',
     'Penurunan kecelakaan hanya mungkin bila penerangan memperbaiki keterlihatan di jalan. Pilihan lain tidak menjadi dasar penurunan kecelakaan.'),
}


def bangun10(n):
    stem, ops, kunci, bahas = ARG[n]
    rng = random.Random(f'tiu10-baru-{n}')
    benar = ops[H.index(kunci)]
    lain = [o for o in ops if o != benar]
    rng.shuffle(lain)
    pos = rng.randrange(5)
    final = lain[:pos] + [benar] + lain[pos:]
    k = H[pos]
    teks = f'{stem}\n\nAsumsi manakah yang PALING MENDASARI keyakinan tersebut?\n\n' + '\n'.join(f'{H[i]}. {o}' for i, o in enumerate(final))
    return {'id': f'tiu10-{n}', 'teks': teks, 'bahas': f'Konsep: {KONSEP10}\n\nPembahasan: {bahas}\n\nJawaban: {k}. {benar}', 'kunci': k}


TIU14 = [2, 4, 11, 14, 21, 31, 32, 37, 44, 45, 57, 58, 59, 62, 65, 70, 73, 78, 85, 88, 93, 95, 98]
TIU06 = [103, 105, 32, 101, 104, 77, 22, 75, 76]


def main():
    bank = json.load(open(BANK, encoding='utf-8'))
    ganti = {f'tiu14-{n}': bangun14(f'tiu14-{n}', n) for n in TIU14}
    ganti.update({f'tiu06-{n}': bangun06(f'tiu06-{n}', n, i) for i, n in enumerate(TIU06)})
    ganti.update({f'tiu10-{n}': bangun10(n) for n in ARG})
    cnt = 0
    for m in bank['TIU']:
        for i, s in enumerate(m['soal']):
            if s['id'] in ganti:
                m['soal'][i] = ganti[s['id']]; cnt += 1
    assert cnt == len(ganti), (cnt, len(ganti))
    json.dump(bank, open(BANK, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('TIU diganti', cnt)


if __name__ == '__main__':
    main()
