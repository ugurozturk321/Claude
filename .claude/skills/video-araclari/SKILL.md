---
name: video-araclari
description: Komut satırı video araçlarını kullanma rehberi - yt-dlp (video/ses indirme), Whisper (konuşmayı yazıya dökme, Türkçe altyazı), Auto-Editor (sessiz kısımları otomatik kesme) ve tools/ altındaki OpenMontage ile HTML Video. Kullanıcı bir videoyu indirmek, transkript veya SRT altyazı çıkarmak, konuşmalı videodaki boşlukları kesmek, ya da OpenMontage veya HTML Video'yu çalıştırmak istediğinde kullan. Araçlar kurulu değilse scripts/video-araclari-kur.sh scriptini öner.
---

# Video Araçları (yt-dlp, Whisper, Auto-Editor)

Kurulu değilse: repo kökünde `bash scripts/video-araclari-kur.sh`. Önce `command -v yt-dlp whisper auto-editor ffmpeg` ile kontrol et.

## yt-dlp: video ve ses indirme

```bash
yt-dlp -f "bv*+ba/b" --merge-output-format mp4 -o "indirilen/%(title)s.%(ext)s" "<URL>"   # en iyi kalite MP4
yt-dlp -x --audio-format mp3 "<URL>"                                                   # sadece ses
yt-dlp --write-auto-subs --sub-langs tr --skip-download "<URL>"                        # sadece altyazı
```

**Telif kuralı:** Yalnızca kullanıcının kendi içeriğini, lisanslı içeriği veya **sadece analiz/ilham için** referans videoları indir. Başkasının videosunu reklamda ya da paylaşımda yeniden kullanmayı önerme; bunun yerine `reverse-any-video` veya `openmotion-recreate` ile kendi versiyonunu üret.

## Whisper: konuşmayı yazıya dökme

```bash
whisper video.mp4 --language tr --model small --output_format srt   # Türkçe SRT altyazı
whisper video.mp4 --language tr --model medium --output_format all  # daha doğru; txt, vtt, json da üretir
whisper video.mp4 --task translate                                   # İngilizceye çeviri
```

- Model seçimi: `small` hızlıdır, `medium` ve `large` Türkçede daha doğrudur ama daha yavaştır.
- Kelime düzeyinde zamanlama (karaoke ve TikTok altyazısı) için `--word_timestamps True`; çıktıyı `caption-animation` skill'ine ver.

## Auto-Editor: sessiz kısımları kesme

```bash
auto-editor video.mp4                                   # sessizlikleri keser, video_ALTERED.mp4 üretir
auto-editor video.mp4 --margin 0.2s                     # kesimlerin etrafında 0.2 sn pay bırakır
auto-editor video.mp4 --edit audio:threshold=4%         # eşik ayarı (gürültülü kayıtlarda yükselt)
auto-editor video.mp4 --export premiere                 # Premiere/Resolve'a zaman çizelgesi olarak aktar
```

UGC ve konuşmalı reklam kayıtlarında ilk adım bu olsun. Ardından Whisper ile altyazı çıkar, `caption-animation` ile animasyonlu altyazı ekle, `ffmpeg-skill` ile 9:16 formatında dışa aktar.

## Tipik UGC reklam akışı

1. Ham kayıt → `auto-editor` (boşlukları kes)
2. → `whisper --language tr --word_timestamps True` (altyazı)
3. → `caption-animation` / `short-form-video` (hook ve altyazı animasyonu)
4. → `ffmpeg-skill` (Reels/TikTok 9:16 dışa aktarım, ses seviyesi -14 LUFS)

## Büyük projeler (tools/ altında, git'e eklenmez)

- **OpenMontage** (`tools/OpenMontage`, AGPL-3.0): Ajanlarla uçtan uca video üretimi; araştırma, senaryo, görsel, kurgu. `cd tools/OpenMontage && make setup`, sonra o klasörde Claude Code'u aç; kendi CLAUDE.md'si devreye girer.
- **HTML Video** (`tools/html-video`, Apache-2.0): HTML/CSS animasyonlarını MP4'e çeviren stüdyo. `pnpm install && pnpm -r build && node packages/cli/dist/bin.js studio`.
