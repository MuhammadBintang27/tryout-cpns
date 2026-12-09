<script setup>
import { BISNIS, terisi } from '@/utils/bisnis'
import InfoLayout from '@/components/InfoLayout.vue'
</script>

<template>
  <InfoLayout judul="Syarat & Ketentuan" :sub="`Berlaku untuk penggunaan situs dan layanan ${BISNIS.nama}.`">
    <h2>1. Ketentuan penggunaan</h2>
    <p>{{ BISNIS.nama }} ditawarkan kepada kamu dengan syarat kamu menyetujui syarat, ketentuan, dan pemberitahuan di halaman ini. Dengan membuat akun atau memakai situs ini, kamu dianggap menyetujuinya. Jika tidak setuju, hentikan penggunaan situs.</p>

    <h2>2. Perubahan situs dan ketentuan</h2>
    <p>Kami dapat mengubah ketentuan, konten, dan harga dari waktu ke waktu. Jika terjadi kesalahan harga, kami berhak menolak atau membatalkan pesanan dan mengembalikan dana yang sudah dibayarkan. Pemakaian yang berlanjut setelah perubahan berarti kamu menerima perubahan itu.</p>

    <h2>3. Produk</h2>
    <p>Produk kami adalah akses digital ke aplikasi latihan soal SKD CPNS (soal, pembahasan, rangkuman, dan try out). Tidak ada pengiriman barang fisik. Akses berlaku selama layanan beroperasi. Seluruh harga dan pembayaran dalam <b>Rupiah (IDR)</b>.</p>

    <h2>4. Pembayaran</h2>
    <p>Pembayaran diproses oleh penyedia pembayaran pihak ketiga (Midtrans) pada halaman pembayaran yang terbuka di situs ini. Akun aktif setelah pembayaran terkonfirmasi. Kami tidak menyimpan data kartu, rekening, atau e-wallet kamu.</p>

    <h2>5. Akun</h2>
    <p>Kamu bertanggung jawab menjaga kerahasiaan username dan password serta semua aktivitas di akunmu. Satu akun hanya untuk satu orang dan <b>hanya bisa aktif di satu perangkat dalam satu waktu</b>: saat kamu masuk di perangkat baru, perangkat sebelumnya otomatis keluar. Dilarang membagikan atau menjual akun. Akun yang dipakai melanggar ketentuan dapat dinonaktifkan.</p>

    <h2>6. Hak cipta</h2>
    <p>Soal, pembahasan, rangkuman, dan seluruh materi di situs ini adalah milik {{ BISNIS.nama }} dan dilindungi hukum hak cipta Indonesia. Dilarang menyalin, memperbanyak, menyebarluaskan, atau menjualnya kembali tanpa izin tertulis.</p>

    <h2>7. Kode referal</h2>
    <p>Kode referal dari agen resmi dapat memberi potongan harga saat mendaftar. Besar potongan dapat berubah sewaktu-waktu dan tampil sebelum kamu membayar.</p>

    <h2>8. Batasan tanggung jawab</h2>
    <p>Materi latihan ini bukan soal resmi dan <b>tidak menjamin kelulusan</b> seleksi CPNS. Kami berusaha menjaga ketepatan isi, tetapi tidak menjamin materi bebas dari kekeliruan atau selalu terbaru. Kami tidak bertanggung jawab atas gangguan yang berada di luar kendali kami, seperti gangguan jaringan atau penyedia pembayaran.</p>

    <h2 id="privasi">9. Kebijakan privasi</h2>
    <p>Data yang kami simpan: nama, username, alamat email, kata sandi (disimpan dalam bentuk terenkripsi satu arah), hasil try out, dan progres belajar. Alamat email dipakai untuk masuk, mengirim kode verifikasi, dan memulihkan kata sandi. Bila kamu mendaftar atau masuk dengan Google, kami hanya menerima nama dan alamat email akunmu dari Google; kami tidak mengakses kontak, Drive, atau data Google lainnya. Data dipakai untuk menjalankan layanan dan memproses pesananmu, tidak dijual atau diberikan ke pihak lain kecuali diwajibkan hukum atau diperlukan untuk memproses pembayaran. Kamu dapat meminta penghapusan akun lewat <RouterLink to="/kontak">kontak</RouterLink>.</p>

    <h2>10. Hukum yang berlaku</h2>
    <p>Syarat dan ketentuan ini tunduk pada hukum yang berlaku di Indonesia.</p>

    <h2>11. Pertanyaan dan masukan</h2>
    <p>Pertanyaan tentang syarat ini, privasi, atau layanan dapat disampaikan lewat halaman <RouterLink to="/kontak">Kontak</RouterLink>. Untuk pengembalian dana, lihat <RouterLink to="/refund">Kebijakan Pengembalian Dana</RouterLink>.</p>

    <p v-if="terisi(BISNIS.pemilik) && BISNIS.pemilik !== BISNIS.nama" class="muted" style="margin-top: 28px">{{ BISNIS.nama }} dikelola oleh {{ BISNIS.pemilik }}.</p>
  </InfoLayout>
</template>
