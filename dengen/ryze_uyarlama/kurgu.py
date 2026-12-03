# RYZE UGC videosunun Dengen uyarlaması: eski yazıları siler, iki ürün planını
# (A: ürünü kameraya gösterme, B: ürün bardağın yanında, damlatma) Dengen planlarıyla
# değiştirir, Türkçe yazıları aynı yere ve stile koyar.
# Kullanım: python3 kurgu.py <kaynak.mp4> <plan_a.mp4> <a_baslangic> <plan_b.mp4> <b_baslangic> <cikti.mp4>
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, PA, PA0, PB, PB0, OUT = sys.argv[1:7]
W, H = 720, 1280
F = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 27)
FK = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 17)
EMOJI = ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)

# Kesme zamanları (kaynak videodan ölçüldü)
C1, C2, CA, C3, END = 3.767, 6.433, 7.467, 8.367, 11.2  # CA: ürün A → ürün B kesmesi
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
    """TikTok tarzı: beyaz yarı kalın yazı, ince koyu kenar ve yumuşak gölge. ys: satır merkezleri."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    golge = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(golge)
    d = ImageDraw.Draw(im)
    for i, (metin, emo) in enumerate(satirlar):
        tw = d.textlength(metin, font=F) + (34 if emo else 0)
        x = (W - tw) / 2; y = ys[i] - 17
        gd.text((x + 1, y + 2), metin, font=F, fill=(0, 0, 0, 150))
        d.text((x, y), metin, font=F, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(40, 40, 40, 200))
        if emo:
            e = emoji_img(emo, 28); im.alpha_composite(e, (int(x + tw - 30), int(y + 2)))
    if alt_not:
        t = 'Temsilidir · Takviye edici gıdadır, ilaç değildir.'
        tw = d.textlength(t, font=FK)
        gd.text(((W - tw) / 2 + 1, H - 64 + 1), t, font=FK, fill=(0, 0, 0, 160))
        d.text(((W - tw) / 2, H - 64), t, font=FK, fill=(255, 255, 255, 230))
    out = golge.filter(ImageFilter.GaussianBlur(1.5)); out.alpha_composite(im); out.save(dosya)

tmp = tempfile.mkdtemp()
yazi([('POV: O damlalar konusunda', None), ('herkes haklıymış', '😭'), ('(1. gün)', None)], [744, 778, 816], f'{tmp}/y1.png')
yazi([('(2. hafta)', None)], [810], f'{tmp}/y2.png')
yazi([('3 alana 1 hediye', None), ('fırsatı bitmeden kap', '⬇️')], [757, 803], f'{tmp}/y4.png')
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
run(['-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-c', 'copy', f'{tmp}/sessiz.mp4'])
# Orijinal ses (müzik) aynen korunur; süreler değişmediği için senkron kalır
run(['-i', f'{tmp}/sessiz.mp4', '-i', SRC, '-map', '0:v', '-map', '1:a?', '-c:v', 'copy', '-c:a', 'aac', '-shortest', '-movflags', '+faststart', OUT])
print('ok', OUT)
