# Blender karelerini 1080x1920'ye büyütür, altyazı ve kapanış kartını ekler, MP4 yapar.
# Kullanım: python3 kurgu.py <kare_klasoru> <cikti.mp4>
import sys, os, glob, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
FPS, W, H = 24, 1080, 1920
F = '/usr/share/fonts/opentype/inter/'
font = lambda n, s: ImageFont.truetype(F + n, s)
SHOTS = [('S1', 108), ('S2', 108), ('S3', 108), ('S4', 84), ('S5', 96)]
SABAH, AKSAM = 15, 15

# (çekim, başlangıç sn, bitiş sn, yazı) — birinci tekil şahıs, kişiye hitap yok
CAP = [
    ('S1', 0.3, 1.6, 'Gece 3.'), ('S1', 1.6, 4.5, 'Yine sırılsıklam uyandım.'),
    ('S2', 0.0, 2.0, 'Deodorant, vantilatör, buzlu su…'), ('S2', 2.0, 4.5, 'Sorun dışarıda değil, içerideydi.'),
    ('S3', 0.0, 1.5, 'Hayıt · karayılan · melisa'), ('S3', 1.5, 3.0, 'adaçayı · şerbetçi otu'), ('S3', 3.0, 4.5, '+ magnezyum ve B6 · hormon içermez'),
    ('S4', 0.0, 2.0, f'Sabah {SABAH}, akşam {AKSAM} damla'), ('S4', 2.0, 3.5, 'bir bardak suya'),
    ('S5', 0.0, 1.9, 'Geceler yeniden serin.'),
]
CARD_T0 = 1.9   # S5 içinde kapanış kartı

def caption(im, text, y=0.70):
    d = ImageDraw.Draw(im); f = font('Inter-SemiBold.otf', 50)
    tw = d.textlength(text, font=f); pw, ph = tw + 70, 96; x0, y0 = (W - pw) / 2, H * y - ph / 2
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x0, y0 + 6, x0 + pw, y0 + ph + 6], 30, fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], 30, fill=(255, 255, 255, 245))
    d.text((W / 2, y0 + ph / 2 + 2), text, font=f, fill=(22, 23, 28), anchor='mm')

def card(im, a):
    if a <= 0: return
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); A = int(255 * a)
    x0, y0, w, h = 110, 1140, 860, 500
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 46, fill=(31, 122, 77, int(242 * a)))
    d.rounded_rectangle([x0 + 14, y0 + 14, x0 + w - 14, y0 + h - 14], 36, outline=(255, 255, 255, int(70 * a)), width=3)
    d.text((W / 2, y0 + 95), 'DENGEN EVRE', font=font('Inter-ExtraBold.otf', 88), fill=(255, 255, 255, A), anchor='mm')
    d.text((W / 2, y0 + 175), '5 bitki özü · magnezyum + B6 · hormon içermez', font=font('Inter-SemiBold.otf', 34), fill=(215, 255, 232, A), anchor='mm')
    d.text((W / 2, y0 + 270), '3 alana 1 hediye', font=font('Inter-ExtraBold.otf', 78), fill=(255, 225, 77, A), anchor='mm')
    d.text((W / 2, y0 + 365), 'dengen.com.tr', font=font('Inter-Bold.otf', 54), fill=(255, 255, 255, A), anchor='mm')
    d.text((W / 2, y0 + 440), 'Takviye edici gıdadır, ilaç değildir.', font=font('Inter-Medium.otf', 28), fill=(255, 255, 255, int(190 * a)), anchor='mm')
    im.alpha_composite(lay)

tmp = tempfile.mkdtemp(); n = 0
for name, frames in SHOTS:
    for f in range(frames):
        p = os.path.join(SRC, f'{name}_{f:04d}.png'); t = f / FPS
        im = Image.open(p).convert('RGBA').resize((W, H), Image.LANCZOS)
        for (s, a, b, txt) in CAP:
            if s == name and a <= t < b: caption(im, txt)
        if name == 'S5': card(im, min(1.0, max(0.0, (t - CARD_T0) / 0.5)))
        im.convert('RGB').save(os.path.join(tmp, f'{n:05d}.jpg'), quality=94); n += 1
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', os.path.join(tmp, '%05d.jpg'),
                '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '19', '-preset', 'slow', '-movflags', '+faststart', OUT], check=True)
print('ok', n, 'kare', OUT)
