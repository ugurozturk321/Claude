#!/usr/bin/env python3
"""Kızımın Düğünü kurgusu: seslendirme satırlarına klipleri oturtur, kelime kelime altyazı + etiketler ekler."""
import json,subprocess,re,difflib,os,wave,numpy as np
D="/home/user/Claude/dengen/dugun"; K=f"{D}/klip"; S=f"{D}/ses"; O=f"{D}/kurgu"; ESKI="/home/user/Claude/dengen/klipler"
FONT="/home/user/Claude/dengen/kurgu/font"
L=json.load(open(f"{D}/seslendirme.json"))['satirlar']
L[24]=("A",L[24][1].replace("Yelpazesi yetmiyordu.","Elindeki yelpaze yetmiyordu."))
# satır -> klipler (dosya, başlangıç sn, kırp: alt kısmı at)
C={1:["k01","k02"],2:["k03","k04"],3:["k05","k06"],4:["k07"],5:["k08"],6:["k09"],7:["k10","k11"],8:["k12","k13"],
9:["k14","k15"],10:["k16"],11:["k17"],12:["k18"],13:[("k19",0,1)],14:["k20",("k21",0,1)],15:["k10","k06"],
16:[(f"{ESKI}/s103",0.8,0),(f"{ESKI}/s113",0,0,0.9),"k20"],17:["k27"],18:[(f"{ESKI}/s112",0,0),("k29",0,1)],19:["k30","k31"],20:["k18"],
21:["k32","k33"],22:["k34"],23:["k35"],24:["k36"],25:["k37","k38","k39"],26:["k40"],27:["k41"],28:["k42"],29:["k43"],
30:["k44","k45"],31:[(f"{ESKI}/s141",0,0),"k47"]}
ETIKET=[(3,"NİŞAN"),(7,"DÜĞÜNE 6 HAFTA"),(19,"1. HAFTA"),(19.5,"10. GÜN"),(21,"4. HAFTA"),(22,"DÜĞÜN GECESİ")]
GAP=0.3
def dur(f): return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
def path(c): return c if c.startswith("/") else f"{K}/{c}"
# 1) ses: satırları birleştir
t=0.0; starts=[]; lst=open(f"{O}/ses.txt","w")
for i in range(1,32):
    d=dur(f"{S}/r{i:02d}.mp3"); starts.append((t,d))
    subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",f"{S}/r{i:02d}.mp3","-af",f"loudnorm=I=-18:TP=-2:LRA=7,apad=pad_dur={GAP},aresample=48000","-ac","2",f"{O}/a{i:02d}.wav"],check=True)
    lst.write(f"file '{O}/a{i:02d}.wav'\n"); t+=d+GAP
lst.close(); END_V=t; LOGO=2.5
subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-f","concat","-safe","0","-i",f"{O}/ses.txt","-af",f"apad=pad_dur={LOGO}","-c:a","pcm_s16le",f"{O}/ses.wav"],check=True)
# 2) görüntü: her satırın süresine klipleri yay
parts=[]; cum=0.0
for i in range(1,32):
    seg=starts[i-1][1]+GAP; cl=[(c+(None,))[:4] if isinstance(c,tuple) and len(c)==3 else (c if isinstance(c,tuple) else (c,0,0,None)) for c in C[i]]
    avail=[min(dur(path(c)+".mp4")-s-0.05, mx or 99) for c,s,_,mx in cl]; tot=sum(avail)
    speed=max(0.7,min(1.3,tot/seg))  # >1 hızlandır, <1 yavaşlat
    outs=[a/speed for a in avail]; scale=seg/sum(outs); outs=[o*scale for o in outs]
    for (c,s,crop,mx),o,a in zip(cl,outs,avail):
        srclen=min(a,o*speed); stretch=o/srclen
        nf=round((cum+o)*30)-round(cum*30); cum+=o
        vf=f"trim=start={s}:duration={srclen+(0.3 if not mx else 0):.3f},setpts=(PTS-STARTPTS)*{stretch:.4f},"
        vf+=("crop=iw:ih*0.52:0:ih*0.02," if crop else "")+"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,tpad=stop_mode=clone:stop_duration=5,format=yuv420p"
        p=f"{O}/p{len(parts):03d}.mp4"
        subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",path(c)+".mp4","-vf",vf,"-an","-frames:v",str(nf),"-c:v","libx264","-preset","veryfast","-crf","18",p],check=True)
        parts.append(p)
# logo kartı: son kare donar
nf=round((cum+LOGO)*30)-round(cum*30)
subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-f","lavfi","-i",f"color=c=0x1d1410:s=1080x1920:r=30:d={LOGO}","-frames:v",str(nf),"-c:v","libx264","-pix_fmt","yuv420p",f"{O}/plogo.mp4"],check=True)
parts.append(f"{O}/plogo.mp4")
open(f"{O}/parca.txt","w").write("".join(f"file '{p}'\n" for p in parts))
subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-f","concat","-safe","0","-i",f"{O}/parca.txt","-c","copy",f"{O}/goruntu.mp4"],check=True)
# 3) kelime zamanları (whisper) + doğru metin hizalama
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8')
def norm(s): return re.sub(r"[^\wçğıöşüâ]","",s.lower().replace("İ","i").replace("I","ı"))
def tru(s): return s.replace("i","İ").replace("ı","I").upper()
words=[]
for i,(k,txt) in enumerate(L,1):
    x0,d=starts[i-1]
    w=f"{O}/a{i:02d}.wav"; subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",f"{S}/r{i:02d}.mp3","-ac","1","-ar","16000",f"{O}/m.wav"])
    a=wave.open(f"{O}/m.wav"); x=np.frombuffer(a.readframes(a.getnframes()),dtype=np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(x,language='tr',word_timestamps=True)
    W=[(ww.start,ww.end,ww.word.strip()) for s_ in segs for ww in s_.words]
    exp=txt.replace("…","").split()
    sm=difflib.SequenceMatcher(None,[norm(e) for e in exp],[norm(w_[2]) for w_ in W],autojunk=False)
    tim=[None]*len(exp)
    for b in sm.get_matching_blocks():
        for j in range(b.size): tim[b.a+j]=W[b.b+j][:2]
    for j in range(len(exp)):
        if tim[j] is None:
            p=next((tim[q][1] for q in range(j-1,-1,-1) if tim[q]),0.0); nx=next((tim[q][0] for q in range(j+1,len(exp)) if tim[q]),d)
            tim[j]=(p,max(p+0.15,min(nx,p+0.4)))
    for j,e in enumerate(exp): words.append((x0+tim[j][0],x0+tim[j][1],e,i,k))
# 4) ASS
def T(s): s=max(0,s); return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"
Y,WH="&H003FD8FF","&H00FFFFFF"
ev=[]
# satır içinde 3 kelimelik parçalar
from itertools import groupby
for li,grp in groupby(words,key=lambda w:w[3]):
    g=list(grp); chunks=[]; cur=[]
    for w in g:
        if cur and (len(cur)>=3 or sum(len(c[2]) for c in cur)+len(w[2])>20 or cur[-1][2][-1] in ".?!:"): chunks.append(cur); cur=[]
        cur.append(w)
    if cur: chunks.append(cur)
    for ci,ch in enumerate(chunks):
        st=ch[0][0]; en=chunks[ci+1][0][0] if ci+1<len(chunks) else ch[-1][1]+0.3
        disp=[tru(w[2]) for w in ch]; col="&H00FFFFFF" if ch[0][4]=="A" else "&H00F0E6FF"
        for j,w in enumerate(ch):
            a=st if j==0 else w[0]; b=en if j==len(ch)-1 else ch[j+1][0]
            if b<=a: continue
            txt=" ".join((f"{{\\1c{Y}\\t(0,90,\\fscx112\\fscy112)\\t(90,200,\\fscx106\\fscy106)}}{x}{{\\1c{WH}\\fscx100\\fscy100}}" if q==j else x) for q,x in enumerate(disp))
            ev.append(f"Dialogue: 0,{T(a)},{T(b)},Soz,,0,0,0,,{{\\an5\\pos(540,1330)}}{txt}")
PILL="m 80 0 l 640 0 b 684 0 720 36 720 80 b 720 124 684 160 640 160 l 80 160 b 36 160 0 124 0 80 b 0 36 36 0 80 0"
for li,lab in ETIKET:
    if li==19.5:
        a=next(w[0] for w in words if w[3]==19 and w[2].lower().startswith("onuncu")); b=a+3.0
    else:
        a=starts[int(li)-1][0]; b=a+3.2
    if lab=="1. HAFTA": b=min(b,next(w[0] for w in words if w[3]==19 and w[2].lower().startswith("onuncu")))
    pop="\\fscx60\\fscy60\\t(0,160,\\fscx108\\fscy108)\\t(160,260,\\fscx100\\fscy100)\\fad(80,200)"
    ev.append(f"Dialogue: 2,{T(a)},{T(b)},Pill,,0,0,0,,{{\\an5\\pos(540,300)\\p1\\bord0\\shad4\\1c&H005DC9F4&{pop}}}{PILL}")
    ev.append(f"Dialogue: 3,{T(a)},{T(b)},Hafta,,0,0,0,,{{\\an5\\pos(540,304){pop}}}{lab}")
ev.append(f"Dialogue: 4,{T(END_V)},{T(END_V+LOGO)},Logo,,0,0,0,,{{\\an5\\pos(540,880)\\fad(300,0)}}DENGEN")
ev.append(f"Dialogue: 4,{T(END_V)},{T(END_V+LOGO)},Alt,,0,0,0,,{{\\an5\\pos(540,1010)\\fad(400,0)}}dengen.com.tr  ·  3 alana 1 hediye")
ev.append(f"Dialogue: 4,{T(starts[30][0])},{T(END_V+LOGO)},Ibare,,0,0,0,,{{\\an2\\pos(540,1840)\\fad(250,0)}}Takviye edici gıdadır, ilaç değildir.")
head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Soz,Montserrat XB,92,&H00FFFFFF,&H00FFFFFF,&H00141414,&H64000000,0,0,0,0,100,100,1,0,1,7,4,5,60,60,0,1
Style: Pill,Montserrat XB,10,&H005DC9F4,&H005DC9F4,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,0,4,5,0,0,0,1
Style: Hafta,Montserrat XB,78,&H0012243A,&H0012243A,&H00000000,&H00000000,0,0,0,0,100,100,3,0,1,0,0,5,0,0,0,1
Style: Logo,Montserrat XB,150,&H005DC9F4,&H005DC9F4,&H00000000,&H00000000,0,0,0,0,100,100,12,0,1,0,0,5,0,0,0,1
Style: Alt,Montserrat XB,46,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,5,0,0,0,1
Style: Ibare,Montserrat XB,40,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,2,1,2,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(f"{O}/altyazi.ass","w").write(head+"\n".join(ev)+"\n")
subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",f"{O}/goruntu.mp4","-i",f"{O}/ses.wav","-vf",f"ass={O}/altyazi.ass:fontsdir={FONT}",
 "-map","0:v","-map","1:a","-c:v","libx264","-preset","medium","-crf","23","-maxrate","6M","-bufsize","12M","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",f"{O}/dengen_dugun_v2.mp4"],check=True)
print("bitti", round(END_V+LOGO,2))
