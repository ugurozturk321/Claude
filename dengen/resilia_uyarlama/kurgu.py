# Resilia reklamının Dengen/Türkçe uyarlaması.
# - Orijinal karelerdeki İngilizce altyazıları her karede inpaint ile siler
# - Ürün ve mekanizma planlarını Dengen görselleri / Blender planları / hikâyedeki başka planlarla değiştirir
# - "ONE YEAR LATER..." yazısını "BİR YIL SONRA..." yapar
# - Türkçe replikleri müzikle birleştirir, aynı stilde Türkçe altyazı basar
# Kullanım: python3 kurgu.py <orijinal.mp4> <cikti.mp4>
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1:3]
D = os.path.dirname(os.path.abspath(__file__))
SCR = '/tmp/claude-0/-home-user-Claude/9c49373a-c715-5639-9f70-8af4efb1438c/scratchpad'
BLEND = f'{SCR}/blender_kare'
MUZIK = f'{SCR}/resilia/ayrik/htdemucs/ses_st/no_vocals.wav'
W, H, FPS = 720, 1280, 24
NF = 4817 + 14   # orijinal 4817 kare + son replik bitsin diye ~0,6 sn son kare
fr = lambda t: int(round(t * FPS))

FK = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 34)
FN = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 16)
FS = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 46)

# ---------- plan değişimleri (çıkış zamanı → kaynak) ----------
R = [   # yalnızca ürünün göründüğü planlar değişir; diğer bütün sahneler orijinal
    (129.46, 132.00, ('still', 'd57', 1)),
    (132.00, 134.79, ('still', 'd58', 1)),
    (177.50, 181.21, ('still', 'd81', 1)),          # poşetin çantadan çıktığı an dahil
    (182.79, 189.12, ('still', 'd83', 1)),
    (189.12, 190.79, ('still', 'kart', 1)),
    (190.79, 193.29, ('still', 'd83', -1)),
    (193.29, 195.92, ('still', 'd86', 1)),
    (195.92, 198.33, ('still', 'd87', 1)),
]
segs = []; t = 0.0
for a, b, s in R:
    if a > t: segs.append((t, a, ('orig', [(t, a)])))
    segs.append((a, b, s)); t = b
segs.append((t, NF / FPS, ('orig', [(t, NF / FPS)])))

# ---------- yardımcılar ----------
def akis(t0, n):
    """Orijinalden n kareyi tek tek okur (belleğe hepsini almaz)."""
    pr = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-ss', f'{t0:.4f}', '-i', SRC, '-frames:v', str(n),
                           '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    son = None; k = 0
    while k < n:
        buf = pr.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: break
        son = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy(); k += 1; yield son
    pr.stdout.close(); pr.wait()
    while k < n: k += 1; yield son

def oku(t0, n):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{t0:.4f}', '-i', SRC, '-frames:v', str(n),
                          '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(a) < n: a = np.concatenate([a, np.repeat(a[-1:], n - len(a), 0)])
    return a

def altyazi_sil(a):
    b = a[884:942].astype(int); B, G, Rr = b[:, :, 0], b[:, :, 1], b[:, :, 2]
    m = (((np.minimum(np.minimum(B, G), Rr) > 200) & (np.abs(Rr - B) < 40)) | ((Rr > 200) & (G > 170) & (B < 120)))
    m = (m * 255).astype(np.uint8)
    if m.sum() == 0: return a
    m = cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 15), np.uint8)), np.ones((9, 9), np.uint8))
    full = np.zeros((H, W), np.uint8); full[884:942] = m
    return cv2.inpaint(a, full, 7, cv2.INPAINT_TELEA)

def baslik_degistir(a):
    """ONE YEAR LATER... yazısını siler, aynı opaklıkta BİR YIL SONRA... yazar."""
    b = a[590:675, 60:670]; m = (b.min(axis=2) > 175).astype(np.uint8) * 255
    yog = m.sum() / 255
    if yog < 50: return a
    m = cv2.dilate(m, np.ones((7, 7), np.uint8))
    full = np.zeros((H, W), np.uint8); full[590:675, 60:670] = m
    a = cv2.inpaint(a, full, 6, cv2.INPAINT_TELEA)
    alfa = min(1.0, yog / 5500)
    im = Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGR2RGB)).convert('RGBA')
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((W / 2, 632), 'BİR YIL SONRA...', font=FS, fill=(255, 255, 255, int(255 * alfa)), anchor='mm')
    im.alpha_composite(lay)
    return cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR)

def sigdir(im):
    im = im.convert('RGB'); r = W / H
    if im.width / im.height > r:
        nw = int(im.height * r); x = (im.width - nw) // 2; im = im.crop((x, 0, x + nw, im.height))
    else:
        nh = int(im.width / r); y = (im.height - nh) // 2; im = im.crop((0, y, im.width, y + nh))
    return im

def kart():
    """'30 gün' sayfasının yerine Dengen teklif kartı."""
    im = Image.new('RGB', (W, H), (247, 243, 236)); d = ImageDraw.Draw(im)
    urun = sigdir(Image.open('/home/user/Claude/dengen/urun/sise_kutu.jpg')).resize((520, 925))
    urun = urun.crop((0, 120, 520, 760)); im.paste(urun, (100, 250))
    F1 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 64)
    d.text((W / 2, 150), 'DENGEN', font=F1, fill=(40, 36, 32), anchor='mm')
    d.text((W / 2, 210), 'Bitkisel damla · hormonsuz', font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 28), fill=(90, 84, 76), anchor='mm')
    d.rounded_rectangle([90, 925, 630, 1035], 24, fill=(31, 122, 77))
    d.text((W / 2, 980), '3 ALANA 1 HEDİYE', font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 50), fill='white', anchor='mm')
    d.text((W / 2, 1090), 'dengen.com.tr', font=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 40), fill=(40, 36, 32), anchor='mm')
    return im

STILL = {k: sigdir(Image.open(f'{SCR}/resilia/urun/{k}.png')).resize((W, H), Image.LANCZOS) for k in ['d57', 'd58', 'd81', 'd83', 'd86', 'd87']}
STILL['kart'] = kart()

def kenburns(im, n, yon):
    out = []
    for i in range(n):
        z = 1.0 + 0.07 * (i / max(1, n - 1) if yon > 0 else 1 - i / max(1, n - 1))
        cw, ch = W / z, H / z; x, y = (W - cw) / 2, (H - ch) / 2
        f = im.resize((W, H), Image.LANCZOS, box=(x, y, x + cw, y + ch))
        out.append(cv2.cvtColor(np.asarray(f), cv2.COLOR_RGB2BGR))
    return out

def blender(shot, f0, f1, n):
    out = []
    for i in range(n):
        k = int(f0 + (f1 - f0) * i / n)
        im = cv2.imread(f'{BLEND}/{shot}_{k:04d}.png')
        out.append(cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4))
    return out

# ---------- ses yerleşimi ----------
dy = json.load(open(f'{D}/diyalog.json'))
def sure(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
satir = dy['satirlar']; yer = []; son = 0.0
for k, (i, a, b, s, txt) in enumerate(satir):
    f = f'{D}/tts/s{i}.mp3'; du = sure(f)
    bas = max(a, son + 0.06)
    nxt = satir[k + 1][1] if k + 1 < len(satir) else NF / FPS - 0.05
    uygun = nxt - bas + (0.25 if k + 1 < len(satir) else 0)
    tempo = 1.0 if du <= uygun else min(du / uygun, 1.25)
    yer.append((i, bas, du / tempo, tempo, txt, f)); son = bas + du / tempo
json.dump([y[:5] for y in yer], open(f'{D}/yerlesim.json', 'w'), ensure_ascii=False, indent=0)

# ---------- altyazı parçaları ----------
def tr_ust(s): return s.replace('i', 'İ').replace('ı', 'I').upper()
parcalar = []
for i, bas, du, tempo, txt, f in yer:
    kel = txt.split(); gr = []; cur = []
    for w in kel:
        cur.append(w)
        if len(cur) == 3 or w[-1] in '.,?!…': gr.append(cur); cur = []
    if cur: gr.append(cur)
    top = sum(len(' '.join(g)) for g in gr); t = bas
    for g in gr:
        dd = du * len(' '.join(g)) / top; parcalar.append((t, t + dd, g)); t += dd

def altyazi_resmi(g):
    im = Image.new('RGBA', (W, 80), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    kel = [tr_ust(w) for w in g]
    vurgu = max(range(len(kel)), key=lambda j: len(kel[j].strip('.,?!…')))
    bos = d.textlength(' ', font=FK); gen = sum(d.textlength(w, font=FK) for w in kel) + bos * (len(kel) - 1)
    x = (W - gen) / 2
    for j, w in enumerate(kel):
        renk = (255, 224, 0) if j == vurgu and len(w) > 3 else (255, 255, 255)
        d.text((x, 40), w, font=FK, fill=renk, anchor='lm', stroke_width=4, stroke_fill=(0, 0, 0))
        x += d.textlength(w, font=FK) + bos
    return im
ALT = [(a, b, altyazi_resmi(g)) for a, b, g in parcalar]
NOT = Image.new('RGBA', (W, 40), (0, 0, 0, 0))
ImageDraw.Draw(NOT).text((W / 2, 20), 'Canlandırmadır · Takviye edici gıdadır, ilaç değildir.', font=FN, fill=(255, 255, 255, 215), anchor='mm', stroke_width=1, stroke_fill=(0, 0, 0, 160))

def yaz(fb, gi):
    t = gi / FPS
    im = Image.fromarray(cv2.cvtColor(fb, cv2.COLOR_BGR2RGB)).convert('RGBA')
    for a, b, a_im in ALT:
        if a <= t < b: im.alpha_composite(a_im, (0, 873)); break
    im.alpha_composite(NOT, (0, 1222))
    return cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR)

# ---------- görüntü ----------
sessiz = f'{D}/_sessiz.mp4'
enc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', sessiz], stdin=subprocess.PIPE)
gi = 0
for a, b, s in segs:
    n = fr(b) - fr(a)
    if n <= 0: continue
    if s[0] == 'orig':
        def gen():
            for st, e in s[1]:
                yield from akis(st, fr(e) - fr(st))
        def isle(g0=gi):
            j = 0
            for k in gen():
                if j >= n: break
                k = altyazi_sil(k)
                if 134.79 <= (g0 + j) / FPS < 137.75: k = baslik_degistir(k)
                j += 1; yield k
        kare = isle()
    elif s[0] == 'blender': kare = blender(s[1], s[2], s[3], n)
    else: kare = kenburns(STILL[s[1]], n, s[2])
    for k in kare:
        enc.stdin.write(yaz(k, gi).tobytes()); gi += 1
    print(f'{a:7.2f}-{b:7.2f} {s[0]:8s} {n} kare', flush=True)
enc.stdin.close(); enc.wait()

# ---------- ses ----------
SR = 44100
def pcm(args):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error'] + args + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
mix = np.zeros((int(NF / FPS * SR) + SR, 2), np.float32)
m = pcm(['-i', MUZIK]) * 0.85; mix[:len(m)] += m[:len(mix)]
for i, bas, du, tempo, txt, f in yer:
    v = pcm(['-i', f] + (['-af', f'atempo={tempo:.4f}'] if tempo > 1.001 else []))
    s0 = int(bas * SR); mix[s0:s0 + len(v)] += v[:len(mix) - s0] * 1.0
mix /= max(1.0, np.abs(mix).max() / 0.95)
mix = mix[:int(NF / FPS * SR)]
ses = f'{D}/_ses.wav'
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', ses], input=mix.tobytes(), check=True)
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', sessiz, '-i', ses, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], check=True)
os.remove(sessiz); os.remove(ses)
print('ok', OUT)
