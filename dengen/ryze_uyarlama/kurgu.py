# RYZE UGC videosunun Dengen uyarlaması: eski yazıları siler, iki ürün planını
# (A: ürünü kameraya gösterme, B: ürün bardağın yanında, damlatma) Dengen planlarıyla
# değiştirir, Türkçe yazıları aynı yere ve stile koyar.
# Kullanım: python3 kurgu.py <kaynak.mp4> <plan_a.mp4> <a_baslangic> <plan_b.mp4> <b_baslangic> <cikti.mp4>
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, PA, PA0, PB, PB0, OUT = sys.argv[1:7]
W, H = 720, 1280
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 26)
FK = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 17)
EMOJI = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)

# Kesme zamanları (kaynak videodan ölçüldü)
C1, C2, CA, C3, END = 3.74, 6.40, 7.467, 8.367, 11.2  # CA: ürün A → ürün B kesmesi
# Silinecek eski yazı alanları (x, y, w, h) — 720x1280
# Satır satır, eski yazının tam kutusu + 4 px pay (kare analiziyle ölçüldü)
SIL = {'s1': [(150, 728, 420, 33), (200, 762, 378, 32), (312, 801, 88, 31)],
       's2': [(279, 788, 170, 44)],
       's4': [(271, 736, 178, 42), (150, 778, 452, 50)]}

def emoji_img(ch, h):
    im = Image.new('RGBA', (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=EMOJI, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)

def yazi(satirlar, ys, dosya, alt_not=True):
    """TikTok tarzı: her satırın arkasında ayrı, yazıya oturan beyaz yuvarlak kutu; siyah orta kalın yazı.
    Satırlar eski yazıların genişliğine yakın dizildi, böylece kutular silinen alanı da örter."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    golge = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(golge)
    for i, (metin, emo) in enumerate(satirlar):
        tw = d.textlength(metin, font=F) + (32 if emo else 0)
        bw = tw + 28; bx = (W - bw) / 2; cy = ys[i]
        gd.rounded_rectangle([bx, cy - 19, bx + bw, cy + 23], 10, fill=(0, 0, 0, 45))
        d.rounded_rectangle([bx, cy - 21, bx + bw, cy + 21], 10, fill=(255, 255, 255, 255))
    for i, (metin, emo) in enumerate(satirlar):
        tw = d.textlength(metin, font=F) + (32 if emo else 0)
        x = (W - tw) / 2; cy = ys[i]
        d.text((x, cy), metin, font=F, fill=(18, 18, 22, 255), anchor='lm')
        if emo:
            e = emoji_img(emo, 26); im.alpha_composite(e, (int(x + tw - 27), int(cy - 13)))
    if alt_not:
        t = 'Temsilidir · Takviye edici gıdadır, ilaç değildir.'
        tw = d.textlength(t, font=FK)
        gd.text(((W - tw) / 2 + 1, H - 64 + 1), t, font=FK, fill=(0, 0, 0, 160))
        d.text(((W - tw) / 2, H - 64), t, font=FK, fill=(255, 255, 255, 230))
    out = golge.filter(ImageFilter.GaussianBlur(3)); out.alpha_composite(im); out.save(dosya)

tmp = tempfile.mkdtemp()
# Kitle: PMS (birinci tekil şahıs; izleyiciye kişisel özelliğiyle hitap yok)
# Satır merkezleri = eski satırların merkezleri
yazi([('POV: PMS haftamda o damlalar', None), ('konusunda herkes haklıymış', '😭'), ('(1. gün)', None)], [744, 778, 816], f'{tmp}/y1.png')
yazi([('(2. hafta)', None)], [810], f'{tmp}/y2.png')
yazi([('3 alana 1 hediye', None), ('fırsatı kaçırmadan hemen sepete ekle', '⬇️')], [757, 803], f'{tmp}/y4.png')
yazi([], [], f'{tmp}/y0.png')  # sadece alt not

def delogo(k):
    # delogo ile sil, sonra aynı kutuyu yumuşat (kareli iz kalmasın)
    f = ','.join(f'delogo=x={x}:y={y}:w={w}:h={h}' for x, y, w, h in SIL[k])
    for i, (x, y, w, h) in enumerate(SIL[k]):
        f += f'[d{i}];[d{i}]split[e{i}][f{i}];[f{i}]crop={w+8}:{h+8}:{x-4}:{y-4},gblur=sigma=6[g{i}];[e{i}][g{i}]overlay={x-4}:{y-4}'
    return f

v = '-c:v libx264 -crf 18 -pix_fmt yuv420p -r 30 -an'.split()
def run(a): subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + a, check=True)
run(['-ss', '0', '-to', str(C1), '-i', SRC, '-i', f'{tmp}/y1.png', '-filter_complex', f'[0:v]{delogo("s1")}[a];[a][1:v]overlay', *v, f'{tmp}/p1.mp4'])
run(['-ss', str(C1), '-to', str(C2), '-i', SRC, '-i', f'{tmp}/y2.png', '-filter_complex', f'[0:v]{delogo("s2")}[a];[a][1:v]overlay', *v, f'{tmp}/p2.mp4'])
for ad, kaynak, bas, sure in (('p3a', PA, PA0, CA - C2), ('p3b', PB, PB0, C3 - CA)):
    run(['-ss', bas, '-t', f'{sure:.3f}', '-i', kaynak, '-i', f'{tmp}/y0.png', '-filter_complex', f'[0:v]scale={W}:{H}:flags=lanczos,setsar=1[a];[a][1:v]overlay', *v, f'{tmp}/{ad}.mp4'])
run(['-ss', str(C3), '-to', str(END), '-i', SRC, '-i', f'{tmp}/y4.png', '-filter_complex', f'[0:v]{delogo("s4")}[a];[a][1:v]overlay', *v, f'{tmp}/p4.mp4'])
open(f'{tmp}/l.txt', 'w').write(''.join(f"file '{tmp}/{p}.mp4'\n" for p in ('p1', 'p2', 'p3a', 'p3b', 'p4')))
run(['-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', f'{tmp}/ham.mp4'])

# Dengen logosu: üst orta, %30 görünürlük, hafif gölgeyle (açık ve koyu arka planda seçilsin)
logo = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dengen_logo.png')).convert('RGBA')
lw = 190; logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
katman = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lx, ly = (W - lw) // 2, 96
golge = Image.new('RGBA', (W, H), (0, 0, 0, 0))
golge.paste(Image.new('RGBA', logo.size, (0, 0, 0, 255)), (lx + 2, ly + 2), logo)
katman.alpha_composite(golge.filter(ImageFilter.GaussianBlur(3)))
katman.alpha_composite(logo, (lx, ly))
a = katman.split()[-1].point(lambda v: int(v * 0.30)); katman.putalpha(a)
katman.save(f'{tmp}/logo.png')
run(['-i', f'{tmp}/ham.mp4', '-i', f'{tmp}/logo.png', '-filter_complex', '[0:v][1:v]overlay', *v, f'{tmp}/sessiz.mp4'])
# Orijinal ses (müzik) aynen korunur; süreler değişmediği için senkron kalır
run(['-i', f'{tmp}/sessiz.mp4', '-i', SRC, '-map', '0:v', '-map', '1:a?', '-c:v', 'copy', '-c:a', 'aac', '-shortest', '-movflags', '+faststart', OUT])
print('ok', OUT)
