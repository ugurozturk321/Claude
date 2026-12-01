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
    clip=f'{B}/klip/k{n:02d}.mp4';o=f'{TMP}/s{n:02d}.mp4'
    vf=(f"[0:v]fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},tpad=stop_mode=clone:stop_duration=2,setpts=PTS-STARTPTS[v];[v][1:v]overlay=0:0,format=yuv420p")
    subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-i',clip,'-i',cap,'-filter_complex',vf,'-frames:v',str(fr),'-an','-c:v','libx264','-preset','veryfast','-crf','18',o],check=True)
    lst.write(f"file '{o}'\n")
lst.close()
subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',f'{TMP}/liste.txt','-i',B+'/ses/komsum.mp3',
    '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1','-shortest',OUT+'/komsum_v3.mp4'],check=True)
print('ok')
