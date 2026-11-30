#!/usr/bin/env python3
"""Dengen altyazı (karaoke ASS) + hafta yazıları + yasal ibare."""
L = """0.07|3.6|Kocam gece yorganı kaldırdı
3.6|5.89|Yüzündeki ifadeyi gördüm,
6.03|7.4|saklayamadan
7.97|9.63|Ne o bir şey dedi,
10.01|10.9|ne de ben, ama
10.9|12.6|ikimiz de biliyorduk:
12.6|15.23|25 yıl aynı yastıkta
15.77|17.6|O hâlâ karanlıkta
17.6|19.45|bana uzanırdı
20.05|21.77|Ben "yorgunum" deyip
22.15|23.9|sırtımı döndüm
23.9|25.81|O naz sandı,
26.01|27.61|ben saklanıyordum
28.63|30.3|O koku aklımdan
30.3|32.07|hiç çıkmıyordu
32.85|34.6|Öğlen olmadan
34.6|37.2|kendimden alıyordum
37.2|38.9|Günde iki duş,
38.9|40.31|yatmadan bir daha
40.85|42.6|Kurulan, kokla,
42.6|44.79|yine kontrol et
44.79|46.93|Deodorant, pudra,
47.09|48.0|pahalı losyon,
48.0|49.35|buzlu su, vantilatör,
49.41|50.2|bitki çayı
50.2|51.15|İki gün geçti,
51.41|52.6|daha beter geldi
52.6|55.0|Çünkü sorun içerideydi
55.0|57.8|Asıl ölen şey bizdik
57.8|59.44|Ayrı yorgan,
59.52|62.5|sessiz kahvaltı
62.5|64.72|Onu özlüyorum,
65.38|67.8|kendimi de özlüyorum
68.32|71.0|Bir gece telefonda bir kadın dedi:
71.0|72.9|"O ter, o koku
72.9|74.44|sıcak basmasından
74.44|75.8|Yıkamakla geçmez,
75.8|77.4|içeriden destek ister"
77.4|79.0|Karayılan otu, adaçayı,
79.06|81.14|melisa, magnezyum, B6
81.84|84.52|Tek şişede: Dengen
85.14|87.84|Sabah 15, akşam 15 damla
87.84|90.2|Hormonsuz, şekersiz, alkolsüz
90.2|91.9|Bir bardak suya,
91.9|93.2|kimse bilmeden
93.2|95.72|Birinci hafta pek fark etmedim
95.72|97.9|İkinci hafta bir gün bitti,
97.9|99.5|kendimi koklamadan
100.14|101.9|Dördüncü hafta çarşaf
101.9|104.22|sabaha kadar kuru
104.54|105.7|Altıncı hafta
105.7|107.72|yorganı o kaldırdı
107.72|109.46|Bu sefer
110.86|112.3|saklanmadım
112.3|115.7|Sarıldı, "İşte buradasın" dedi
116.46|118.2|Ve ben ağladım
118.2|122.58|Bu dönem benim dönemim
123.46|125.9|Dengen'de üç alana bir hediye
125.9|128.9|Bu dönemden geçen birini tanıyorsan
130.38|132.72|Bunu ona gönder"""
if __name__=="__main__":
    def t(s):
        h=int(s//3600); m=int(s%3600//60); return f"{h}:{m:02d}:{s%60:05.2f}"
    head="""[Script Info]
    ScriptType: v4.00+
    PlayResX: 1080
    PlayResY: 1920
    WrapStyle: 0
    
    [V4+ Styles]
    Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
    Style: Soz,DejaVu Sans,66,&H0000D7FF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,0,0,1,5,2,2,70,70,560,1
    Style: Hafta,DejaVu Sans,96,&H00FFFFFF,&H00FFFFFF,&H00000000,&H99000000,1,0,0,0,100,100,2,0,3,18,0,8,60,60,230,1
    Style: Ibare,DejaVu Sans,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H99000000,0,0,0,0,100,100,0,0,3,10,0,2,60,60,150,1
    
    [Events]
    Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
    """
    ev=[]
    for line in L.splitlines():
        a,b,txt=line.split("|"); a=float(a); b=float(b)
        w=txt.split(); tot=sum(len(x) for x in w); d=(b-a)*100*0.9
        k="".join(f"{{\\k{max(1,round(d*len(x)/tot))}}}{x} " for x in w).strip()
        ev.append(f"Dialogue: 0,{t(a)},{t(b+0.25)},Soz,,0,0,0,,{{\\fad(80,80)}}{k}")
    for a,b,h in [(93.2,95.7,"1. HAFTA"),(95.7,99.7,"2. HAFTA"),(99.7,103.7,"4. HAFTA"),(103.7,107.7,"6. HAFTA")]:
        ev.append(f"Dialogue: 1,{t(a)},{t(b)},Hafta,,0,0,0,,{{\\fad(120,120)}}{h}")
    ev.append(f"Dialogue: 1,{t(131.0)},{t(134.28)},Ibare,,0,0,0,,{{\\fad(200,0)}}Takviye edici gıdadır, ilaç değildir.")
    open("altyazi.ass","w").write(head+"\n".join(ev)+"\n")
