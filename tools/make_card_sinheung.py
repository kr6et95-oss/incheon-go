"""신흥중학교 카드 그림(코드로 그린 그림): python3 make_card_sinheung.py out.svg → 브라우저로 960×720 그림으로 찍어 480×360 jpg 로 줄여요"""
import math,random
random.seed(5); o=[]; A=o.append; K='stroke="#1d1a22" stroke-width="5" stroke-linejoin="round" stroke-linecap="round"'; k2='stroke="#1d1a22" stroke-width="3.2" stroke-linejoin="round" stroke-linecap="round"'
A('<svg xmlns="http://www.w3.org/2000/svg" width="960" height="720" viewBox="0 0 960 720"><defs><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2f8fe0"/><stop offset="1" stop-color="#a9dcf7"/></linearGradient><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e3bd83"/><stop offset="1" stop-color="#cf9f60"/></linearGradient></defs><rect width="960" height="720" fill="url(#s)"/>')
def cloud(x,y,s,c1="#fff",c2="#f6d9e6"):
    P=[(-70,10,26),(-38,-8,34),(2,-18,40),(44,-6,34),(76,12,24)]
    A(f'<g transform="translate({x},{y}) scale({s})">'); [A(f'<circle cx="{a}" cy="{b+6}" r="{r}" fill="{c2}"/>') for a,b,r in P]; [A(f'<circle cx="{a}" cy="{b}" r="{r-2}" fill="{c1}"/>') for a,b,r in P]; A('<rect x="-92" y="14" width="186" height="26" rx="13" fill="#fff"/></g>')
cloud(150,95,.95); cloud(800,70,1.05); cloud(520,48,.55)
# 뒤쪽 건물과 파란 통로
A(f'<path d="M640 190h250v150H640z" fill="#eadfc6" {K}/><path d="M632 178h266v16H632z" fill="#58b07c" {K}/>')
for r in range(3): A(f'<rect x="652" y="{212+r*42}" width="226" height="20" fill="#7fc0e8" {k2}/>'); [A(f'<path d="M{652+i*28.2} {212+r*42}v20" {k2}/>') for i in range(1,8)]
# 본관(4층)
A(f'<path d="M60 178h840v322H60z" fill="#f4ead2" {K}/><path d="M392 140h176v360H392z" fill="#fbf3df" {K}/><path d="M48 162h340v20H48zM572 162h340v20H572z" fill="#4fae78" {K}/><path d="M382 124h196v20H382z" fill="#4fae78" {K}/>')
for r in range(4):
    y=200+r*70
    for x0,x1,n in ((72,384,6),(576,888,6)):
        A(f'<rect x="{x0}" y="{y+36}" width="{x1-x0}" height="17" fill="#a5473a" {k2}/>')
        w=(x1-x0)/n
        for i in range(n):
            x=x0+i*w+5; A(f'<rect x="{x:.1f}" y="{y}" width="{w-10:.1f}" height="33" fill="#8fd0f2" {k2}/><path d="M{x+4:.1f} {y+28}l12 -24M{x+18:.1f} {y+30}l8 -16" stroke="#e9f8ff" stroke-width="5" stroke-linecap="round"/><path d="M{x+(w-10)/2:.1f} {y}v33" {k2}/>')
    if r<3 or True:
        for i in range(3):
            x=404+i*52
            if r==3: continue
            A(f'<rect x="{x}" y="{y}" width="46" height="36" fill="#8fd0f2" {k2}/><path d="M{x+6} {y+30}l12 -24" stroke="#e9f8ff" stroke-width="5" stroke-linecap="round"/><path d="M{x+23} {y}v36" {k2}/>')
A(f'<rect x="404" y="158" width="152" height="30" rx="6" fill="#fbf3df" stroke="none"/>')
# 현관과 파란 조회대 지붕
A(f'<rect x="436" y="404" width="88" height="94" fill="#5b6f86" {K}/><path d="M480 404v94" {K}/><path d="M416 398q64 -34 128 0v12H416z" fill="#3f86c8" {K}/>')
# 화단 나무
def bush(x,y,r,c="#7fb93a",d="#c9e05a"):
    P=[(-r*.7,0,r*.62),(0,-r*.42,r*.75),(r*.7,0,r*.62)]; [A(f'<circle cx="{x+a}" cy="{y+b}" r="{q}" fill="{c}" {K}/>') for a,b,q in P]; [A(f'<circle cx="{x+a}" cy="{y+b}" r="{q-3}" fill="{c}"/>') for a,b,q in P]
    for _ in range(9): a=random.uniform(0,6.3); q=random.uniform(0,r*.75); A(f'<ellipse cx="{x+math.cos(a)*q:.1f}" cy="{y-r*.25+math.sin(a)*q*.6:.1f}" rx="7" ry="4.5" fill="{d}"/>')
for x in list(range(92,400,58))+list(range(590,900,58)): bush(x,478,26,"#5fa53a","#a9d64e")
A(f'<rect x="-10" y="496" width="980" height="240" fill="url(#f)" {K}/>'); A('<path d="M0 548q240 -26 480 0t480 0" stroke="#edd3a4" stroke-width="10" fill="none" opacity=".7"/>')
for _ in range(46): A(f'<ellipse cx="{random.uniform(0,960):.0f}" cy="{random.uniform(520,716):.0f}" rx="{random.uniform(3,9):.0f}" ry="2.6" fill="#b98a4e" opacity=".55"/>')
# 야구장 흰 줄과 베이스
A('<path d="M480 700L210 560M480 700L750 560" stroke="#fff" stroke-width="8" stroke-linecap="round"/>'); [A(f'<path d="M{x-24} {y}l24 -11 24 11 -24 11z" fill="#fff" {k2}/>') for x,y in ((210,560),(750,560),(480,548))]
# 은행나무 두 그루
def tree(x,y,s):
    A(f'<path d="M{x-13*s} {y}q6 -70 -4 -130l34 0q-10 60 4 130z" fill="#8a5a38" {K}/>'); P=[(-62,-150,50),(58,-150,50),(-34,-212,52),(36,-214,52),(0,-160,62)]; [A(f'<circle cx="{x+a*s}" cy="{y+b*s}" r="{q*s}" fill="#f2c22e" {K}/>') for a,b,q in P]; [A(f'<circle cx="{x+a*s}" cy="{y+b*s}" r="{q*s-3}" fill="#f2c22e"/>') for a,b,q in P]
    for _ in range(34): a=random.uniform(0,6.3); q=random.uniform(10,84)*s; px,py=x+math.cos(a)*q,y-176*s+math.sin(a)*q*.8; A(f'<path d="M{px:.1f} {py:.1f}l-8 -10q8 -7 16 0z" fill="{random.choice(["#ffe070","#d99a1c","#ffd24a"])}"/>')
tree(66,610,1.08); tree(900,610,1.0)
# 앞쪽 야구공·방망이
A(f'<g transform="rotate(-24 300 650)"><path d="M190 640h120q50 -16 108 -12q22 22 0 44q-58 4 -108 -12H190z" fill="#d99b54" {K}/><circle cx="188" cy="650" r="14" fill="#c07f3c" {K}/><path d="M212 650h70" stroke="#a9682c" stroke-width="16"/></g><circle cx="640" cy="640" r="46" fill="#fffdf4" {K}/><path d="M612 606q26 34 0 68M668 606q-26 34 0 68" stroke="#d2382f" stroke-width="5" fill="none"/>')
for i in range(5): y=612+i*14; A(f'<path d="M{617+3*math.sin(i*.8):.0f} {y}l10 -4M{663-3*math.sin(i*.8):.0f} {y}l-10 -4" stroke="#d2382f" stroke-width="4" stroke-linecap="round"/>')
A('</svg>'); open(__import__('sys').argv[1],'w').write(''.join(o))
