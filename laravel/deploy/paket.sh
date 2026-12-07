#!/usr/bin/env bash
# Membangun dua tarball untuk dikirim ke hosting (lihat deploy/DEPLOY.md):
#   cpns-app.tgz  = kode Laravel + vendor (tanpa dev) + hasil build Vue; tanpa .env dan log
#   cpns-data.tgz = bank soal (bank.json, img/, rangkuman/); jarang berubah, kirim ulang hanya bila soal berubah
# vendor dipasang di sini, bukan di server: composer di hosting pernah tidak jalan.
set -euo pipefail
R="$(cd "$(dirname "$0")/../.." && pwd)"
T="$(mktemp -d)"

(cd "$R/frontend" && npm run build)
rm -rf "$R/laravel/public/assets" "$R/laravel/public/index.html" "$R/laravel/public/favicon.svg"
cp -r "$R/frontend/dist/." "$R/laravel/public/"

# salinan bersih supaya vendor dev di laptop tidak terganggu
tar cf - -C "$R/laravel" --exclude=./vendor --exclude=./.env --exclude=./tests --exclude=./node_modules --exclude=./deploy \
  --exclude='./bootstrap/cache/*.php' --exclude='./storage/logs/*' --exclude='./storage/framework/cache/*' --exclude='./storage/framework/sessions/*' --exclude='./storage/framework/views/*' . | tar xf - -C "$T"
(cd "$T" && composer install --no-dev --optimize-autoloader --no-interaction --no-scripts)
tar czf "$R/cpns-app.tgz" -C "$T" .
tar czf "$R/cpns-data.tgz" -C "$R/backend" data
rm -rf "$T"
ls -lh "$R"/cpns-app.tgz "$R"/cpns-data.tgz
