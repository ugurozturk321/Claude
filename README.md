# E-Ticaret & Viral Marka Skill Kütüphanesi

Bu repo, Claude Code için hazırlanmış bir **skill paketi**. AI video üretimi, Higgsfield, Meta reklamları, web sitesi tasarımı ve genel Claude verimliliği için en çok tercih edilen açık kaynak repolardan seçilen skill'ler `.claude/skills/` altına, alt ajanlar (subagent) `.claude/agents/` altına kuruldu.

Bu repoyu Claude Code ile açtığında tüm skill'ler otomatik yüklenir. Skill'i adıyla çağırabilirsin (ör. `/higgsfield-generate`, `/ads-meta`, `/frontend-design`) ya da sadece ne istediğini yazman yeterli; Claude uygun skill'i kendisi seçer.

**Toplam:** 238 skill + 25 alt ajan

---

## 1. AI Video & Görsel Üretimi

| Skill | Kaynak | Ne işe yarar |
|---|---|---|
| `higgsfield-generate` | [higgsfield-ai/skills](https://github.com/higgsfield-ai/skills) (resmi) | 30+ modelle görsel/video üretimi, Marketing Studio (avatar + ürün + hook ile reklam), Virality Predictor |
| `higgsfield-product-photoshoot` | resmi | Marka kalitesinde ürün fotoğrafları |
| `higgsfield-marketplace-cards` | resmi | Pazaryeri (Trendyol/Amazon vb.) ana görsel, ikincil görsel ve A+ kartları |
| `higgsfield-brandkit` | resmi | Logo sistemi, görsel kimlik, PPTX/PDF marka kitabı |
| `higgsfield-soul-id` | resmi | Yüzü tutarlı karakter (Soul ID) eğitimi, AI influencer için |
| `higgsfield-faceless-video` | resmi | Seslendirmeli "yüzsüz" videolar |
| `higgsfield-video-explainer` | resmi | Açıklayıcı videolar |
| `higgsfield-youtube-thumbnail` | resmi | YouTube thumbnail'ları ve dikey video kapakları |
| `higgsfield-websites` | resmi | Higgsfield üzerinden full-stack site kurup yayınlama |
| `remotion-*` (14 skill) | [remotion-dev/skills](https://github.com/remotion-dev/skills) (resmi) | React ile kodla video üretme, altyazı, render, şablon |
| `video-edit` | [hoodini/ai-agents-skills](https://github.com/hoodini/ai-agents-skills) | Ham videoyu transkript + altyazılı, efektli kısa videoya çevirme |
| `fal-ai` | hoodini | fal.ai ile görsel/video/ses üretimi (Flux, Kling vb.) |
| `nano-banana-pro` | hoodini | Google Nano Banana Pro görsel üretimi |
| `image-master` | hoodini | Her araç için fotogerçekçi, hatasız görsel promptları |
| `video`, `image` | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | Pazarlama videosu ve görsel stratejisi |

### Higgsfield Seedance 2.0 prompt & UGC paketleri

| Skill | Kaynak | Ne işe yarar |
|---|---|---|
| `seedance-ecommerce-ad`, `seedance-product-360`, `seedance-fashion-lookbook`, `seedance-food-beverage`, `seedance-social-hook`, `seedance-brand-story`, `seedance-cinematic` ve 8 tür daha | [AKCodez/higgsfield-claude-skills](https://github.com/AKCodez/higgsfield-claude-skills) | Türe özel, yapıştırmaya hazır Seedance 2.0 video promptları |
| `ugc-video-auto`, `seedance-auto-generate`, `higgsfield-image-auto`, `ugc-hot-girl` | AKCodez | Uçtan uca UGC reklam: karakter görseli → video (Playwright tarayıcı otomasyonu ister) |
| `seedance-viral-hook`, `seedance-before-after`, `seedance-testimonial-story`, `seedance-luxury-aesthetic`, `seedance-ai-avatar`, `seedance-faceless-channel` ve 4 tür daha | [rediumvex/ai-video-generator-claude](https://github.com/rediumvex/ai-video-generator-claude) | Viral hook, önce/sonra, müşteri yorumu, lüks marka videoları için promptlar |

### Video üretim & kurgu araçları (GitHub'ın en popüler 15 video aracı)

| # | Araç | ⭐ | Kurulum | Skill / komut |
|---|---|---|---|---|
| 01 | [yt-dlp](https://github.com/yt-dlp/yt-dlp) | 212k | `scripts/video-araclari-kur.sh` | `video-araclari`: video/ses/altyazı indirme |
| 02 | [Whisper](https://github.com/openai/whisper) | 114k | `scripts/video-araclari-kur.sh` | `video-araclari`: Türkçe transkript ve SRT altyazı |
| 03 | [HyperFrames](https://github.com/heygen-com/hyperframes) | 93k | skill olarak kuruldu | `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`, `reverse-any-video`, `remotion-to-hyperframes`, `style-sampling`, `slideshow`, `figma` |
| 04 | [OpenMontage](https://github.com/calesthio/OpenMontage) | 84k | `scripts/video-araclari-kur.sh` → `tools/OpenMontage` | Ajanlarla uçtan uca video üretimi (kendi klasöründe çalışır, AGPL-3.0) |
| 05 | [Remotion](https://github.com/remotion-dev/remotion) | 77k | zaten kurulu | `remotion-*` skill'leri (yukarıda) + `remotion-video` |
| 06 | [Video Shotcraft](https://github.com/Vincentwei1021/video-shotcraft) | 24k | skill olarak kuruldu | `video-shotcraft`: sinematik ürün tanıtım videosu, Ink Press şablonu, ses efektleri |
| 07 | [OpenMotion](https://github.com/nexu-io/openmotion) | 18k | skill olarak kuruldu | `openmotion`, `openmotion-director`, `openmotion-recreate` (referans videoyu kendi markanla yeniden yapar) ve 6 skill daha |
| 08 | [FFmpeg Skill](https://github.com/kajisho5/ffmpeg-skill) | 13k | skill olarak kuruldu | `ffmpeg-skill`: 42 araçla yerel kurgu, 9:16 dışa aktarım, ses seviyesi |
| 09 | [Auto-Editor](https://github.com/WyattBlue/auto-editor) | 6.2k | `scripts/video-araclari-kur.sh` | `video-araclari`: sessiz kısımları otomatik keser |
| 10 | [Animated Shorts](https://github.com/mromidev/claude-animated-shorts) | 5.6k | skill olarak kuruldu | `cartoon-3d-short`: 3D dünyada 2D karakterli animasyonlu hikâye shorts'ları |
| 11 | [HTML Video](https://github.com/nexu-io/html-video) | 5k | `scripts/video-araclari-kur.sh` → `tools/html-video` | HTML/CSS'i MP4'e çeviren stüdyo |
| 12 | [Three.js Skills](https://github.com/cloudai-x/threejs-skills) | 4.6k | skill olarak kuruldu | `threejs-*` (13 skill): 3D ürün sahneleri, shader, animasyon |
| 13 | [Awesome Claude Video Skills](https://github.com/zhuyansen/awesome-claude-video-skills) | 3.1k | kurulmadı | Bir liste; kurulacak skill içermiyor, referans olarak kullan |
| 14 | [Motion Skills](https://github.com/iart-ai/motion-skills) | 2.4k | 5 paket skill olarak kuruldu | Aşağıdaki tabloya bak |
| 15 | [MotionClone](https://github.com/Bujiazi/MotionClone) | 634 | kurulmadı | Araştırma modeli: güçlü GPU ister, lisansı yok, Claude skill'i değil |

**Motion Skills paketleri (iart-ai, MIT):** e-ticaret ve reklam için seçildi.

| Paket | Skill'ler |
|---|---|
| ecommerce-video-skills | `promo-video` (indirim ve çizili fiyat animasyonu), `product-demo-video`, `photo-slideshow` |
| ad-video-skills | `ad-creative-video` (tek şablondan CSV ile çok varyant), `launch-video`, `testimonial-video` |
| tiktok-video-skills | `short-form-video` (hook, retention, loop), `caption-animation` (TikTok tarzı kelime kelime altyazı), `countdown-video`, `lower-thirds` |
| kinetic-typography-skills | `kinetic-typography` |
| motion-design-skills | `beat-sync-editing`, `logo-animation`, `motion-art-direction`, `animation-principles`, `color-motion`, `shot-composition`, `motion-background`, `remotion-video`, `after-effects` |

## 2. Meta (Facebook/Instagram) & Diğer Reklamlar

| Skill | Kaynak | Ne işe yarar |
|---|---|---|
| `ads` + `ads-*` (34 skill) | [AgriciDaniel/claude-ads](https://github.com/AgriciDaniel/claude-ads) | Reklam hesabı denetimi, kampanya planlama, oluşturma, bütçe, A/B test, raporlama |
| `ads-meta` | claude-ads | Meta pixel, Conversions API, atıflama, kreatif yorgunluğu, bütçe denetimi |
| `ads-tiktok`, `ads-google`, `ads-youtube`, `ads-pinterest`, `ads-snapchat`… | claude-ads | Platforma özel denetim ve optimizasyon |
| `ads-creative`, `ads-generate`, `ads-photoshoot` | claude-ads | Reklam kreatifi ve ürün çekimi |
| `meta-ads` | hoodini | Uçtan uca Meta: pixel kurulumu, Sales kampanyası, huni analizi, remarketing, günlük takip |
| `ad-creative`, `ads`, `conversion-tracking`, `attribution`, `ab-testing` | marketingskills | Reklam metni varyasyonları, hook yazımı, UGC formatları, takip kurulumu |
| `.claude/agents/audit-*` (25 ajan) | claude-ads | Paralel çalışan denetim ajanları (Meta, TikTok, Google, kreatif, takip, uyumluluk…) |

## 3. Web Sitesi Tasarımı & Landing Page

| Skill | Kaynak | Ne işe yarar |
|---|---|---|
| `frontend-design` | [anthropics/skills](https://github.com/anthropics/skills) (resmi) | Sıradan "AI görünümlü" olmayan, özgün arayüz tasarımı |
| `web-artifacts-builder` | Anthropic | React + Tailwind + shadcn ile çok bileşenli sayfalar |
| `webapp-testing` | Anthropic | Playwright ile siteyi test etme, ekran görüntüsü alma |
| `theme-factory`, `canvas-design`, `brand-guidelines` | Anthropic | Tema, poster/görsel tasarım, marka rehberi uygulama |
| `ui-ux-pro-max` | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | En popüler UI/UX skill'i: stil, renk paleti, font eşleşmesi veritabanı |
| `design`, `design-system`, `ui-styling`, `brand`, `banner-design`, `slides` | ui-ux-pro-max | Tasarım sistemi, banner, marka, sunum |
| `parallax-landing-page`, `cinematic-scrub-landing`, `video-to-landing-page` | hoodini | Scroll animasyonlu, sinematik ürün landing page'leri |
| `mobile-responsiveness`, `web-accessibility` | hoodini | Mobil uyum ve erişilebilirlik |
| `cro`, `copywriting`, `signup`, `popups`, `pricing`, `offers`, `site-architecture`, `schema`, `seo-audit`, `ai-seo` | marketingskills | Dönüşüm optimizasyonu, satış metni, SEO |

## 4. Viral Marka & Büyüme Pazarlaması

`marketingskills` reposundan 53 skill: `social`, `influencer-marketing`, `content-strategy`, `launch`, `marketing-ideas`, `marketing-psychology`, `marketing-loops`, `referrals`, `emails`, `sms`, `lead-magnets`, `product-marketing`, `competitors`, `customer-research`, `churn-prevention` ve diğerleri.

## 5. Claude Verimliliği (Anthropic resmi)

| Skill | Ne işe yarar |
|---|---|
| `skill-creator` | Kendi markan için yeni skill oluşturma ve test etme |
| `mcp-builder` | Kendi MCP sunucunu yazma (ör. mağaza paneline bağlantı) |
| `claude-api` | Claude API ile otomasyon ve uygulama yazma |
| `pdf`, `docx`, `xlsx`, `pptx` | PDF, Word, Excel, PowerPoint dosyaları üretme/düzenleme |

### Superpowers ([obra/superpowers](https://github.com/obra/superpowers), en çok yıldızlı skill reposu)

| Skill | Ne işe yarar |
|---|---|
| `brainstorming` | Her yeni iş (kampanya, ürün, site) öncesi fikri netleştirme |
| `writing-plans`, `executing-plans` | Büyük işleri adım adım plana dökme ve uygulama |
| `dispatching-parallel-agents`, `subagent-driven-development` | Birbirinden bağımsız işleri paralel ajanlarla yürütme |
| `verification-before-completion`, `systematic-debugging`, `test-driven-development` | "Bitti" demeden doğrulama, hata ayıklama, test |
| `writing-skills` | Kendi skill'ini yazma |
| `using-superpowers` ve diğerleri | Skill kullanım disiplini, git iş akışı, kod incelemesi |

Not: Superpowers'ın oturum başlangıç kancası (hook) kurulmadı, sadece skill'ler kuruldu.

---

## Gereksinimler / Notlar

- **Video araçları:** Kendi bilgisayarında repo kökünde `bash scripts/video-araclari-kur.sh` çalıştır. Script ffmpeg, yt-dlp, Auto-Editor, Whisper (~2 GB) kurar; OpenMontage ve HTML Video'yu `tools/` altına indirir (git'e eklenmez). HyperFrames, Remotion ve Video Shotcraft için Node.js 22+ gerekir.
- **OpenMotion** ilk kullanımda kendi bulut hizmetine giriş ister; görsel ve ses üretimi için fal.ai gibi bir sağlayıcı anahtarı gerekebilir.
- **yt-dlp** ile yalnızca kendi içeriğini, lisanslı içeriği veya sadece analiz için referans videoları indir. Başkasının videosunu reklamda kullanma.
- **Higgsfield skill'leri** Higgsfield CLI kullanır: `curl -fsSL https://raw.githubusercontent.com/higgsfield-ai/cli/main/install.sh | sh` ve ardından `higgsfield auth login`. (Claude hesabında Higgsfield bağlayıcısı zaten bağlıysa MCP üzerinden de çalışabilirsin.)
- **claude-ads** Python betikleri içerir; gerekirse `pip install -r .claude/skills/ads/requirements.txt`.
- **Meta Ads** canlı hesap üzerinde işlem yapan skill'ler gerçek bütçe harcatabilir; yazma işlemlerinden önce onay ver.
- **Remotion** bireyler ve 3 kişiye kadar şirketler için ücretsizdir; daha büyük şirketler lisans almalıdır (`/remotion-license`).
- AKCodez/higgsfield-claude-skills reposunda lisans dosyası yoktur; bu skill'ler kişisel kullanım içindir, bu repoyu herkese açık yapma.
- `seedance-auto-generate`, `higgsfield-image-auto`, `ugc-video-auto` Playwright tarayıcı otomasyonu (Playwright MCP) ve tarayıcıda açık bir Higgsfield oturumu ister.
- Diğer tüm kaynak repolar MIT veya Apache-2.0 lisanslıdır; her skill klasöründe varsa orijinal LICENSE dosyası korunmuştur.

## Global kurulum (tüm projelerde kullanmak için)

Skill'lerin her projede açık olmasını istersen kendi bilgisayarında:

```bash
git clone https://github.com/ugurozturk321/Claude.git
mkdir -p ~/.claude/skills ~/.claude/agents
cp -r Claude/.claude/skills/* ~/.claude/skills/
cp -r Claude/.claude/agents/* ~/.claude/agents/
```

## Kaynak repoların GitHub yıldızları (30 Kasım 2026, shields.io)

| Repo | ⭐ Yıldız | Son commit |
|---|---|---|
| anthropics/skills | 202k | Kasım 2026 |
| nextlevelbuilder/ui-ux-pro-max-skill | 156k | bugün |
| coreyhaines31/marketingskills | 63k | geçen hafta |
| AgriciDaniel/claude-ads | 11k | Ekim 2026 |
| remotion-dev/skills | 8.4k | geçen hafta |
| higgsfield-ai/skills | 2.1k | Kasım 2026 |
| hoodini/ai-agents-skills | 304 | dün |
| obra/superpowers | 330k | Kasım 2026 |
| AKCodez/higgsfield-claude-skills | 512 | Nisan 2026 |
| rediumvex/ai-video-generator-claude | 504 | Ağustos 2026 |

## Kaynaklar

- [anthropics/skills](https://github.com/anthropics/skills)
- [higgsfield-ai/skills](https://github.com/higgsfield-ai/skills)
- [remotion-dev/skills](https://github.com/remotion-dev/skills)
- [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills)
- [AgriciDaniel/claude-ads](https://github.com/AgriciDaniel/claude-ads)
- [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
- [hoodini/ai-agents-skills](https://github.com/hoodini/ai-agents-skills)
- [obra/superpowers](https://github.com/obra/superpowers)
- [AKCodez/higgsfield-claude-skills](https://github.com/AKCodez/higgsfield-claude-skills)
- [rediumvex/ai-video-generator-claude](https://github.com/rediumvex/ai-video-generator-claude)
