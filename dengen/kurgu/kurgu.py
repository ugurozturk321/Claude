#!/usr/bin/env python3
"""Dengen kaba kurgu: sahneleri şarkı pencerelerine oturtur, altyazı ve yazıları ekler."""
import subprocess, os, sys
K = "/home/user/Claude/dengen/klipler"
O = "/home/user/Claude/dengen/kurgu"
SONG = "/home/user/Claude/dengen/dengen_sarki_kesik.mp3"
END = 134.28
# (başlangıç, bitiş, [(dosya, kaynak giriş sn, hedef süre veya None)])
PLAN = [
 (0.0, 8.0,   [("k01a",0,None),("k01b",0,None),("k01c",0,None)]),
 (8.0, 15.0,  [("s021",0,2.4),("s022",0,2.0),("s023",1.2,None)]),
 (15.0, 20.0, [("s031",0,None)]),
 (20.0, 28.5, [("s041",0,2.6),("s042",0,2.4),("s043",0,None)]),
 (28.5, 37.7, [("s051",0,None),("s052",0,None),("s053",0,None)]),
 (37.7, 44.8, [("s061",0,None),("s062",0,None),("s063",0,None)]),
 (44.8, 53.4, [("s071",0,None),("s072",0,None),("s073",0,None)]),
 (53.4, 59.5, [("s081",0,None),("s082",0,None)]),
 (59.5, 68.3, [("s091",0,None),("s092",0,None),("s093",0,None)]),
 (68.3, 81.8, [("s101",0,None),("s102",1.4,None),("s103",0.8,None)]),
 (81.8, 93.2, [("s111",0,None),("s113",0,1.6),("s112",0,None),("s113",1.6,None),("s114",0,None)]),
 (93.2, 107.7,[("s121",0,2.5),("s122",0,None),("s123",0,None),("s124",0,None)]),
 (107.7,122.6,[("s131",0,None),("s132",0,None),("s133",0,None),("s134",0,None)]),
 (122.6,END,  [("s141",0,None),("s142",0,None),("s143",0,None)]),
]
def dur(f):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{K}/{f}.mp4"]))
parts=[]
for a,b,shots in PLAN:
    win=b-a
    avail=[(f,i,(t if t else dur(f)-i-0.05)) for f,i,t in shots]
    fixed=sum(t for (f,i,t),(_,_,tt) in zip(avail,shots) if tt)
    free=[x for x,s in zip(avail,shots) if not s[2]]
    freesum=sum(t for _,_,t in free)
    need=win-fixed
    scale=need/freesum if freesum else 1
    for (f,i,t),s in zip(avail,shots):
        out = t if s[2] else t*scale
        src = min(t, dur(f)-i-0.05) if s[2] else t
        speed = src/out if src>out*1.0 and not s[2] else 1.0
        # kısaltma: sondan kes; uzatma: yavaşlat (en fazla 1.25x)
        if s[2] or scale<=1:
            parts.append((f,i,out,1.0))
        else:
            parts.append((f,i,out,out/src))
tot=sum(p[2] for p in parts); print("toplam",round(tot,2))
lst=open(f"{O}/parca.txt","w")
cum=0.0
for n,(f,i,out,slow) in enumerate(parts):
    nf=round((cum+out)*30)-round(cum*30); cum+=out
    p=f"{O}/p{n:02d}.mp4"
    srclen=out/slow
    vf=f"trim=start={i}:duration={srclen+0.2:.3f},setpts=(PTS-STARTPTS)*{slow:.4f},scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p"
    subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",f"{K}/{f}.mp4","-vf",vf,"-an","-frames:v",str(nf),"-c:v","libx264","-preset","veryfast","-crf","18",p],check=True)
    lst.write(f"file '{p}'\n")
lst.close()
subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-f","concat","-safe","0","-i",f"{O}/parca.txt","-c","copy",f"{O}/goruntu.mp4"],check=True)
