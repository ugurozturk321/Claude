# Dengen reklam stili (kullanıcı onaylı, değiştirme)

**Her görsel ve video bu stilde üretilir.** Referans: `dengen/referans/stil/stil_cift.jpg`, `stil_yuz.jpg` (Higgsfield media id: `1034a469-0da2-4828-9fed-1f2f8ad507b6`, `229fa467-0a72-4da6-a746-52c96f05f159`) ve onaylı karakterler `v2_nesrin.png`, `v2_kemal.png`.

## Stil
- Disney/Pixar **sinema filmi kalitesinde** 3D: çekici, doğal oranlı karakterler; büyük ve detaylı gözler
- **Mat, pürüzsüz cilt**, yumuşak subsurface ışıma, hafif çiller; ince tek tek saç telleri
- Sıcak sinematik altın saat / abajur ışığı, yumuşak kontur ışığı, kremsi alan derinliği
- **YASAK:** karikatür (kırmızı burun, abartılı şişman hatlar), plastik ya da parlak cilt, fotogerçekçilik, oyuncak görünümü

## Stil bloğu (her promptun başına aynen)
> Render in exactly the same 3D feature-animation style as the reference images: smooth Disney/Pixar feature-film quality, attractive natural proportions, large expressive eyes with detailed irises and lashes, matte smooth skin with soft subsurface glow and faint freckles, fine individual hair strands, warm cinematic golden lighting with soft rim light, creamy shallow depth of field. Not caricature, not plastic, not glossy, not photoreal.

## Karakterler
- **Nesrin:** 49 görünümlü, güzel Türk kadın; uzun koyu kahve dalgalı saç, birkaç gümüş tel; sıcak zeytin teni; küçük altın halka küpe. Gece: bordo saten gecelik. Gündüz: hardal hırka, krem bluz.
- **Kemal:** 53 görünümlü, yakışıklı Türk erkek; kır dalgalı saç, kısa düzgün kır sakal ve bıyık. Gece: çıplak omuz / mavi çizgili pijama. Gündüz: lacivert kazak.

## Kurallar
- Dikey 9:16, yakın çekim ağırlıklı
- Pencerelerde **sadece sıradan apartman binaları** (Boğaz, cami, Galata yok)
- Dekolteyi kadraja almadan, omuzdan yukarı yakın çekim
- Görseller: **Seedream 5.5**. Videolar: **Kling 3.0 Omni Pro** (ucuz). Seedance pahalı, kullanma.

## Onaylı referans id'leri (Higgsfield)
| Ne | job id |
|---|---|
| Nesrin portre | `1635db5c-a419-4c72-aa1b-12c163515235` |
| Kemal portre | `14a5cef2-a61f-4ba3-a213-008e9c45762a` |
| Nesrin sayfası | `1e49df13-20f5-4b48-b30e-a735af647c7a` |
| Kemal sayfası | `3af1a927-639e-4619-aba6-e69a619b7c18` |
| Hook 1 / 2 / 3 ("önce" hali, güncel) | `6a491827-761f-4873-8cfa-2d2e5026e3c2` / `1d81047b-6a77-4322-babb-675c60072151` / `e28c7078-a36d-4017-bf8d-32bda0fc4a6f` |
| Yatak odası / banyo / mutfak / salon / eczane | `c578a7b7-cd26-4d29-b410-d86d851bab3c` / `6261a647-d190-4d7b-8f8a-15ff03bfa1f0` / `fbef1507-4c96-40f9-babe-22a31d6df9be` / `71c474db-6e08-4a37-837c-c4b67f60c717` / `e59680f3-e23d-4155-9b7d-6f220256c40f` |
| Ürün sayfası (şişe + kutu) | `3cb6e9a7-e37c-4189-8219-73236d9ca029` |

## Nesrin'in dönüşüm yayı (kullanıcı isteği)
| Aşama | Klipler | Referans id |
|---|---|---|
| **Önce** (yorgun, şişkin, dağınık topuz, solgun) | 1–11, 12'nin 1. hafta sahnesi | `be55c532-2fdf-46ec-b856-78bd1efe9be1` (sayfa) |
| **Ara** (toparlanan) | 12: 2. hafta | `942cac85-1119-40c5-af9f-5ef87693a8c4` (portre) |
| **Son** (ışıldayan) | 12: 4.–6. hafta, 13–14 | `1e49df13-20f5-4b48-b30e-a735af647c7a` (sayfa), `1635db5c-a419-4c72-aa1b-12c163515235` (portre) |

Dönüşüm kilo değil enerji, cilt, saç ve duruş üzerinden anlatılır (Meta önce/sonra kuralı).
- Kling Omni (kling_o3_image_reference): multi_shots/multi_prompt KULLANMA, işler 'Something went wrong' ile düşüyor. Her sahne ayrı iş, tek prompt, referanslara 'image 1/2/3' diye atıf. Referanslar JPG (dengen/referans/jpg). Standart mod ~1 kredi/sn.
