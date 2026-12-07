ACAK = True


def k(kalimat, kata, benar, salah, alasan, mengapa):
    return (f'{kalimat}\n\nMakna kata "{kata}" pada kalimat tersebut adalah ...', benar, salah, 'A',
            f'Makna {kata}: {benar}.', alasan, mengapa)


SOAL = {
11: k('Sebelum musim kemarau, dinas pertanian menyiapkan embung dan sumur resapan sebagai bagian dari adaptasi petani terhadap perubahan iklim.', 'adaptasi',
      'penyesuaian diri terhadap keadaan yang berubah',
      ['penolakan terhadap perubahan yang terjadi', 'penambahan jumlah lahan yang digarap', 'peniruan cara kerja petani di daerah lain', 'pembagian hasil panen secara merata'],
      'Embung dan sumur resapan dibuat agar petani dapat menyesuaikan diri dengan kemarau yang berubah.', 'Penolakan, penambahan lahan, peniruan, dan pembagian hasil tidak sesuai konteks menyesuaikan diri.'),
14: k('Meski anggaran dipangkas, panitia tetap menunjukkan kapabilitas menyelenggarakan lomba karena sudah terbiasa mengelola acara besar.', 'kapabilitas',
      'kemampuan atau kecakapan untuk melakukan sesuatu',
      ['kemauan kuat untuk memperoleh penghargaan', 'kewenangan untuk menetapkan anggaran', 'kesediaan menerima kritik dari peserta', 'kebiasaan menghemat biaya kegiatan'],
      'Kalimat menekankan panitia mampu menyelenggarakan lomba walau anggaran dikurangi.', 'Kemauan, kewenangan, kesediaan menerima kritik, dan kebiasaan hemat bukan makna kapabilitas.'),
15: k('Tim penyusun naskah menyunting kalimat "para hadirin sekalian" karena dianggap pleonastis dan tidak sesuai kaidah bahasa baku.', 'pleonastis',
      'menggunakan kata yang berlebihan untuk makna yang sudah terkandung',
      ['menggunakan kata asing yang sulit dipahami', 'menggunakan kata yang artinya berlawanan', 'menggunakan kata yang terlalu singkat', 'menggunakan kata dengan arti ganda'],
      '"Para" dan "sekalian" sama-sama menunjukkan jamak, sehingga salah satunya berlebihan.', 'Kata asing, antonim, singkat, atau ambigu tidak menggambarkan pengulangan makna.'),
16: k('Kerja sama lintas dinas dalam penanganan banjir itu menghasilkan koordinasi yang efektif dan dampak yang jauh lebih besar bagi warga terdampak.', 'koordinasi',
      'pengaturan kegiatan antarpihak agar selaras',
      ['pemberian hukuman bagi pihak yang lalai', 'pengumpulan dana dari berbagai instansi', 'pemindahan wewenang dari pusat ke daerah', 'pemeriksaan laporan keuangan secara berkala'],
      'Kalimat berbicara tentang kegiatan antardinas yang diselaraskan.', 'Hukuman, pengumpulan dana, pemindahan wewenang, dan pemeriksaan laporan bukan arti koordinasi.'),
17: k('Kenaikan cukai dinilai kontraproduktif oleh peneliti karena justru memicu peredaran produk ilegal dan menurunkan penerimaan negara.', 'kontraproduktif',
      'menghasilkan akibat yang bertentangan dengan tujuan',
      ['memberi manfaat bagi seluruh lapisan masyarakat', 'sesuai dengan rencana pemerintah sebelumnya', 'tidak berpengaruh sama sekali terhadap penerimaan', 'mendorong tumbuhnya produksi dalam negeri'],
      'Tujuan menaikkan cukai adalah menambah penerimaan, tetapi hasilnya malah menurun.', 'Pilihan lain menggambarkan akibat yang menguntungkan atau tidak berakibat sama sekali.'),
18: k('Pemeriksaan kesehatan berkala diadakan sebagai langkah promotif agar warga lebih sadar menjaga pola hidup sehat.', 'promotif',
      'bersifat meningkatkan dan mengembangkan kesehatan',
      ['bersifat menyembuhkan penyakit yang sudah ada', 'bersifat memulihkan fungsi yang rusak', 'bersifat memaksakan aturan kepada warga', 'bersifat menghentikan kegiatan berisiko'],
      'Kegiatan itu bertujuan menumbuhkan kesadaran hidup sehat sebelum sakit.', 'Menyembuhkan itu kuratif, memulihkan itu rehabilitatif, dan memaksa atau menghentikan bukan arti promotif.'),
19: k('Pengamat menilai pernyataan pejabat itu provokatif sehingga justru memanaskan suasana menjelang pemilihan kepala daerah.', 'provokatif',
      'bersifat memancing atau membangkitkan reaksi emosi',
      ['bersifat menenangkan banyak pihak', 'bersifat menjelaskan secara rinci', 'bersifat menolak secara halus', 'bersifat menawarkan solusi damai'],
      'Pernyataan yang memanaskan suasana berarti memancing emosi.', 'Menenangkan, menjelaskan, menolak halus, dan menawarkan solusi bertentangan dengan akibat memanaskan suasana.'),
20: k('Banyak daerah aliran sungai mengalami sedimentasi akibat erosi dari lahan gundul di hulu sehingga alur sungai menjadi dangkal.', 'sedimentasi',
      'proses pengendapan material di dasar perairan',
      ['proses penjernihan air sungai secara alami', 'proses penguapan air dari permukaan sungai', 'proses pembuatan tanggul di tepi sungai', 'proses pengerukan lumpur dari dasar sungai'],
      'Erosi membawa tanah yang mengendap di dasar sungai dan membuat sungai dangkal.', 'Penjernihan, penguapan, pembuatan tanggul, dan pengerukan bukan pengendapan material.'),
}
