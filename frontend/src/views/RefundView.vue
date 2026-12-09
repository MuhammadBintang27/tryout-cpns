<script setup>
import { BISNIS } from '@/utils/bisnis'
import InfoLayout from '@/components/InfoLayout.vue'
</script>

<template>
  <InfoLayout judul="Kebijakan Pengembalian Dana" :sub="`Berlaku untuk pembelian akses ${BISNIS.nama}.`">
    <h2>Produk digital</h2>
    <p>Yang kamu beli adalah akses digital, jadi tidak ada pengiriman atau pengembalian barang fisik.</p>

    <h2>Dana dikembalikan jika</h2>
    <ul>
      <li>Pembayaranmu berhasil tetapi akun <b>tidak aktif dalam 1×24 jam</b> dan masalahnya tidak bisa kami perbaiki.</li>
      <li>Terjadi <b>pembayaran ganda</b> untuk pesanan yang sama.</li>
      <li>Kamu mengajukan pengembalian dalam <b>{{ BISNIS.refundHari }} hari</b> sejak pembayaran, dan akunmu <b>belum dipakai mengerjakan try out</b>.</li>
    </ul>

    <h2>Dana tidak dikembalikan jika</h2>
    <ul>
      <li>Pengajuan melewati {{ BISNIS.refundHari }} hari sejak pembayaran.</li>
      <li>Akun sudah dipakai mengerjakan try out.</li>
      <li>Akun dinonaktifkan karena melanggar <RouterLink to="/syarat">Syarat &amp; Ketentuan</RouterLink> (misalnya akun dibagikan atau materi disebarluaskan).</li>
    </ul>

    <h2>Cara mengajukan</h2>
    <p>Hubungi kami lewat halaman <RouterLink to="/kontak">Kontak</RouterLink> dengan menyebut <b>email akun</b>, <b>nomor pesanan atau bukti pembayaran</b>, dan alasan pengajuan.</p>

    <h2>Proses dan waktu</h2>
    <p>Pengajuan kami tinjau paling lambat 3 hari kerja. Jika disetujui, dana dikembalikan sebesar jumlah yang kamu bayarkan ke metode pembayaran asal atau lewat transfer ke rekening atas namamu. Lama dana masuk bergantung pada bank atau penyedia pembayaran yang kamu pakai.</p>
    <p>Setelah dana dikembalikan, akses akunmu dinonaktifkan.</p>
  </InfoLayout>
</template>
