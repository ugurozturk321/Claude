#!/usr/bin/env bash
# Video araçlarını kendi bilgisayarına kurar (macOS / Linux / Windows-WSL).
# Kullanım: repo kök klasöründe  bash scripts/video-araclari-kur.sh
set -euo pipefail

say() { printf '\n==> %s\n' "$1"; }
have() { command -v "$1" >/dev/null 2>&1; }

# 1) Temel gereksinimler: ffmpeg, Python 3, Node.js
say "Gereksinimler kontrol ediliyor"
if ! have ffmpeg; then
  if have brew; then brew install ffmpeg
  elif have apt-get; then sudo apt-get update && sudo apt-get install -y ffmpeg
  else echo "ffmpeg bulunamadı. https://ffmpeg.org/download.html adresinden kur."; exit 1; fi
fi
have python3 || { echo "Python 3 gerekli: https://www.python.org/downloads/"; exit 1; }
have node || echo "UYARI: Node.js 22+ bulunamadı (HyperFrames, Remotion, OpenMotion için gerekli): https://nodejs.org"

# pipx varsa onu kullan (araçları birbirinden izole kurar), yoksa pip --user
if have pipx; then PIPI="pipx install"; else PIPI="python3 -m pip install --user --upgrade"; fi

# 2) Komut satırı araçları
say "yt-dlp kuruluyor (video/ses indirme)"
$PIPI yt-dlp

say "Auto-Editor kuruluyor (sessiz kısımları otomatik keser)"
$PIPI auto-editor

say "Whisper kuruluyor (konuşmayı yazıya döker; ~2 GB indirir, birkaç dakika sürebilir)"
$PIPI openai-whisper

# 3) Kendi uygulaması olan büyük projeler: tools/ altına klonlanır (git'e eklenmez)
mkdir -p tools
if [ ! -d tools/OpenMontage ]; then
  say "OpenMontage indiriliyor (ajanlarla uçtan uca video üretimi)"
  git clone --depth 1 https://github.com/calesthio/OpenMontage.git tools/OpenMontage
fi
if [ ! -d tools/html-video ]; then
  say "HTML Video indiriliyor (HTML/CSS'i MP4'e çevirir)"
  git clone --depth 1 https://github.com/nexu-io/html-video.git tools/html-video
fi

say "Kurulum bitti"
cat <<'EOF'
Kontrol:      yt-dlp --version && auto-editor --version && whisper --help | head -1
OpenMontage:  cd tools/OpenMontage && make setup   (sonra o klasörde Claude Code'u aç)
HTML Video:   cd tools/html-video && pnpm install && pnpm -r build && node packages/cli/dist/bin.js studio
HyperFrames:  npx hyperframes --help   (kurulum gerekmez)
OpenMotion:   ilk kullanımda /openmotion skill'i bağlantıyı kurar
EOF
