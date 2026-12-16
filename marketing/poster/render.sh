#!/usr/bin/env bash
# Render poster.html jadi PNG 1080x1350 untuk balasan cepat WA. Jalankan dari Git Bash: bash marketing/poster/render.sh
cd "$(dirname "$0")"
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
DIR="$(cd . && pwd -W)"
for p in harga bayar akun; do
  "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1080,1350 \
    --allow-file-access-from-files --virtual-time-budget=3000 \
    --screenshot="$DIR/poster-$p.png" "file:///$DIR/poster.html?p=$p" 2>/dev/null
done
ls -la poster-*.png

# poster agen (status WA 1080x1920): gambar dasar tanpa kode + posisi teks kode untuk halaman Agen
ASET="$(cd ../../frontend/src/assets && pwd -W)"
U="file:///$DIR/agen.html?dasar"
"$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 --window-size=1080,1920 \
  --allow-file-access-from-files --virtual-time-budget=3000 --screenshot="$ASET/poster-agen.png" "$U" 2>/dev/null
"$CHROME" --headless=new --disable-gpu --window-size=1080,1920 --allow-file-access-from-files --virtual-time-budget=3000 --dump-dom "$U" 2>/dev/null \
  | sed -n 's:.*<title>\(.*\)</title>.*:\1:p' | sed 's/&quot;/"/g' > "$ASET/poster-agen.json"
cat "$ASET/poster-agen.json"; ls -la "$ASET/poster-agen.png"
