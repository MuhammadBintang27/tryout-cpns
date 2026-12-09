<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<title>{{ $judul }}</title>
</head>
<body style="margin:0;padding:0;background:#f4f3ef;">
{{-- teks pratinjau di daftar inbox, disembunyikan di badan email --}}
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">Kode kamu: {{ $kode }}. Berlaku 10 menit.</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f3ef;">
  <tr><td align="center" style="padding:32px 16px;">
    <table role="presentation" width="480" cellpadding="0" cellspacing="0" style="width:100%;max-width:480px;background:#ffffff;border:1px solid #e4e2dc;border-radius:12px;">
      <tr><td style="padding:28px 32px 0;font-family:Georgia,'Times New Roman',serif;font-size:20px;font-weight:bold;color:#a3402d;">MamahSuruhCPNS</td></tr>
      <tr><td style="padding:20px 32px 0;font-family:Arial,Helvetica,sans-serif;font-size:20px;font-weight:bold;color:#1b1a17;">{{ $judul }}</td></tr>
      <tr><td style="padding:10px 32px 0;font-family:Arial,Helvetica,sans-serif;font-size:15px;line-height:1.6;color:#4a4842;">{{ $pesan }}</td></tr>
      <tr><td align="center" style="padding:24px 32px;">
        <table role="presentation" cellpadding="0" cellspacing="0"><tr>
          <td align="center" style="background:#faf5f3;border:1px solid #e8cfc8;border-radius:10px;padding:16px 28px;font-family:'Courier New',Courier,monospace;font-size:34px;font-weight:bold;letter-spacing:8px;color:#a3402d;">{{ $kode }}</td>
        </tr></table>
      </td></tr>
      <tr><td style="padding:0 32px;font-family:Arial,Helvetica,sans-serif;font-size:14px;line-height:1.6;color:#4a4842;">
        Kode berlaku <b>10 menit</b> dan hanya bisa dipakai sekali. Jangan berikan kode ini ke siapa pun, termasuk yang mengaku dari MamahSuruhCPNS.
      </td></tr>
      <tr><td style="padding:20px 32px 28px;font-family:Arial,Helvetica,sans-serif;font-size:13px;line-height:1.6;color:#7a776e;">
        Tidak merasa memintanya? Abaikan saja email ini, akunmu tetap aman.
      </td></tr>
    </table>
    <table role="presentation" width="480" cellpadding="0" cellspacing="0" style="width:100%;max-width:480px;">
      <tr><td align="center" style="padding:16px 8px 0;font-family:Arial,Helvetica,sans-serif;font-size:12px;line-height:1.6;color:#7a776e;">
        Email otomatis dari mamahsuruhcpns.my.id, mohon tidak dibalas.
      </td></tr>
    </table>
  </td></tr>
</table>
</body>
</html>
