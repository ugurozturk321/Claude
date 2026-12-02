# Hook kurgusu: klipleri kırpar, 1080x1920 yapar, Limforia tarzı altyazı ekler, birleştirir.
# Kullanım: python3 hook_kurgu.py  (klipler ../klipler, çıktı ../bayram_hook.mp4)
import os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(D, '..', 'klipler')
W, H = 1080, 1920
FONT = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 44)
PLAN = [  # (klip, başlangıç, bitiş, altyazı)
    ('h01', 0.6, 2.1, 'Menopozu bana doktor söylemedi,'),
    ('h02', 0.5, 2.0, 'bayram sofrasında,'),
    ('h03', 1.0, 2.2, 'bütün akrabalarımın önünde'),
    ('s02a_gulten', 0.0, 1.5, 'görümcem söyledi.'),
    ('h05', 1.0, 3.0, '"Aaa yenge, menopoza mı girdin sen?'),
    ('s02a_gulten', 2.6, 4.0, 'Ben hiç böyle olmadım valla."'),
    ('h07', 1.5, 2.7, 'Herkes güldü.'),
    ('s02b_kemal', 0.8, 2.3, 'Eşim tabağına baktı.'),
    ('h09', 1.3, 2.5, ''),
    ('h10', 0.8, 2.3, 'Mutfağa kaçtım.'),
    ('h11', 0.5, 2.0, 'Suyu bileklerime tuttum.'),
    ('s03', 1.0, 2.5, 'Kızgındım,'),
    ('s03', 3.4, 5.0, 'çünkü Gülten haklıydı.'),
]
def altyazi(text, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if text:
        tw = d.textlength(text, font=FONT); pw, ph = tw + 56, 80; x0, y0 = (W - pw) / 2, H * 0.72
        d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], 22, fill=(255, 255, 255, 245))
        d.text((W / 2, y0 + ph / 2), text, font=FONT, fill=(20, 20, 24), anchor='mm')
    im.save(path)
tmp = tempfile.mkdtemp(); parts = []
for i, (k, a, b, t) in enumerate(PLAN):
    png = os.path.join(tmp, f'{i}.png'); altyazi(t, png); out = os.path.join(tmp, f'{i:02d}.mp4')
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(a), '-to', str(b), '-i', os.path.join(K, k + '.mp4'), '-i', png,
        '-filter_complex', f'[0:v]scale={W}:{H}:flags=lanczos,fps=30,setsar=1[v];[v][1:v]overlay=0:0',
        '-an', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
    parts.append(out)
lst = os.path.join(tmp, 'l.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
OUT = os.path.join(D, '..', 'bayram_hook.mp4')
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', OUT], check=True)
print('ok', OUT)
