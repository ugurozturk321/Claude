#!/usr/bin/env python3
"""Dengen altyazı v2: Montserrat ExtraBold, 2-3 kelimelik parçalar, aktif kelime sarı + pop,
yuvarlak hafta etiketleri, yasal ibare. Kelime zamanları whisper'dan (kelimeler.json) hizalanır."""
import json, re, difflib
from altyazi import L  # düzeltilmiş söz satırları (başlangıç|bitiş|metin)
W = json.load(open("kelimeler.json"))
def norm(s): return re.sub(r"[^\wçğıöşüâî]", "", s.lower().replace("İ","i").replace("I","ı"))
def tr_upper(s): return s.replace("i","İ").replace("ı","I").upper()
lines=[]
for ln in L.splitlines():
    a,b,txt=ln.split("|"); lines.append((float(a),float(b),txt.replace('"',"").replace(":","").split()))
lyr=[(li,w) for li,(_,_,ws) in enumerate(lines) for w in ws]
sm=difflib.SequenceMatcher(None,[norm(w) for _,w in lyr],[norm(x[2]) for x in W],autojunk=False)
tim=[None]*len(lyr)
for blk in sm.get_matching_blocks():
    for k in range(blk.size): tim[blk.a+k]=(W[blk.b+k][0],W[blk.b+k][1])
# eşleşmeyenler: satır sınırları içinde enterpolasyon
for li,(a,b,ws) in enumerate(lines):
    idx=[i for i,(l,_) in enumerate(lyr) if l==li]
    for j,i in enumerate(idx):
        if tim[i] and not (a-1.0<=tim[i][0]<=b+1.0): tim[i]=None
    for j,i in enumerate(idx):
        if tim[i] is None:
            prev=next((tim[k][1] for k in reversed(idx[:j]) if tim[k]),a)
            nxt=next((tim[k][0] for k in idx[j+1:] if tim[k]),b)
            gap=[k for k in idx[j:] if tim[k] is None]; n=0
            for k in idx[j:]:
                if tim[k] is None: n+=1
                else: break
            step=(nxt-prev)/n if n else 0.3
            for m in range(n): tim[idx[j+m]]=(prev+m*step,prev+(m+1)*step)
# parçalara böl: satır içinde en fazla 3 kelime / 20 karakter
chunks=[]
for li,_ in enumerate(lines):
    idx=[i for i,(l,_) in enumerate(lyr) if l==li]; cur=[]
    for i in idx:
        if cur and (len(cur)>=3 or sum(len(lyr[k][1]) for k in cur)+len(lyr[i][1])>20): chunks.append(cur); cur=[]
        cur.append(i)
    if cur: chunks.append(cur)
def t(s):
    s=max(0,s); return f"{int(s//3600)}:{int(s%3600//60):02d}:{s%60:05.2f}"
Y,WH="&H003FD8FF","&H00FFFFFF"
ev=[]
for c,ch in enumerate(chunks):
    st=tim[ch[0]][0]; en=tim[ch[-1]][1]+0.35
    if c+1<len(chunks): en=min(en+0.4, tim[chunks[c+1][0]][0])
    words=[tr_upper(lyr[i][1]) for i in ch]
    for j,i in enumerate(ch):
        a=st if j==0 else tim[i][0]
        b=en if j==len(ch)-1 else tim[ch[j+1]][0]
        if b<=a: continue
        parts=[]
        for k,w in enumerate(words):
            if k==j: parts.append(f"{{\\1c{Y}\\t(0,90,\\fscx112\\fscy112)\\t(90,200,\\fscx106\\fscy106)}}{w}{{\\1c{WH}\\fscx100\\fscy100}}")
            else: parts.append(w)
        intro="\\fad(60,0)\\t(0,120,\\fscx100\\fscy100)" if j==0 else ""
        start_scale="\\fscx92\\fscy92" if j==0 else ""
        ev.append(f"Dialogue: 0,{t(a)},{t(b)},Soz,,0,0,0,,{{\\an5\\pos(540,1330){start_scale}{intro}}}"+" ".join(parts))
PILL="m 80 0 l 560 0 b 604 0 640 36 640 80 b 640 124 604 160 560 160 l 80 160 b 36 160 0 124 0 80 b 0 36 36 0 80 0"
for a,b,h in [(93.2,95.7,"1. HAFTA"),(95.7,99.7,"2. HAFTA"),(99.7,103.7,"4. HAFTA"),(103.7,107.7,"6. HAFTA")]:
    pop="\\fscx60\\fscy60\\t(0,160,\\fscx108\\fscy108)\\t(160,260,\\fscx100\\fscy100)\\fad(80,120)"
    ev.append(f"Dialogue: 2,{t(a)},{t(b)},Pill,,0,0,0,,{{\\an5\\pos(540,300)\\p1\\bord0\\shad4\\4a&H90&\\1c&H005DC9F4&{pop}}}{PILL}")
    ev.append(f"Dialogue: 3,{t(a)},{t(b)},Hafta,,0,0,0,,{{\\an5\\pos(540,304){pop}}}{h}")
ev.append(f"Dialogue: 1,{t(130.9)},{t(134.28)},Ibare,,0,0,0,,{{\\an2\\pos(540,1840)\\fad(250,0)}}Takviye edici gıdadır, ilaç değildir.")
head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Soz,Montserrat XB,100,&H00FFFFFF,&H00FFFFFF,&H00141414,&H64000000,0,0,0,0,100,100,1,0,1,7,4,5,60,60,0,1
Style: Pill,Montserrat XB,10,&H005DC9F4,&H005DC9F4,&H00000000,&H90000000,0,0,0,0,100,100,0,0,1,0,4,5,0,0,0,1
Style: Hafta,Montserrat XB,92,&H0012243A,&H0012243A,&H00000000,&H00000000,0,0,0,0,100,100,3,0,1,0,0,5,0,0,0,1
Style: Ibare,Montserrat XB,42,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,2,1,2,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open("altyazi_v2.ass","w").write(head+"\n".join(ev)+"\n")
print(len(chunks),"parça", len(ev),"olay")
