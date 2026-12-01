# Kızımın Düğünü — şarkılı, hızlı kurgu: satır zamanları + klipleri ~1.3 sn planlara böl + Limforia altyazı
import json,re,difflib,subprocess,os
from PIL import Image,ImageDraw,ImageFont
D='/home/user/Claude/dengen/dugun'; S=D+'/sarki'; O=S+'/kurgu'; T=O+'/tmp'; os.makedirs(T,exist_ok=True)
ESKI='/home/user/Claude/dengen/klipler'
W,H,FPS=1080,1920,30
SONG=S+'/dugun_sarki.mp3'; END=184.44
lines=[l for l in open(S+'/sozler.txt').read().split('\n') if l]
# --- satır başlangıçları
def norm(w): return re.sub(r"[^a-zçğıöşü0-9]","",w.lower().replace('i̇','i'))
segs=json.load(open(S+'/kelimeler.json'))
Wd=[(a,b,norm(t)) for s in segs for a,b,t in s['w'] if norm(t) and a>12]
Lw=[];own=[]
for i,l in enumerate(lines):
    for w in l.split():
        if norm(w): Lw.append(norm(w)); own.append(i)
sm=difflib.SequenceMatcher(None,Lw,[w for _,_,w in Wd],autojunk=False)
mp={}
for a,b,n in sm.get_matching_blocks():
    for k in range(n): mp[a+k]=b+k
st=[]
for i in range(len(lines)):
    m=[mp[j] for j,o in enumerate(own) if o==i and j in mp]
    st.append(Wd[m[0]][0] if len(m)>=1 else None)
st[0],st[1],st[2]=5.8,9.4,12.44
for i in range(len(st)):
    if st[i] is None:
        p=st[i-1]; n=next((st[j] for j in range(i+1,len(st)) if st[j] is not None),END); st[i]=(p+n)/2
for i in range(1,len(st)):
    if st[i]<=st[i-1]+0.6: st[i]=st[i-1]+0.6
# --- satır -> klipler
E=lambda s:f'{ESKI}/{s}'
C={1:['k01','k02'],2:['k02','k07'],3:['k01','k35'],4:['k02','k41'],5:['k03'],6:['k03','k36'],7:['k04'],8:['k19','k20'],
9:['k05'],10:['k06'],11:['k06','k08'],12:['k08'],13:['k06','k08'],14:['k07'],15:['k07'],16:['k07','k08'],17:['k08'],
18:['k09'],19:['k09'],20:['k09'],21:['k10'],22:['k11'],23:['k10'],24:['k11'],25:['k12'],26:['k12'],27:['k13'],28:['k13'],29:['k11'],
30:['k14'],31:['k14'],32:['k15'],33:['k15','k16'],34:['k16'],35:['k16'],36:['k17'],37:['k18'],38:['k19'],39:['k20'],40:['k21'],
41:['k21','k27'],42:['k20'],43:[E('s102')],44:[E('s102')],45:['k10','k06'],46:[E('s103')],47:[E('s103')],48:[E('s103')],49:[E('s103')],
50:['k27'],51:['k27'],52:[E('s112')],53:[E('s112'),'k29'],54:['k29'],55:['k29'],56:['k30'],57:['k30'],58:['k31'],59:['k31','k16'],
60:['k32'],61:['k32'],62:['k33'],63:['k34'],64:['k34'],65:['k35'],66:['k35'],67:['k36'],68:['k37'],69:['k38'],70:['k38'],
71:['k39'],72:['k39'],73:['k40'],74:['k41'],75:['k41'],76:['k42','k43'],77:['k44'],78:['k45'],79:['k45','k03'],80:['k47'],81:['k47'],82:[E('s141')]}
def path(c): return c+'.mp4' if c.startswith('/') else f'{D}/klip/{c}.mp4'
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
DUR={}; OFF={}
URUN={43,44,46,47,48,49,52,53,82}
F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf',40)
def cap(i,txt):
    p=f'{T}/c{i:02d}.png'
    if os.path.exists(p): return p
    im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
    ws=txt.split();ls=[];cur=''
    for w in ws:
        c=(cur+' '+w).strip()
        if F.getlength(c)<=820: cur=c
        else: ls.append(cur);cur=w
    ls.append(cur);lh=50;tw=max(F.getlength(l) for l in ls);th=lh*len(ls)
    cx,cy=W/2,(H*0.82 if i in URUN else H*0.64)
    d.rounded_rectangle([cx-tw/2-30,cy-th/2-18,cx+tw/2+30,cy+th/2+18],radius=22,fill=(255,255,255,255))
    for k,l in enumerate(ls): d.text((cx-F.getlength(l)/2,cy-th/2+k*lh+4),l,font=F,fill=(0,0,0,255))
    im.save(p);return p
# --- planlar
shots=[]  # (clip, start, len, zoom, caption_index)
# giriş: 0 -> st[0]
shots.append(('k01',0.0,st[0],1.0,None))
for i,l in enumerate(lines,1):
    a=st[i-1]; b=st[i] if i<len(lines) else END
    d=b-a; n=max(1,round(d/1.35)); L=d/n
    cl=C[i]
    for k in range(n):
        c=cl[k%len(cl)]; f=path(c)
        if f not in DUR: DUR[f]=dur(f); OFF[f]=0.0
        s=OFF[f]
        if s+L>DUR[f]-0.1: s=max(0,(s+L)%max(0.5,DUR[f]-L-0.1)) if DUR[f]>L+0.2 else 0.0
        OFF[f]=s+L
        z=1.0 if k%2==0 else 1.22
        shots.append((c,s,L,z,i))
# --- render
lst=open(f'{T}/liste.txt','w'); cum=0.0; prev=0
for j,(c,s,L,z,ci) in enumerate(shots):
    cum+=L; fr=round(cum*FPS)-prev; prev+=fr
    o=f'{T}/p{j:03d}.mp4'
    vf=(f"[0:v]trim=start={s:.3f},setpts=PTS-STARTPTS,fps={FPS},scale={int(W*z)}:{int(H*z)}:force_original_aspect_ratio=increase,"
        f"crop={W}:{H}:(iw-{W})/2:(ih-{H})/3,tpad=stop_mode=clone:stop_duration=3,format=yuva420p[v]")
    if ci: vf+=f";[v][1:v]overlay=0:0,format=yuv420p"
    else: vf=vf.replace('format=yuva420p[v]','format=yuv420p')
    cmd=['ffmpeg','-nostdin','-loglevel','error','-y','-i',path(c)]+(['-i',cap(ci,lines[ci-1])] if ci else [])+['-filter_complex',vf,'-frames:v',str(fr),'-an','-c:v','libx264','-preset','veryfast','-crf','19',o]
    subprocess.run(cmd,check=True); lst.write(f"file '{o}'\n")
lst.close()
subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-y','-f','concat','-safe','0','-i',f'{T}/liste.txt','-i',SONG,'-map','0:v','-map','1:a',
 '-c:v','libx264','-preset','slow','-crf','23','-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1','-movflags','+faststart','-shortest',O+'/kizimin_dugunu_sarkili.mp4'],check=True)
json.dump({'satir_baslangic':st,'plan_sayisi':len(shots)},open(O+'/zamanlama.json','w'))
print('planlar',len(shots),'ort',round(END/len(shots),2))
