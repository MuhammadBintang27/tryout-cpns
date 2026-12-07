"""Buat materi TWK soal teks (tanpa gambar) lalu sisipkan ke backend/data/bank.json.

Jalankan dari d:/CPNS (setelah tools/extract.py, karena extract menulis ulang bank.json):
    python tools/twk_baru.py
Soal ditulis sendiri (bukan salinan PDF). Tiap soal: (teks, jawaban benar, 4 pilihan salah, huruf kunci, konsep, alasan, mengapa lainnya salah).
Jawaban benar diletakkan di huruf kunci; pilihan salah mengisi sisanya sesuai urutan. Materi baru ditambah di belakang MATERI.
Materi "(Part 2)" memakai rangkuman materi dasarnya (twk05 untuk Pilar Negara).
"""
import json, os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANK = os.path.join(ROOT, 'backend', 'data', 'bank.json')

PILAR = [
    ('Lambang sila ketiga Pancasila adalah ...', 'Pohon beringin', ['Bintang', 'Rantai', 'Kepala banteng', 'Padi dan kapas'], 'C',
     'Setiap sila Pancasila punya lambang pada perisai Garuda.',
     'Sila ketiga (Persatuan Indonesia) dilambangkan pohon beringin yang menaungi dan mempersatukan.',
     'Bintang untuk sila 1, rantai untuk sila 2, kepala banteng untuk sila 4, padi dan kapas untuk sila 5.'),
    ('Ketua Badan Penyelidik Usaha-usaha Persiapan Kemerdekaan Indonesia (BPUPKI) adalah ...', 'dr. Radjiman Wedyodiningrat', ['Ir. Soekarno', 'Drs. Moh. Hatta', 'Prof. Soepomo', 'Moh. Yamin'], 'E',
     'BPUPKI dibentuk 29 April 1945 untuk menyelidiki persiapan kemerdekaan.',
     'Ketua BPUPKI adalah dr. Radjiman Wedyodiningrat.',
     'Soekarno dan Hatta memimpin PPKI (ketua dan wakil). Soepomo dan Yamin adalah anggota yang menyampaikan usul dasar negara.'),
    ('Nama "Pancasila" untuk dasar negara pertama kali diusulkan dalam pidato tanggal 1 Juni 1945 oleh ...', 'Ir. Soekarno', ['Moh. Yamin', 'Prof. Soepomo', 'Drs. Moh. Hatta', 'Ki Bagus Hadikusumo'], 'B',
     'Sidang I BPUPKI (29 Mei–1 Juni 1945) membahas dasar negara; tiga pembicara utamanya Yamin, Soepomo, Soekarno.',
     'Pada 1 Juni 1945 Soekarno mengusulkan lima dasar dan menamainya Pancasila. Karena itu 1 Juni diperingati sebagai Hari Lahir Pancasila.',
     'Yamin berpidato 29 Mei dan Soepomo 31 Mei. Hatta dan Ki Bagus bukan pengusul nama Pancasila pada pidato tersebut.'),
    ('Panitia Sembilan yang bertugas merumuskan dasar negara menghasilkan naskah yang dikenal sebagai ...', 'Piagam Jakarta', ['Teks Proklamasi', 'Dekrit Presiden', 'Surat Perintah Sebelas Maret', 'Konstitusi RIS'], 'A',
     'Panitia Sembilan dibentuk di antara dua sidang BPUPKI.',
     'Pada 22 Juni 1945 Panitia Sembilan menghasilkan Piagam Jakarta yang menjadi rancangan Pembukaan UUD 1945.',
     'Teks Proklamasi disusun 17 Agustus 1945, Dekrit Presiden 1959, Supersemar 1966, dan Konstitusi RIS 1949; semuanya bukan hasil Panitia Sembilan.'),
    ('UUD 1945 disahkan oleh Panitia Persiapan Kemerdekaan Indonesia (PPKI) pada tanggal ...', '18 Agustus 1945', ['1 Juni 1945', '22 Juni 1945', '17 Agustus 1945', '29 Agustus 1945'], 'D',
     'PPKI dibentuk 7 Agustus 1945 dan bersidang setelah proklamasi.',
     'Sehari setelah proklamasi, 18 Agustus 1945, PPKI mengesahkan UUD 1945 dan memilih Presiden serta Wakil Presiden.',
     '1 Juni adalah lahirnya Pancasila, 22 Juni Piagam Jakarta, 17 Agustus proklamasi, 29 Agustus pembentukan KNIP dan lembaga lain.'),
    ('Dalam rapat RT disepakati pembangunan pos ronda melalui musyawarah. Pak Anto semula tidak setuju, tetapi ia menerima dan ikut melaksanakan hasil keputusan. Sikap Pak Anto mencerminkan pengamalan sila ...', 'keempat', ['pertama', 'kedua', 'ketiga', 'kelima'], 'E',
     'Sila keempat menekankan musyawarah mufakat dan menghormati hasil keputusan bersama.',
     'Menerima dan melaksanakan hasil musyawarah meskipun berbeda pendapat adalah wujud sila keempat.',
     'Sila pertama soal ketuhanan, sila kedua kemanusiaan, sila ketiga persatuan, sila kelima keadilan sosial; tidak ada yang menjadi inti kasus ini.'),
    ('Dina menolong korban kecelakaan tanpa menanyakan suku, agama, maupun asalnya. Perbuatan Dina sesuai dengan sila ...', 'Kemanusiaan yang Adil dan Beradab', ['Ketuhanan Yang Maha Esa', 'Persatuan Indonesia', 'Kerakyatan yang Dipimpin oleh Hikmat Kebijaksanaan dalam Permusyawaratan/Perwakilan', 'Keadilan Sosial bagi Seluruh Rakyat Indonesia'], 'B',
     'Sila kedua memuat sikap saling mencintai sesama, tolong-menolong, dan tidak membeda-bedakan manusia.',
     'Menolong tanpa melihat latar belakang menunjukkan sikap kemanusiaan yang adil dan beradab.',
     'Kasus ini tidak membahas ibadah (sila 1), kepentingan bangsa (sila 3), musyawarah (sila 4), atau pembagian hak dan kewajiban (sila 5).'),
    ('Warga satu kompleks bergotong royong memperbaiki jalan tanpa melihat perbedaan agama dan suku, demi kepentingan bersama. Sikap ini merupakan pengamalan sila ...', 'Persatuan Indonesia', ['Ketuhanan Yang Maha Esa', 'Kemanusiaan yang Adil dan Beradab', 'Kerakyatan yang Dipimpin oleh Hikmat Kebijaksanaan dalam Permusyawaratan/Perwakilan', 'Keadilan Sosial bagi Seluruh Rakyat Indonesia'], 'D',
     'Sila ketiga menempatkan persatuan dan kepentingan bersama di atas kepentingan golongan.',
     'Gotong royong lintas agama dan suku demi kepentingan bersama adalah wujud persatuan.',
     'Kasus tidak berkaitan dengan peribadatan, pertolongan atas penderitaan seseorang, pengambilan keputusan bersama, atau pemerataan keadilan.'),
    ('Ani membagi hasil panen kebunnya secara adil kepada para pekerja sesuai jerih payah mereka dan tidak berlaku boros. Hal ini mencerminkan pengamalan sila ...', 'Keadilan Sosial bagi Seluruh Rakyat Indonesia', ['Ketuhanan Yang Maha Esa', 'Kemanusiaan yang Adil dan Beradab', 'Persatuan Indonesia', 'Kerakyatan yang Dipimpin oleh Hikmat Kebijaksanaan dalam Permusyawaratan/Perwakilan'], 'A',
     'Sila kelima memuat sikap adil, menghargai hak orang lain, hemat, dan suka bekerja keras.',
     'Pembagian hasil secara adil dan tidak boros adalah wujud keadilan sosial.',
     'Sila lain berfokus pada ketuhanan, kemanusiaan, persatuan, dan musyawarah, bukan pembagian hak secara adil.'),
    ('Warga di sebuah desa membiarkan tetangganya yang berbeda agama beribadah dengan tenang dan tidak memaksakan keyakinan. Sikap ini sejalan dengan sila ...', 'Ketuhanan Yang Maha Esa', ['Kemanusiaan yang Adil dan Beradab', 'Persatuan Indonesia', 'Kerakyatan yang Dipimpin oleh Hikmat Kebijaksanaan dalam Permusyawaratan/Perwakilan', 'Keadilan Sosial bagi Seluruh Rakyat Indonesia'], 'C',
     'Sila pertama memuat sikap saling menghormati kebebasan beribadah dan tidak memaksakan agama.',
     'Membiarkan orang lain beribadah menurut keyakinannya adalah inti sila pertama.',
     'Sila lain berhubungan dengan kemanusiaan, persatuan, musyawarah, dan keadilan sosial, bukan kebebasan beribadah.'),
    ('Semboyan "Bhinneka Tunggal Ika" diambil dari kitab Sutasoma karangan ...', 'Mpu Tantular', ['Mpu Prapanca', 'Mpu Kanwa', 'Mpu Sindok', 'Mpu Gandring'], 'E',
     'Bhinneka Tunggal Ika berarti "berbeda-beda tetapi tetap satu".',
     'Kakawin Sutasoma ditulis Mpu Tantular pada masa Majapahit.',
     'Mpu Prapanca menulis Negarakertagama, Mpu Kanwa menulis Arjunawiwaha, Mpu Sindok adalah raja Mataram Kuno, Mpu Gandring adalah pembuat keris dalam kisah Ken Arok.'),
    ('Pencantuman semboyan Bhinneka Tunggal Ika sebagai bagian dari lambang negara diatur dalam UUD 1945 Pasal ...', '36A', ['25A', '29', '33', '36B'], 'A',
     'Pasal 36A hasil perubahan kedua UUD 1945.',
     'Pasal 36A berbunyi bahwa lambang negara ialah Garuda Pancasila dengan semboyan Bhinneka Tunggal Ika.',
     'Pasal 25A mengatur wilayah negara, Pasal 29 agama, Pasal 33 perekonomian, dan Pasal 36B lagu kebangsaan.'),
    ('Menurut Pasal 1 ayat (1) UUD 1945, bentuk negara Indonesia adalah ...', 'negara kesatuan berbentuk republik', ['negara serikat berbentuk republik', 'negara kesatuan berbentuk kerajaan', 'negara federal berbentuk republik', 'persemakmuran'], 'D',
     'Pasal 1 ayat (1) menegaskan bentuk negara dan bentuk pemerintahan.',
     'Bunyi pasalnya: "Negara Indonesia ialah Negara Kesatuan yang berbentuk Republik".',
     'Serikat dan federal adalah bentuk negara yang berbeda (Indonesia pernah memakainya pada masa RIS), kerajaan dan persemakmuran tidak dianut.'),
    ('Setelah perubahan UUD 1945, kedaulatan berada di tangan rakyat dan dilaksanakan menurut ...', 'Undang-Undang Dasar', ['Majelis Permusyawaratan Rakyat', 'Presiden', 'Dewan Perwakilan Rakyat', 'Mahkamah Konstitusi'], 'B',
     'Pasal 1 ayat (2) diubah pada perubahan ketiga.',
     'Rumusan sekarang: "Kedaulatan berada di tangan rakyat dan dilaksanakan menurut Undang-Undang Dasar".',
     'Sebelum perubahan, kedaulatan dilaksanakan sepenuhnya oleh MPR; kini bukan lagi lembaga tertentu yang memegang kedaulatan itu.'),
    ('Pasal 1 ayat (3) UUD 1945 menegaskan bahwa Indonesia adalah negara ...', 'hukum', ['kekuasaan', 'agama', 'kerajaan', 'federal'], 'C',
     'Ayat ini ditambahkan pada perubahan ketiga UUD 1945.',
     'Rumusannya: "Negara Indonesia adalah negara hukum".',
     'Indonesia bukan negara kekuasaan (machtsstaat), bukan negara agama, bukan kerajaan, dan bukan federal.'),
    ('UUD 1945 telah diubah (diamandemen) sebanyak ...', 'empat kali pada tahun 1999–2002', ['dua kali pada tahun 1999–2000', 'tiga kali pada tahun 1999–2001', 'lima kali pada tahun 1998–2003', 'empat kali pada tahun 1945–1949'], 'D',
     'Amandemen dilakukan pada masa reformasi.',
     'Perubahan pertama 1999, kedua 2000, ketiga 2001, dan keempat 2002.',
     'Jumlah dan rentang tahun pada pilihan lain tidak sesuai sejarah; tahun 1945–1949 adalah masa awal kemerdekaan.'),
    ('Lembaga yang berwenang mengubah dan menetapkan UUD adalah ...', 'Majelis Permusyawaratan Rakyat', ['Dewan Perwakilan Rakyat', 'Presiden', 'Mahkamah Konstitusi', 'Dewan Perwakilan Daerah'], 'B',
     'Pasal 3 ayat (1) dan Pasal 37 UUD 1945 mengatur kewenangan ini.',
     'MPR berwenang mengubah dan menetapkan UUD.',
     'DPR membuat undang-undang, Presiden menjalankan pemerintahan, MK menguji undang-undang terhadap UUD, DPD mewakili daerah.'),
    ('Rumusan dasar negara Pancasila tercantum dalam Pembukaan UUD 1945 alinea ...', 'keempat', ['pertama', 'kedua', 'ketiga', 'kelima'], 'A',
     'Pembukaan UUD 1945 terdiri atas empat alinea.',
     'Alinea keempat memuat tujuan negara, susunan negara, dan dasar negara Pancasila.',
     'Alinea pertama tentang kemerdekaan hak segala bangsa, kedua tentang perjuangan, ketiga tentang rahmat Tuhan; alinea kelima tidak ada.'),
    ('Berikut yang bukan tujuan negara menurut alinea keempat Pembukaan UUD 1945 adalah ...', 'menjamin kemerdekaan tiap penduduk memeluk agamanya', ['melindungi segenap bangsa Indonesia', 'memajukan kesejahteraan umum', 'mencerdaskan kehidupan bangsa', 'ikut melaksanakan ketertiban dunia'], 'E',
     'Alinea keempat memuat empat tujuan negara.',
     'Jaminan kebebasan beragama diatur dalam Pasal 29 ayat (2), bukan dalam rumusan tujuan negara di alinea keempat.',
     'Keempat pilihan lainnya (melindungi, memajukan kesejahteraan, mencerdaskan, ikut ketertiban dunia) adalah tujuan negara yang tertulis.'),
    ('Hari Kesaktian Pancasila diperingati setiap tanggal ...', '1 Oktober', ['1 Juni', '17 Agustus', '18 Agustus', '28 Oktober'], 'C',
     'Dua tanggal penting Pancasila sering tertukar.',
     'Hari Kesaktian Pancasila diperingati 1 Oktober, terkait peristiwa G30S 1965.',
     '1 Juni Hari Lahir Pancasila, 17 Agustus proklamasi, 18 Agustus pengesahan UUD 1945, 28 Oktober Sumpah Pemuda.'),
    ('Wakil Ketua Panitia Persiapan Kemerdekaan Indonesia (PPKI) adalah ...', 'Drs. Moh. Hatta', ['Ir. Soekarno', 'dr. Radjiman Wedyodiningrat', 'Moh. Yamin', 'Achmad Soebardjo'], 'A',
     'PPKI dibentuk 7 Agustus 1945.',
     'Ketua PPKI Soekarno dan wakil ketuanya Moh. Hatta.',
     'Soekarno adalah ketuanya, Radjiman ketua BPUPKI, sedangkan Yamin dan Soebardjo bukan wakil ketua PPKI.'),
    # --- NKRI ---
    ('Bupati sebuah kabupaten kaya tambang mengancam memisahkan diri dari Indonesia jika bagi hasil tambang tidak dinaikkan. Menurut prinsip NKRI, pertimbangan yang paling tepat adalah ...',
     'tuntutan bagi hasil disalurkan melalui jalur konstitusional, seperti perundingan dengan pemerintah pusat, DPR/DPD, atau uji aturan ke Mahkamah Konstitusi, karena wilayah NKRI bersifat final',
     ['ancaman itu dapat dipertimbangkan karena daerah penghasil berhak menentukan nasibnya sendiri apabila merasa dirugikan', 'pemerintah pusat segera mengabulkan seluruh tuntutan agar daerah tidak benar-benar memisahkan diri', 'daerah lain diajak menekan pusat dengan ancaman serupa supaya posisi tawar bersama menguat', 'persoalan dibiarkan saja sebab bagi hasil adalah urusan internal perusahaan tambang'], 'A',
     'Indonesia adalah negara kesatuan; persatuan wilayah tidak dinegosiasikan, tetapi keadilan pembagian sumber daya diatur lewat undang-undang perimbangan keuangan.',
     'Ketidakpuasan boleh disampaikan, namun harus lewat mekanisme hukum dan konstitusi, bukan ancaman disintegrasi.',
     'Hak menentukan nasib sendiri tidak berlaku bagi bagian dari negara berdaulat; mengabulkan di bawah ancaman dan mengajak daerah lain menekan pusat merusak persatuan; urusan bagi hasil bukan urusan perusahaan semata.'),
    ('Sebuah kapal nelayan asing tertangkap menangkap ikan di perairan Zona Ekonomi Eksklusif Indonesia dekat pulau terluar. Tindakan yang paling sesuai dengan kedaulatan negara adalah ...',
     'aparat berwenang menegakkan hukum sesuai undang-undang nasional dan hukum laut internasional, disertai pengawasan berkelanjutan di perbatasan',
     ['membiarkannya saja karena laut luas dan sulit diawasi seluruhnya', 'menenggelamkan kapal tanpa proses hukum apa pun agar jera', 'menyerahkan penanganannya kepada nelayan setempat dengan cara masing-masing', 'meminta kapal itu pergi tanpa pemeriksaan agar tidak memicu hubungan buruk dengan negara asalnya'], 'B',
     'Pasal 25A UUD 1945 menyatakan Indonesia negara kepulauan dengan batas dan hak yang diatur undang-undang.',
     'Kedaulatan ditegakkan oleh aparat resmi lewat proses hukum yang sah, bukan pembiaran atau tindakan sewenang-wenang.',
     'Pembiaran melemahkan kedaulatan, tindakan tanpa proses hukum melanggar asas negara hukum, main hakim sendiri bukan wewenang warga, dan melepas tanpa pemeriksaan mengabaikan pelanggaran.'),
    ('Pemerintah kabupaten menetapkan peraturan daerah yang isinya bertentangan dengan undang-undang. Dalam negara kesatuan, hal yang paling tepat terjadi adalah ...',
     'peraturan daerah itu dapat dievaluasi, dibatalkan, atau diuji karena tidak boleh bertentangan dengan peraturan yang lebih tinggi',
     ['peraturan daerah itu tetap berlaku karena daerah memiliki otonomi seluas-luasnya', 'undang-undang dianggap tidak berlaku di daerah itu selama perda masih ada', 'masyarakat daerah memilih sendiri aturan mana yang akan mereka patuhi', 'pemerintah pusat membiarkannya sebagai bentuk penghormatan terhadap kekhasan daerah'], 'C',
     'Pasal 18 ayat (6) memberi daerah hak menetapkan perda, dengan syarat tidak bertentangan dengan peraturan yang lebih tinggi (hierarki peraturan perundang-undangan).',
     'Dalam negara kesatuan, kewenangan daerah berasal dari pusat dan tetap tunduk pada hierarki hukum nasional.',
     'Otonomi tidak berarti boleh melanggar undang-undang; undang-undang tidak gugur oleh perda; kepatuhan hukum tidak bersifat pilihan; kekhasan daerah tidak membenarkan pelanggaran hukum nasional.'),
    ('Seorang kepala desa menolak program vaksinasi nasional dengan alasan desanya memiliki otonomi sendiri. Tanggapan yang paling tepat adalah ...',
     'otonomi daerah dilaksanakan dalam kerangka NKRI, sehingga urusan pemerintahan yang menjadi kewenangan pusat atau program nasional tetap harus didukung',
     ['kepala desa benar karena otonomi berarti desa bebas menolak program apa pun dari pusat', 'kepala desa boleh menolak asalkan sebagian warga setuju dengan penolakan itu', 'program nasional sebaiknya dihentikan di seluruh daerah agar tidak menimbulkan perbedaan', 'persoalan itu hanya dapat diselesaikan dengan memecat seluruh perangkat desa'], 'D',
     'Pasal 18 ayat (2) memberi otonomi seluas-luasnya kecuali urusan yang oleh undang-undang ditentukan sebagai urusan pemerintah pusat.',
     'Otonomi adalah pembagian kewenangan, bukan pemisahan; kebijakan nasional tetap mengikat daerah.',
     'Otonomi tidak membebaskan dari kewajiban nasional, dukungan sebagian warga tidak mengubah kewenangan, menghentikan program nasional merugikan banyak pihak, dan pemecatan massal tidak proporsional.'),
    ('Daerah Istimewa Yogyakarta dan Aceh memiliki kekhususan tertentu, tetapi tetap bagian dari NKRI. Landasan konstitusional hal tersebut adalah ...',
     'Pasal 18B ayat (1) UUD 1945 yang mengakui dan menghormati satuan pemerintahan daerah bersifat khusus atau istimewa',
     ['Pasal 1 ayat (3) UUD 1945 yang menyatakan Indonesia negara hukum', 'Pasal 29 ayat (1) UUD 1945 yang mengatur negara berdasar Ketuhanan Yang Maha Esa', 'Pasal 33 ayat (3) UUD 1945 yang mengatur penguasaan bumi, air, dan kekayaan alam', 'Pasal 36A UUD 1945 yang mengatur lambang negara'], 'E',
     'Pasal 18B ayat (1) mengakui kekhususan dan keistimewaan daerah dengan tetap dalam bingkai negara kesatuan.',
     'Kekhususan diatur undang-undang sehingga tetap berada dalam NKRI.',
     'Pasal-pasal lain mengatur hal berbeda: negara hukum, dasar ketuhanan, sumber daya alam, dan lambang negara.'),
    ('Warga pulau terpencil merasa dianaktirikan karena listrik, jalan, dan sekolah di daerahnya tertinggal jauh. Langkah pemerintah yang paling sesuai dengan semangat NKRI adalah ...',
     'mempercepat pemerataan pembangunan dan layanan dasar di daerah tertinggal, terdepan, dan terluar agar seluruh warga merasakan manfaat kemerdekaan',
     ['memusatkan pembangunan di kota besar karena hasilnya lebih cepat terlihat', 'meminta warga pindah ke kota agar tidak perlu membangun fasilitas di pulau', 'menunggu pemerintah daerah sepenuhnya membiayai sendiri pembangunan itu', 'menunda pembangunan sampai wilayah itu menunjukkan hasil ekonomi yang besar'], 'B',
     'Persatuan wilayah menuntut keadilan; daerah tertinggal tidak boleh dibiarkan terpinggirkan.',
     'Pemerataan pembangunan memperkuat rasa memiliki terhadap NKRI dan mewujudkan keadilan sosial.',
     'Memusatkan pembangunan di kota besar memperlebar kesenjangan, memindahkan warga bukan solusi layanan, dan menunggu daerah membiayai sendiri atau menunda pembangunan mengabaikan tanggung jawab negara.'),
    ('Dalam debat kelas, seorang siswa mengusulkan agar bentuk negara diubah menjadi federal melalui amandemen UUD 1945. Tanggapan yang paling tepat adalah ...',
     'usulan itu tidak dapat dilakukan lewat amandemen karena Pasal 37 ayat (5) menyatakan bentuk Negara Kesatuan tidak dapat diubah',
     ['usulan itu dapat diterima selama disetujui mayoritas anggota MPR', 'usulan itu sah apabila didukung oleh sebagian besar kepala daerah', 'usulan itu dapat diputuskan melalui peraturan daerah di tiap provinsi', 'usulan itu tidak masalah sebab bentuk negara sering berubah mengikuti kebutuhan zaman'], 'C',
     'Pasal 37 ayat (5): khusus mengenai bentuk Negara Kesatuan Republik Indonesia tidak dapat dilakukan perubahan.',
     'Larangan itu bersifat tegas dan menjadikan bentuk NKRI final.',
     'Suara mayoritas MPR, dukungan kepala daerah, atau perda tidak dapat menembus larangan konstitusi; dan bentuk negara bukan hal yang bisa berubah mengikuti zaman.'),
    ('Terjadi sengketa batas wilayah laut antara Indonesia dan negara tetangga. Pendekatan yang paling sejalan dengan politik luar negeri Indonesia adalah ...',
     'menyelesaikannya secara damai melalui diplomasi, perundingan, dan mekanisme hukum internasional sambil menjaga kedaulatan',
     ['mengirim kapal perang untuk menguasai wilayah itu dengan kekuatan senjata', 'mengabaikan sengketa agar hubungan dagang tetap lancar', 'menyerahkan wilayah yang disengketakan sebagai tanda persahabatan', 'menutup seluruh hubungan diplomatik dengan negara tersebut'], 'D',
     'Politik luar negeri Indonesia bebas aktif dan Pembukaan UUD 1945 menolak penjajahan serta mendorong perdamaian.',
     'Diplomasi dan jalur hukum internasional menjaga kedaulatan tanpa kekerasan.',
     'Kekerasan bertentangan dengan asas perdamaian, pengabaian melemahkan kedaulatan, menyerahkan wilayah melanggar kewajiban menjaga keutuhan wilayah, dan memutus hubungan tidak menyelesaikan masalah.'),
    ('Seorang aparatur sipil negara dari Jawa ditugaskan ke Papua dan merasa seolah-olah bertugas di negara lain karena budayanya berbeda. Pandangan yang paling tepat adalah ...',
     'seluruh wilayah dari Sabang sampai Merauke adalah satu kesatuan, dan ASN berperan sebagai perekat bangsa dengan menghormati budaya setempat',
     ['penugasan itu sebaiknya ditolak karena ia lebih cocok bekerja di daerah asalnya', 'ia cukup bekerja seperlunya karena masa tugasnya hanya sementara', 'ia sebaiknya mengajarkan budayanya kepada warga setempat agar budaya mereka diganti', 'ia hanya perlu bergaul dengan sesama perantau supaya terhindar dari perbedaan'], 'E',
     'NKRI mencakup seluruh wilayah; ASN adalah perekat dan pelayan masyarakat di mana pun ditugaskan.',
     'Sikap menghormati budaya setempat sambil melayani dengan baik memperkuat persatuan.',
     'Menolak penugasan, bekerja seadanya, memaksakan budaya sendiri, atau mengurung diri sama-sama tidak mencerminkan peran ASN sebagai perekat.'),
    # --- Bhinneka Tunggal Ika ---
    ('Di sebuah kantor, rekan baru dari daerah timur sering diejek logat bicaranya. Sebagai atasan, tindakan yang paling tepat adalah ...',
     'menghentikan ejekan, menegaskan penghargaan atas keberagaman, dan menilai rekan itu berdasarkan kinerja serta kompetensinya',
     ['membiarkan karena hanya bercanda dan nanti juga terbiasa', 'meminta rekan baru mengubah logatnya agar tidak diejek lagi', 'memindahkan rekan baru ke ruangan lain supaya tidak bertemu pengejeknya', 'ikut bercanda tentang logat itu supaya suasana tetap akrab'], 'A',
     'Bhinneka Tunggal Ika berarti perbedaan dihargai sebagai kekayaan bangsa.',
     'Atasan wajib menegakkan sikap saling menghargai dan memberi perlakuan setara.',
     'Pembiaran dan ikut bercanda membenarkan perundungan, meminta korban berubah menyalahkan pihak yang salah, dan memindahkan korban menghukum yang tidak bersalah.'),
    ('Panitia perayaan 17 Agustus di sebuah kompleks merancang acara yang hanya memuat budaya kelompok mayoritas, sehingga sebagian warga dari kelompok lain merasa tidak terwakili. Langkah yang paling tepat adalah ...',
     'melibatkan perwakilan berbagai kelompok warga dalam perencanaan sehingga acara mencerminkan keberagaman',
     ['tetap melanjutkan karena jumlah mayoritas yang berhak menentukan acara', 'meniadakan seluruh unsur budaya agar tidak ada yang merasa dibedakan', 'meminta kelompok lain membuat acara sendiri di tempat terpisah', 'mengundang kelompok lain hanya sebagai penonton'], 'B',
     'Persatuan dalam keberagaman menuntut pengakuan atas semua unsur masyarakat.',
     'Melibatkan semua kelompok membuat setiap pihak merasa memiliki acara.',
     'Mengandalkan mayoritas mengabaikan hak kelompok lain, menghapus seluruh unsur budaya menghilangkan kekayaan budaya, dan memisahkan acara menjauhkan warga satu sama lain.'),
    ('Seorang kepala sekolah di sekolah negeri menerima usulan agar seluruh siswa mengenakan atribut khas satu kelompok agama tertentu setiap hari. Keputusan yang paling bijak adalah ...',
     'tidak mewajibkan atribut satu kelompok bagi semua siswa dan menjamin setiap siswa dapat menjalankan keyakinannya tanpa dipaksa maupun dilarang',
     ['mewajibkan atribut itu karena kelompok tersebut jumlahnya paling banyak di sekolah', 'melarang seluruh siswa memakai atribut keagamaan apa pun di sekolah', 'menyerahkan keputusan kepada siswa yang paling berpengaruh di sekolah', 'menunda keputusan sampai ada pihak yang protes lebih dahulu'], 'C',
     'Negara menjamin kebebasan memeluk agama dan beribadah (Pasal 29 ayat 2) dan menghargai keberagaman.',
     'Tidak boleh ada paksaan seragam satu kelompok, tetapi juga tidak boleh pelarangan terhadap keyakinan siapa pun.',
     'Memaksakan atribut mayoritas mengabaikan minoritas, melarang semuanya melanggar kebebasan beragama, serta pengaruh siswa atau menunggu protes bukan dasar keputusan yang adil.'),
    ('Di grup pesan RT beredar kabar bohong bernuansa SARA yang memicu kemarahan warga terhadap satu kelompok. Sikap yang paling tepat adalah ...',
     'memeriksa kebenaran kabar dengan sumber terpercaya, mengingatkan warga agar tidak menyebarkannya, dan menjaga suasana tetap kondusif',
     ['ikut meneruskan kabar itu supaya warga lain waspada', 'mengeluarkan kelompok yang disebut dalam kabar itu dari grup', 'membalas dengan kabar serupa tentang kelompok yang menyebarkannya', 'diam saja karena menganggap masalah itu bukan urusannya'], 'D',
     'Hoaks SARA mengancam persatuan; literasi dan klarifikasi adalah penangkalnya.',
     'Verifikasi dan penghentian penyebaran mencegah perpecahan.',
     'Meneruskan, membalas dengan hoaks, atau mengucilkan kelompok memperkeruh keadaan, sedangkan diam membiarkan hoaks berkembang.'),
    ('Pernyataan yang paling tepat tentang makna Bhinneka Tunggal Ika sebagai pemersatu bangsa adalah ...',
     'perbedaan suku, agama, dan budaya diakui dan dihargai tanpa menghilangkan identitas masing-masing, lalu dipersatukan oleh tujuan bersama berbangsa dan bernegara',
     ['semua perbedaan harus dihapus supaya seluruh warga memiliki budaya yang sama', 'persatuan hanya tercapai jika satu kelompok budaya memimpin kelompok lainnya', 'setiap kelompok bebas berjalan sendiri selama tidak saling mengganggu', 'perbedaan dianggap sumber masalah yang perlu dihindari lewat pemisahan wilayah'], 'E',
     'Bhinneka Tunggal Ika berarti berbeda-beda tetapi tetap satu.',
     'Persatuan lahir dari kesadaran akan tujuan bersama, bukan keseragaman.',
     'Penyeragaman, dominasi satu kelompok, kehidupan terpisah, dan pemisahan wilayah semuanya menolak gagasan persatuan dalam keberagaman.'),
    ('Pertandingan sepak bola antardaerah berakhir ricuh karena pendukung kedua tim saling mengejek asal daerah. Sikap yang paling mencerminkan Bhinneka Tunggal Ika adalah ...',
     'menjunjung sportivitas, tidak merendahkan daerah lain, dan ingat bahwa seluruh pendukung adalah sesama anak bangsa',
     ['membalas ejekan agar daerah sendiri tidak dianggap lemah', 'menyalahkan seluruh warga daerah lawan atas kericuhan itu', 'menghentikan pertandingan antardaerah untuk selamanya', 'mendukung tim sendiri dengan cara apa pun termasuk kekerasan'], 'A',
     'Persatuan bangsa lebih tinggi daripada rivalitas olahraga.',
     'Sportivitas dan sikap menghargai daerah lain menjaga persaudaraan.',
     'Membalas, menggeneralisasi kesalahan, menghentikan kompetisi, atau memakai kekerasan hanya memperlebar perpecahan.'),
    ('Sepasang calon pengantin berbeda suku sedang menyiapkan pernikahan, dan keluarga besar keduanya ragu karena adat yang berbeda. Langkah yang paling bijak adalah ...',
     'mempertemukan kedua keluarga untuk saling mengenal adat masing-masing dan mencari kesepakatan yang menghormati keduanya',
     ['mengikuti adat salah satu pihak saja tanpa berdiskusi dengan pihak lain', 'membatalkan rencana pernikahan agar keluarga tidak berselisih', 'meniadakan seluruh unsur adat dalam pernikahan itu', 'meminta salah satu keluarga mengalah sepenuhnya'], 'B',
     'Keberagaman adat adalah kekayaan yang perlu dihormati dan dijembatani.',
     'Dialog dan saling memahami mewujudkan kesepakatan yang adil.',
     'Memaksakan satu adat, membatalkan, menghilangkan adat, atau menuntut satu pihak mengalah tidak menghargai keberagaman.'),
    ('Generasi muda di suatu kota lebih menyukai budaya asing sehingga kesenian tradisional daerahnya mulai ditinggalkan. Upaya yang paling tepat adalah ...',
     'melestarikan dan mengenalkan budaya daerah secara menarik kepada generasi muda sambil tetap selektif terhadap budaya asing',
     ['melarang seluruh budaya asing masuk ke daerah itu', 'membiarkan kesenian tradisional punah karena mengikuti perkembangan zaman', 'menjual seluruh benda kesenian kepada kolektor asing agar lebih terawat', 'memaksa semua anak muda mempelajari kesenian tradisional tanpa pilihan lain'], 'C',
     'Pelestarian budaya adalah bagian dari menjaga jati diri bangsa.',
     'Pendekatan kreatif dan sikap selektif menjaga budaya sendiri tanpa menutup diri.',
     'Melarang budaya asing berlebihan, membiarkan punah menghilangkan jati diri, menjual aset budaya melepaskan warisan, dan memaksa tidak efektif.'),
    # --- UUD 1945 ---
    ('Seorang warga menyampaikan kritik terhadap kebijakan pemerintah daerah melalui unjuk rasa yang tertib dan terdaftar, lalu dilarang berbicara oleh petugas. Pandangan yang paling tepat berdasarkan UUD 1945 adalah ...',
     'kebebasan berpendapat dijamin Pasal 28E ayat (3), dan pembatasannya hanya boleh ditetapkan dengan undang-undang untuk menghormati hak orang lain serta menjaga ketertiban',
     ['pemerintah daerah bebas melarang kritik karena pejabat bertugas atas nama negara', 'kebebasan berpendapat berlaku mutlak tanpa batas apa pun', 'kritik hanya boleh disampaikan oleh anggota partai politik', 'kritik hanya boleh disampaikan setelah mendapat izin tertulis dari pejabat yang dikritik'], 'D',
     'Pasal 28E ayat (3) menjamin kebebasan berserikat, berkumpul, dan mengeluarkan pendapat; Pasal 28J ayat (2) membatasi hanya dengan undang-undang.',
     'Penyampaian pendapat yang tertib adalah hak, dan pembatasan harus berdasar hukum, bukan kehendak petugas.',
     'Hak berpendapat tidak bergantung jabatan pejabat, tidak sepenuhnya tanpa batas, tidak khusus anggota partai, dan tidak memerlukan izin dari pihak yang dikritik.'),
    ('Terjadi keadaan genting yang memaksa sehingga pemerintah perlu segera menetapkan aturan setingkat undang-undang padahal DPR sedang reses. Ketentuan UUD 1945 yang menjadi dasarnya adalah ...',
     'Presiden dapat menetapkan peraturan pemerintah pengganti undang-undang, yang harus mendapat persetujuan DPR pada persidangan berikutnya',
     ['Presiden dapat menetapkan undang-undang baru sendiri tanpa persetujuan DPR sama sekali', 'MPR dapat mengubah UUD saat itu juga tanpa sidang', 'Mahkamah Konstitusi yang berwenang membuat undang-undang pengganti', 'seluruh peraturan menteri otomatis berlaku sebagai undang-undang'], 'E',
     'Pasal 22 ayat (1) dan (2) UUD 1945 mengatur Perppu pada hal ihwal kegentingan yang memaksa.',
     'Perppu harus mendapat persetujuan DPR pada persidangan berikutnya; jika ditolak, harus dicabut.',
     'Presiden tidak berwenang membuat undang-undang sendiri tanpa DPR, perubahan UUD melalui sidang MPR dengan prosedur khusus, MK menguji undang-undang bukan membuatnya, dan peraturan menteri tidak setara undang-undang.'),
]

MATERI = [('twk06', 'Pilar Negara (Part 2)', PILAR)]


def buat(kode, data):
    out = []
    for i, (t, benar, salah, kunci, konsep, alasan, lain) in enumerate(data, 1):
        assert len(salah) == 4 and kunci in 'ABCDE' and benar not in salah and len(set(salah)) == 4, t
        s = iter(salah)
        opsi = [benar if h == kunci else next(s) for h in 'ABCDE']
        teks = t + '\n\n' + '\n'.join(f'{h}. {o}' for h, o in zip('ABCDE', opsi))
        bahas = (f'Konsep: {konsep}\n\nAlasan: {alasan}\n\nMengapa pilihan lain salah: {lain}\n\n'
                 f'Jawaban: {kunci}. {benar}')
        out.append({'id': f'{kode}-{i}', 'teks': teks, 'bahas': bahas, 'kunci': kunci})
    return out


def main():
    with open(BANK, encoding='utf-8') as fh:
        bank = json.load(fh)
    ids = {k for k, _, _ in MATERI}
    bank['TWK'] = [m for m in bank['TWK'] if m['id'] not in ids]
    for kode, judul, data in MATERI:
        soal = buat(kode, data)
        bank['TWK'].append({'id': kode, 'judul': judul, 'soal': soal})
        print(f'{kode}: {len(soal)} soal; kunci', dict(sorted(Counter(s['kunci'] for s in soal).items())))
    with open(BANK, 'w', encoding='utf-8') as fh:
        json.dump(bank, fh, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
