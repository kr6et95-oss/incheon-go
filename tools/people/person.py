from hand import *
import json,time,sys
UA,FA=.275,.245
def ik(S,W,pole,a=UA,b=FA):
    S,W=V(*S),V(*W); d=W-S; L=min(np.linalg.norm(d),(a+b)*.999); u=n(d); x=(a*a-b*b+L*L)/(2*L); h=np.sqrt(max(0,a*a-x*x)); pl=V(*pole); pl=n(pl-u*(pl@u)); return S+u*x+pl*h
def fold(p,A,B,t0,w,amp,fr,ph=0,tw=1.4):
    t=along(p,A,B); ax=n(np.asarray(B)-np.asarray(A)); q=p-np.asarray(A)-t[...,None]*ax; e=n(np.cross(ax,V(.3,.2,1))); g=np.cross(ax,e); a=np.arctan2(q@e,q@g); s=np.sin(t*fr+tw*np.sin(a+ph)+ph); return amp*(.5-1.25*s*s)*1.25*np.exp(-((t-t0)/w)**2)
OUT=dict(   # 윗옷: 몸통 너비·깊이(허리선에서 목까지), 소매 굵기, 밑단
 jacket=dict(y=[-.06,.0,.10,.20,.32,.42,.475,.515,.545],w=[.168,.170,.162,.166,.186,.192,.168,.115,.070],d=[.122,.122,.112,.116,.126,.118,.100,.080,.062],sl=(.063,.052,.043),hem=-.045,col='stand',zip=1),
 hoodie=dict(y=[-.06,.0,.10,.20,.32,.42,.475,.515,.545],w=[.160,.172,.170,.170,.186,.192,.168,.116,.072],d=[.116,.126,.120,.120,.126,.118,.102,.084,.066],sl=(.065,.055,.045),hem=-.04,col='hood',rib=1),
 puffer=dict(y=[-.06,.0,.10,.20,.32,.42,.475,.515,.545],w=[.176,.188,.186,.190,.206,.212,.186,.126,.080],d=[.132,.142,.138,.142,.150,.138,.116,.092,.072],sl=(.082,.070,.055),hem=-.05,col='stand',zip=1,quilt=1),
 coat=dict(y=[-.44,-.25,.0,.10,.20,.32,.42,.475,.515,.545],w=[.205,.188,.172,.160,.166,.184,.190,.166,.112,.070],d=[.150,.138,.124,.112,.116,.124,.116,.098,.080,.062],sl=(.064,.054,.046),hem=-.43,col='lapel',open=1),
 knit=dict(y=[-.06,.0,.10,.20,.32,.42,.475,.515,.545],w=[.146,.152,.140,.146,.162,.168,.150,.108,.066],d=[.106,.110,.100,.106,.116,.106,.092,.076,.058],sl=(.054,.046,.038),hem=-.035,col='round',rib=1),
 shirt=dict(y=[-.06,.0,.10,.20,.32,.42,.475,.515,.545],w=[.158,.162,.154,.158,.176,.182,.162,.112,.068],d=[.116,.118,.110,.112,.120,.112,.096,.078,.060],sl=(.058,.048,.039),hem=-.03,col='shirt',tie=1))
class Person:
    def __init__(s,o):
        s.o=o; s.sit=o.get('sit',False); s.fem=o.get('fem',0); lean=np.radians(o.get('lean',-7 if s.sit else 0)); s.hipY=.095 if s.sit else .90
        s.T0=V(0,s.hipY,-.03 if s.sit else 0); s.TR=np.array([[1,0,0],[0,np.cos(lean),-np.sin(lean)],[0,np.sin(lean),np.cos(lean)]])   # 몸통 자리표 → 세상 (lean>0 앞으로)
        L=lambda q: s.T0+s.TR@V(*q); s.L=L; sw=.158 if s.fem else .172
        s.S={-1:L((-sw,.425,-.004)),1:L((sw,.425,-.004))}; s.neck=L((0,.545,-.004)); s.O=OUT[o['top']]
        s.W,s.E,s.HR={}, {}, {}
        for sx in (-1,1):
            a=o['arms'][0 if sx<0 else 1]; s.W[sx]=V(*a['w']); s.E[sx]=ik(s.S[sx],s.W[sx],a.get('pole',(sx*.5,-.5,-.6))); f=n(V(*a['f'])); pn=V(*a['p']); pn=n(pn-f*(pn@f)); y=-pn; z=-f; x=np.cross(y,z); s.HR[sx]=(np.stack([-x if sx>0 else x,y,z],-1),a.get('hand','relax'))
        k=o.get('knee',.105)
        if s.sit: s.H={sx:V(sx*.088,s.hipY,-.01) for sx in(-1,1)}; s.K={sx:V(sx*k+o.get('slant',0),.092,.41) for sx in(-1,1)}; s.A={sx:V(sx*o.get('foot',k-.005)+o.get('slant',0)*1.6,-.385,o.get('footz',.43)) for sx in(-1,1)}
        else: st=o.get('stance',.095); s.H={sx:V(sx*.088,.885,0) for sx in(-1,1)}; s.K={sx:V(sx*(st+.004),.485,.012) for sx in(-1,1)}; s.A={sx:V(sx*st,.085,-.012) for sx in(-1,1)}
        s.F=Fig()
    # ── 몸통 ──
    def tl(s,p): return (p-s.T0)@s.TR
    def torso(s,p,inset=0):
        q=s.tl(p); O=s.O; y=q[...,1]; k=.93 if s.fem else 1; w=prof(O['y'],O['w'],y)*k-inset; d=prof(O['y'],O['d'],y)*(.95 if s.fem else 1)-inset; z=q[...,2]-prof([-.1,.1,.3,.45,.55],[.0,.006,.004,-.008,-.012],y); x=q[...,0]
        e=2.35; rr=(np.abs(x/w)**e+np.abs(z/d)**e)**(1/e); f=(rr-1)*np.minimum(w,d)*.92; f=smax(f,y-.552,.012)
        if s.fem: f=smin(f,ell(q,(0,.335,.055),(.105,.062,.062)),.05)
        return f
    def sleeve(s,p,sx):
        a,b,c=s.O['sl']; g=.92 if s.fem else 1; S,E,W=s.S[sx],s.E[sx],s.W[sx]; u=n(W-E); We=E+u*(FA-.004); d=cone(p,S,E,a*g,b*g); d=smin(d,cone(p,E,We,b*g*.98,c*g),.012)
        am=.0062 if not s.O.get('quilt') else .002; d=d-fold(p,S,E,UA*.92,.075,am,74,sx,1.0)-fold(p,E,We,.02,.06,am,72,sx+1,1.0)-fold(p,E,We,FA*.86,.055,am*.8,92,sx+2,.8)-fold(p,S,E,.05,.07,am*.6,56,sx+3)
        if s.O.get('quilt'): t1,t2=along(p,S,E),along(p,E,We); d=d-.008*np.abs(np.sin(np.where(t1<UA,t1,UA+t2)*np.pi/.062))**.6+.004
        return smax(d,along(p,E,We)-(FA-.006),.004)
    def topf(s,p):
        O=s.O; q=s.tl(p); d=s.torso(p); y=q[...,1]; x=q[...,0]
        if O.get('quilt'): d=d-.012*np.abs(np.sin((y+.05)*np.pi/.075))**.55+.006
        else:
            a=np.arctan2(q[...,2],x); d=d-.0050*np.sin(y*74+1.6*np.sin(a*1+1)+a)*np.exp(-((y-.06)/.07)**2)-.0036*np.sin(y*46+x*26)*np.exp(-((y-.36)/.09)**2)*np.clip(np.abs(x)/.16,0,1)
        for sx in(-1,1): d=smin(d,s.sleeve(p,sx),.030)
        if s.sit and O['hem']<-.1: d=smin(d,s.lap(p),.03); 
        if s.sit and O['hem']>-.1:   # 앉으면 옷자락이 엉덩이와 허벅지 위를 덮어요(바지가 옷을 뚫고 나오지 않게)
            lg=(s.skirt if s.o.get('legs')=='skirt' else s.legs)(p); w=p-s.T0; dr=smax(lg-.011,w[...,2]-.098-.020*np.cos(w[...,0]*11)-.30*np.clip(w[...,1],-.05,.05),.012); d=smin(d,dr,.020)
        if not s.sit and O['hem']<-.1: q0=s.legs(p); d=smin(d,np.maximum(q0-(.020 if s.o.get('walk') else .013),np.maximum(y-.08,-y-.30)),.030)   # 코트: 엉덩이·허벅지 둘레가 바지보다 늘 바깥
        if not s.sit and O['hem']>-.1: d=smin(d,np.maximum((s.skirt if s.o.get('legs')=='skirt' else s.legs)(p)-(.018 if s.o.get('walk') else .012),y-.10),.022)
        d=smax(d,(O['hem'] if not s.sit else -.045 if O['hem']>-.1 else -.105)-y,.006)
        c=O['col']; nq=q-V(0,0,-.010); r=ln(nq[...,[0,2]]*V(1,.95))
        if c=='hood':
            d=smin(d,ell(q,(0,.515,-.085),(.108,.055,.062)),.03); ring=np.sqrt((ln((q-V(0,.525,-.004))[...,[0,2]]*V(1,.92))-.080)**2+((q[...,1]-.525+q[...,2]*.25)*.8)**2)-.022; d=smin(d,ring,.014); d=smax(d,-(r-.060),.008)
        elif c=='stand': col=np.maximum(np.abs(r-.0735)-.0075,np.abs(y-.552+q[...,2]*.18)-.032); d=smin(d,col-.003,.012); d=smax(d,-(r-.064),.004)
        elif c=='round': col=np.sqrt((r-.071)**2+(y-.528+q[...,2]*.22)**2)-.011; d=smin(d,col,.006); d=smax(d,-(r-.061),.004)
        elif c=='shirt': col=np.maximum(np.abs(r-.0665)-.0045,np.abs(y-.545+q[...,2]*.32)-.026); d=smin(d,col-.002,.006); d=smax(d,-(r-.059),.003)
        elif c=='lapel':
            col=np.maximum(np.abs(r-.082)-.009,np.abs(y-.520+q[...,2]*.40)-.034); d=smin(d,col-.003,.010); d=smax(d,-(r-.066),.004)
        if O.get('open'): v=.012+np.clip(y-.16,0,1)*.20; v=np.where(y<.16,.010,v); cut=np.maximum(np.abs(x)-v,-(q[...,2]-.02)); d=smax(d,-np.maximum(cut,-1),.010) if not s.sit else smax(d,-np.maximum(cut,-(y-.10)),.010)
        return d
    def lap(s,p):
        d=None
        for sx in(-1,1): c=cone(p,s.H[sx]+V(0,.004,0),s.H[sx]*.42+s.K[sx]*.58,.098,.088); d=c if d is None else smin(d,c,.07)
        return d
    # ── 바지·치마 ──
    def legs(s,p,hem=None):
        o=s.o; kind=o.get('legs','pants'); wd=o.get('wide',1.0); pk=(.90 if s.fem else .97)*(.95 if s.O['hem']<-.1 else 1); pel=ell(p,s.T0+V(0,-.012 if not s.sit else .0,-.006),(.158*pk,.125,.114*pk)); out=None; D={}
        for sx in(-1,1):
            H,K,A=s.H[sx],s.K[sx],s.A[sx]; d=cone(p,H,K,.083,.062*wd); u=n(A-K); d=smin(d,cone(p,K,A,.060*wd,.048*wd),.016); d=smin(d,ln(p-K-V(0,.0,.002))-.0595*wd,.014)
            d=d-fold(p,H,K,.05,.07,.0045,80,sx)-fold(p,H,K,np.linalg.norm(K-H),.07,.0050,70,sx+1)-fold(p,K,A,.03,.05,.005,88,sx+2)-fold(p,K,A,np.linalg.norm(A-K)-.03,.055,.0055,105,sx+3)
            d=smax(d,(p-A)@u-(-.002),.004); D[sx]=smin(pel,d,.045)
        return smin(D[-1],D[1],.010 if kind=='pants' else .05)
    def skirt(s,p):
        if s.sit:
            d=None
            for sx in(-1,1): c=smin(cone(p,s.H[sx],s.K[sx],.092,.074),cone(p,s.K[sx],s.K[sx]*.55+s.A[sx]*.45,.074,.090),.03); d=c if d is None else smin(d,c,.09)
            d=smin(d,ell(p,s.T0,(.146,.085,.112)),.04); m=s.K[1]*.62+s.A[1]*.38; return smax(d-.002*np.sin(p[...,0]*120+p[...,1]*30),m[1]-p[...,1],.004)
        y=p[...,1]; r=prof([.50,.70,.90,1.0],[.215,.180,.150,.120],y); a=np.arctan2(p[...,2],p[...,0]); rr=ln(p[...,[0,2]]*V(1,1.18)); d=(rr-r-.006*np.cos(a*13)*np.clip((.95-y)/.4,0,1))*.9; return smax(smax(d,.52-y,.004),y-.905,.01)
    def shoe(s,p,sx,part):
        A=s.A[sx]; g=(-.47 if s.sit else 0); yaw=np.radians(sx*s.o.get('toe',9)); R=np.array([[np.cos(yaw),0,np.sin(yaw)],[0,1,0],[-np.sin(yaw),0,np.cos(yaw)]]); q=(p-V(A[0],g,A[2]))@R; kind=s.o.get('shoe','sneaker'); L=.94 if s.fem else 1; q=q/L
        x,y,z=q[...,0],q[...,1],q[...,2]; w=prof([-.085,-.04,.03,.09,.145,.185],[.024,.034,.036,.047,.044,.022],z); foot=np.maximum(np.abs(x-.004*0)-w,np.maximum(-.080-z,z-.182)); 
        ol=smax(smax(np.abs(x)-w,-.078-z,.03),z-.180,.035)
        if part=='sole': th=.026 if kind!='dress' else .014; return smax(ol-.0035,np.maximum(-y+.001,y-th),.004)
        top=prof([-.085,-.05,.0,.05,.10,.15,.185],[.088,.100,.098,.080,.060,.050,.034],z); d=smax(ol+.002,y-top,.030); d=smax(d,.016-y,.002)
        sk=s.o.get('legs')=='skirt'; ua=n(s.K[sx]-A); hh=.095 if kind!='boot' else .13; ank=cone(p,A+V(0,-.02,0),A+ua*(hh+.03 if sk else hh*(.45 if s.o.get('walk') else .7)),.040 if sk else .036,.050 if sk else .032); ank=smax(ank,(p-A)@ua-hh,.004) if sk else ank; d=smin(d,ank,.014); return d
    def shin(s,p,sx): return smin(cone(p,s.K[sx],s.K[sx]*.55+s.A[sx]*.45,.050,.052),cone(p,s.K[sx]*.6+s.A[sx]*.4,s.A[sx],.052,.031),.02)
    # ── 짓기 ──
    def front(s,f,x,y,z0=.34,zmin=-.05):   # 몸통 앞면의 점(몸통 자리표) → 세상 자리와 앞 방향
        z=np.linspace(z0,zmin,240); P=s.T0+np.stack([np.full(240,x),np.full(240,y),z],-1)@s.TR.T; d=f(P); i=np.argmax(d<0); return P[i] if d[i]<0 else P[-1]
    def build(s,hi=True):
        o=s.o; F=s.F; O=s.O; F.hk=1 if hi else 1.7; k=1 if hi else .30; r=lambda c: max(10,int(c*k)); all_=np.array(list(s.S.values())+list(s.E.values())+list(s.W.values())+[s.neck+V(0,.07,0),s.T0+V(0,O['hem']-.03,0),s.T0+V(.24,0,.16),s.T0+V(-.24,0,-.22)]+([s.K[1]*.6+V(.08,.06,0),s.K[-1]*.6-V(.08,.0,0)] if s.sit and O['hem']<-.1 else [])); hs=.0075 if hi else .010
        F.add(s.topf,all_.min(0)-.10,all_.max(0)+.10,hs,TOP,r(o.get('nt',1330 if O.get('quilt') or O.get('open') else 1150)))
        lg=np.array(list(s.H.values())+list(s.K.values())+list(s.A.values()))
        if o.get('legs')=='skirt':
            F.add(s.skirt,lg.min(0)-.24,np.maximum(lg.max(0)+.13,s.T0+V(.24,.16,.22)),hs,PANTS,r(420 if s.sit else 560))
            for sx in(-1,1): F.add(lambda p,sx=sx:s.shin(p,sx),np.minimum(s.K[sx],s.A[sx])-.075,np.maximum(s.K[sx],s.A[sx])+.075,.007,o.get('legpal',SKIN),r(130))
        else: F.add(s.legs,lg.min(0)-.11,np.maximum(lg.max(0),s.T0+V(0,.13,0))+.12,hs,PANTS,r(600))
        for sx in(-1,1):
            A=s.A[sx]; g=-.47 if s.sit else 0; lo,hi_=V(A[0]-.10,g-.01,A[2]-.12),V(A[0]+.10,A[1]+.15,A[2]+.23); F.add(lambda p,sx=sx:s.shoe(p,sx,'up'),lo,hi_,.0065,SHOE,r(150)); F.add(lambda p,sx=sx:s.shoe(p,sx,'sole'),lo,V(hi_[0],g+.05,hi_[2]),.0055,SOLE if o.get('shoe','sneaker')!='dress' else DARK,r(64))
        # 손
        for sx in(-1,1):
            R,nm=s.HR[sx]; h=Hand(POSE[nm]); sc=.98 if not s.fem else .90; W=s.W[sx]
            fx=(lambda q:q) if True else None
            def hf(p,h=h,R=R,W=W,sx=sx,sc=sc):
                q=(p-W)@R/sc; return h.sdf(q)*sc
            lo,hi_=h.bounds(); C=np.array([[a,b,c] for a in(lo[0],hi_[0]) for b in(lo[1],hi_[1]) for c in(lo[2],hi_[2]+.0)])*sc; C=C@R.T+W; ax=n(s.W[sx]-s.E[sx]); g=lambda p,hf=hf,W=W,ax=ax: smax(smin(hf(p),cone(p,W-ax*.06,W+ax*.005,.024,.022),.01),-((p-W)@ax)-.045,.002)
            C=np.vstack([C,[W-ax*.05-.03,W-ax*.05+.03]]); F.add(g,C.min(0)-.006,C.max(0)+.006,.0034 if hi else .0045,SKIN,470 if hi else 150)
        if O.get('open') or O['col'] in('shirt',):
            f=lambda p: smax(s.torso(p,.016),-(s.tl(p)[...,1]-(-.02)),.004); F.add(f,s.T0-V(.2,.05,.18),s.T0+V(.2,.60,.2),.011,INNER,r(260))
        s.extras(hi); return F
    def strap(s,pts,w,pal,flat=.35,off=.004,seg=6,f=None):
        f=f or s.topf; P=[]; 
        for x,y,side in pts:
            z=np.linspace(.40,-.05,260) if side>0 else np.linspace(-.40,.05,260); Q=s.T0+np.stack([np.full(260,x),np.full(260,y),z],-1)@s.TR.T; d=f(Q); i=int(np.argmax(d<0)); P.append(Q[i] if d[i]<0 else s.T0+s.TR@V(x,y,.02*side))
        P=np.array(P); N,_=grad(f,P); s.F.raw(*tube(P+N*off,w,seg,flat,up=N),pal)
    def extras(s,hi):
        o=s.o; O=s.O; F=s.F; sg=6 if hi else 4; ys=lambda a,b,m: np.linspace(a,b,m)
        if O.get('zip') and not o.get('nozip'): s.strap([(0,y,1) for y in ys(O['hem']+.012,.540,20 if hi else 7)],.0058,ACC,.55,.0022,sg)
        if O.get('notie') or o.get('notie'):   # 넥타이 대신 단추
            for y in ys(.46,.06,6 if hi else 0): q=s.front(s.topf,0,y); F.raw(*tube([q-V(0,0,.002),q+V(0,0,.0035)],.0065,8),ACC)
        elif O.get('tie'):
            P=[s.front(s.topf,0,y) for y in ys(.50,.10,8)]; F.raw(*tube(np.array(P)+s.TR@V(0,0,.004),np.array([.012,.014,.017,.020,.023,.026,.028,.010]),6,.22,up=s.TR@V(0,0,1)),ACC)
        if O['col']=='hood' and hi:
            for sx in(-1,1): s.strap([(sx*.030,y,1) for y in ys(.49,.36,5)],.0032,WHITE,1,.003,5)
            s.strap([(-.10,.03,1),(-.075,.13,1),(0,.135,1),(.075,.13,1),(.10,.03,1)],.0035,TOP,.6,.001,4)
        if O['col']=='lapel' and hi:
            for sx in(-1,1): s.strap([(sx*(.045),.47,1),(sx*.062,.38,1),(sx*.040,.27,1),(sx*.022,.19,1)],.016,TOP,.35,.003,6)
            for y in(.10,.0,-.10): 
                if not s.sit: q=s.front(s.topf,.045,y); F.raw(*tube([q-V(0,0,.003),q+V(0,0,.004)],.0085,8),DARK)
        bag=o.get('bag')
        if bag=='pack':
            c=s.L((0,.265,-.205)); R=s.TR; f=lambda p: smin(box(p,c,(.145,.200,.078),.055,R),box(p,s.L((0,.19,-.285)),(.112,.105,.030),.028,R),.012); F.add(f,c-V(.18,.25,.16),c+V(.18,.25,.14),.010,BAG,360 if hi else 110)
            for sx in(-1,1): s.strap([(sx*.105,.44,-1),(sx*.118,.482,-1),(sx*.120,.488,1),(sx*.118,.44,1),(sx*.115,.36,1),(sx*.122,.27,1),(sx*.146,.18,1)],.016,BAG,.35,.006,sg)
            F.raw(*tube([s.L((-.04,.462,-.20)),s.L((-.03,.492,-.20)),s.L((.03,.492,-.20)),s.L((.04,.462,-.20))],.006,sg),DARK)
        if bag=='tote':
            sx=o.get('bagside',-1); c=s.T0+V(sx*.245,.0,.0); f=lambda p: box(p,c,(.050,.125,.150),.030); F.add(f,c-V(.08,.16,.18),c+V(.08,.16,.18),.010,BAG,160 if hi else 70); 
            for dz in(-.07,.07): F.raw(*tube([c+V(0,.12,dz),s.S[sx]+V(sx*.092,-.17,dz*.8),s.S[sx]+V(sx*.070,-.02,dz*.6),s.S[sx]+V(sx*.004,.071,dz*.40),s.S[sx]+V(-sx*.030,.066,dz*.35)],.0075,sg,.5,up=(1,0,0)),BAG)
        if bag=='lap':
            c=V(0,.265,.200); R=rot('x',-12); f=lambda p: smin(box(p,c,(.150,.105,.060),.032,R),box(p,c+V(0,-.02,.062),(.115,.055,.016),.014,R),.008); F.add(f,c-.2,c+.2,.010,BAG,260 if hi else 90)
        if bag=='lappack':
            c=V(0,.330,.215); R=rot('x',-8); f=lambda p: smin(box(p,c,(.148,.170,.082),.055,R),box(p,c+V(0,-.045,.088),(.112,.085,.026),.024,R),.012); F.add(f,c-.26,c+.26,.010,BAG,340 if hi else 110)
        if bag=='brief': W=s.W[1]; c=W+V(.0,-.265,.015); f=lambda p: box(p,c,(.040,.135,.190),.020); F.add(f,c-V(.06,.16,.21),c+V(.06,.16,.21),.011,BAG,120 if hi else 60); F.raw(*tube([c+V(0,.13,-.05),c+V(0,.165,-.045),c+V(0,.165,.045),c+V(0,.13,.05)],.008,sg),DARK)
        ph=o.get('phone')
        if ph:
            c,fw,up=[V(*q) for q in ph]; up=n(up); fw=n(fw-up*(fw@up)); R=np.stack([np.cross(up,fw),up,fw],-1); f=lambda p: box(p,c,(.0365,.0760,.0048),.0045,R); F.add(f,c-.10,c+.10,.0032 if hi else .0045,DARK,60)
            Q=np.array([[-.0335,-.0725],[.0335,-.0725],[.0335,.0725],[-.0335,.0725]]); v=np.array([c+R@V(a,b,.0056) for a,b in Q]); F.raw(v,np.array([[0,1,2],[0,2,3]]),np.tile(fw,(4,1)),SCREEN)
        if o.get('cane'): W=s.W[1]; F.raw(*tube([W+V(.0,-.02,.05),W+V(.01,-.03,.09),W+V(.02,-.4,.10),V(W[0]+.03,.0,W[2]+.12)],.0105,sg),DARK)
