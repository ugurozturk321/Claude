# Komşum birebir kurgu: plan görselleri + yavaş zoom + Limforia tarzı altyazı + şarkı
import json, subprocess, os, math
from PIL import Image, ImageDraw, ImageFont
B='/home/user/Claude/dengen/komsum/birebir'
OUT=B+'/kurgu'; TMP=OUT+'/tmp'; os.makedirs(TMP,exist_ok=True)
W,H,FPS=1080,1920,30
F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf',40)
z=json.load(open(B+'/zamanlama.json'))['planlar']
# satırı planlara böl: yarım cümle mantığı
from collections import OrderedDict
grp=OrderedDict()
for n,a,b,s in z: grp.setdefault((s,round(z[[x[0] for x in z].index(n)][1],0) if False else s),[]).append(n)
parcalar={}
satir_planlari={}
for n,a,b,s in z: satir_planlari.setdefault(s,[]).append(n)
for s,ns in satir_planlari.items():
    w=s.split(); k=len(ns)
    for i,n in enumerate(ns):
        parcalar[n]=s  # Limforia: satırın tamamı her planda
def wrap(t,maxw=820):
    words=t.split();lines=[];cur=''
    for w in words:
        c=(cur+' '+w).strip()
        if F.getlength(c)<=maxw: cur=c
        else: lines.append(cur);cur=w
    if cur: lines.append(cur)
    return lines
URUN={39,40,42,44,60,61,63}
def caption(n,txt):
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    ls=wrap(txt);lh=50
    tw=max(F.getlength(l) for l in ls);th=lh*len(ls)
    px,py=30,18;cx,cy=W/2,(H*0.84 if n in URUN else H*0.64)
    d.rounded_rectangle([cx-tw/2-px,cy-th/2-py,cx+tw/2+px,cy+th/2+py],radius=22,fill=(255,255,255,255))
    for i,l in enumerate(ls):
        d.text((cx-F.getlength(l)/2,cy-th/2+i*lh+4),l,font=F,fill=(0,0,0,255))
    p=f'{TMP}/c{n:02d}.png';im.save(p);return p
# toplam kare sayıları (kayma olmasın)
segs=[];prev=0
for n,a,b,s in z:
    e=round(b*FPS);segs.append((n,e-prev));prev=e
lst=open(f'{TMP}/liste.txt','w')
for (n,fr),(_,a,b,s) in zip(segs,z):
    cap=caption(n,parcalar[n])
    img=f'{B}/plan/p{n:02d}.png';o=f'{TMP}/s{n:02d}.mp4'
    # dolduracak şekilde ölçekle, sonra yavaş zoom (1.0 -> 1.08)
    vf=(f"scale={W*2}:{H*2}:force_original_aspect_ratio=increase,crop={W*2}:{H*2},"
        f"zoompan=z='1+0.08*on/{max(fr,1)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s={W}x{H}:fps={FPS}[v];[v][1:v]overlay=0:0,format=yuv420p")
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-loop','1','-i',img,'-i',cap,'-filter_complex',vf,'-frames:v',str(fr),'-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','19',o],check=True)
    lst.write(f"file '{o}'\n")
lst.close()
subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',f'{TMP}/liste.txt','-i',B+'/ses/komsum.mp3',
    '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1','-shortest',OUT+'/komsum_taslak_v2.mp4'],check=True)
print('ok')
