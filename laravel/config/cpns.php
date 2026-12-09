<?php

return [
    // bank.json, img/, rangkuman/. Lokal: ../backend/data. Server: salin ke laravel/data.
    'data_dir' => preg_match('~^([A-Za-z]:|/)~', $d = env('DATA_DIR', 'data')) ? $d : base_path($d),
    // folder hasil build Vue (index.html, assets/)
    'static_dir' => preg_match('~^([A-Za-z]:|/)~', $s = env('STATIC_DIR', public_path())) ? $s : base_path($s),
    'sesi_hari' => 7,
    // "Masuk dengan Google": cukup Client ID (publik); kosong = tombol Google mati
    'google_client_id' => trim((string) env('GOOGLE_CLIENT_ID', '')),

    // paket dan agen (rupiah bulat)
    'harga' => (int) env('HARGA_PAKET', 47000),
    'harga_coret' => (int) env('HARGA_CORET', 99000), // harga awal yang dicoret di tampilan; hanya hiasan, bukan yang ditagih
    'kode_tes' => strtoupper(trim((string) env('KODE_TES', ''))), // kosong = fitur tes mati
    'harga_tes' => 3000,
    'diskon_referal' => (int) env('DISKON_REFERAL', 2000),
    'tahan_hari' => (int) env('KOMISI_TAHAN_HARI', 7), // komisi baru bisa dicairkan setelah masa ini (risiko refund)
    'min_pencairan' => (int) env('MIN_PENCAIRAN', 50000),

    'midtrans' => [
        'server_key' => env('MIDTRANS_SERVER_KEY'),
        // Midtrans baru: kunci tanda tangan webhook ("Signature Secret Key") terpisah dari Server Key API; kosong = pakai server_key
        'signature_key' => env('MIDTRANS_SIGNATURE_KEY') ?: env('MIDTRANS_SERVER_KEY'),
        'client_key' => env('MIDTRANS_CLIENT_KEY'),
        'production' => (bool) env('MIDTRANS_PRODUCTION', false),
    ],

    // Perkiraan biaya gateway per metode [persen dalam basis poin, flat rupiah], dasar hitung komisi persen.
    // Angka dari blog (belum diverifikasi): cek halaman harga Midtrans lalu sesuaikan.
    'biaya_gateway' => [
        'qris' => [70, 0],
        'gopay' => [200, 0], 'shopeepay' => [200, 0], 'dana' => [200, 0], 'ovo' => [200, 0],
        'bank_transfer' => [0, 4000], 'echannel' => [0, 4000],
        'default' => [0, 4000], // metode tak dikenal: asumsi termahal supaya komisi tidak menggerus pemasukan
    ],
];
