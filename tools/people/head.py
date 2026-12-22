from hand import *
import time,sys
# 머리: 원점은 머리 가운데, 목 밑동은 (0,-.150,-.022). 앞은 +z
def arc(f,cx,y0,w,h,z=.12,m=9,pow_=2,skew=0):   # 얼굴 위에 붙는 휘어진 선: 얼굴 표면을 찾아 붙여요
    P=[]
    for t in np.linspace(-1,1,m):
        x=cx+t*w; y=y0+h*(1-abs(t)**pow_)+skew*t; zz=np.linspace(z,.0,400); Q=np.stack([np.full(400,x),np.full(400,y),zz],-1); d=f(Q); i=int(np.argmax(d<0)); P.append(Q[i])
    return np.array(P)
class Head:
    def __init__(s,o): s.o=o; s.F=Fig(); s.fem=o.get('fem',0); s.kid=o.get('kid',0); s.old=o.get('old',0)
    def skull(s,p):
        j=.93 if s.fem else 1.0; c=1.05 if s.kid else 1
        d=ell(p,(0,.028,-.012),(.0765,.087,.0930)); d=smin(d,ell(p,(0,-.026,.018),(.0590*j*c,.074,.068)),.040); d=smin(d,ell(p,(0,-.066,.030),(.0410*j*c,.036,.046)),.026); d=smin(d,ln(p-V(0,-.090,.052))-.0165*j,.028)
        for sx in(-1,1): d=smin(d,ln(p-V(sx*.0345,-.024,.050))-.0240*c,.028); 
        return d
    def face(s,p):
        d=s.skull(p); d=smin(d,ell(p,(0,.030,.068),(.046,.010,.0135)),.024)
        for sx in(-1,1): d=smax(d,-ell(p,(sx*.0315,.007,.1030),(.0210,.0125,.0140)),.014)
        nz=.0045 if (s.fem or s.kid) else .006; d=smin(d,cone(p,(0,.009,.0812),(0,-.0220,.0930+nz*.5),.0046,.0080 if s.fem else .0094),.012)
        for sx in(-1,1): d=smin(d,ln(p-V(sx*.0096,-.0248,.0885))-.0058,.005)
        d=smin(d,ell(p,(0,-.0560,.0775),(.0215,.0100,.0090)),.014); d=d   # 입 둔덕과 입 가운데 골
        for sx in(-1,1):
            q=(p-V(sx*.0800,-.002,-.010))@rot('y',sx*-24)@rot('z',sx*-7); e=ell(q,(0,0,0),(.0075,.0285,.0175)); e=smax(e,-ell(q,(sx*.0065,.002,.0025),(.0060,.0195,.0110)),.004); d=smin(d,e,.006)
        nk=cone(p,(0,-.175,-.028),(0,-.070,-.018),.0475 if not s.fem else .0395,.0435 if not s.fem else .0365); d=smin(d,nk,.022); return smax(d,-.176-p[...,1],.002)
    def eyes(s):
        f=s.face; F=s.F; big=1.16 if s.kid else 1.05 if s.fem else .98
        for sx in(-1,1):
            c=V(sx*.0315,.0060,.0752); R=.0148*big; tilt0=rot('z',sx*3); tilt=rot('y',sx*23)@tilt0   # 눈은 얼굴의 굽은 면을 따라 바깥으로 돌려 앉혀요(옆에서 봐도 튀어나오지 않게)
            # 흰자: 앞쪽만 보이는 납작한 공
            sc=lambda q,rx,ry,rz: c+tilt@(q*V(rx,ry,rz))
            def cap(cc,rx,ry,rz,pal,nu=16,nv=5,mx=1.45,k=1.0,tilt=tilt):
                U,N=[],[]
                for j in range(nv+1):
                    ph=j/nv*mx
                    for i in range(nu): a=2*np.pi*i/nu; l=V(np.cos(a)*np.sin(ph),np.sin(a)*np.sin(ph),np.cos(ph)); U.append(cc+tilt@(l*V(rx,ry,rz))); q=tilt@(l/V(rx,ry,rz)); N.append(q/np.linalg.norm(q))
                T=[]; 
                for j in range(nv):
                    for i in range(nu): a=j*nu+i; b=j*nu+(i+1)%nu; T+=[[a,b,a+nu],[b,b+nu,a+nu]]
                U,N=np.array(U),np.array(N); F.raw(U,fixwind(U,np.array(T),N),N,pal,k)
            shut=s.o.get('shut',0)
            if not shut:
                cap(c,.0152*big,.0098*big if not s.old else .0078,.0118,WHITE,14,4)
                cap(c+V(sx*.0004,-.0004,.0049),.0088*big,.0096*big if not s.old else .0078,.0084,DARK,12,3,1.35,1.0,tilt0)
                cap(c+V(.0030,.0036,.0121),.0023,.0023,.0018,WHITE,8,2,1.4,1.0,tilt0)
            # 윗눈꺼풀 선 · 아래 선 · 눈썹
            P=[]; 
            for t in np.linspace(-1.08,1.08,11): x=t*.0162*big; y=(.0092*big if not s.old else .0074)*np.sqrt(max(0,1-(t*.9)**2))*(1 if not shut else -.55)+(.0008 if t*sx>.6 else 0); z=.0120*np.sqrt(max(.05,1-(t*.86)**2)); P.append(c+tilt@V(x,y,z+.0012))
            if not shut: PL=np.array(P)+tilt@V(0,.0024,-.0024); F.raw(*tube(PL,np.array([.0016,.0026,.0032,.0035,.0036,.0036,.0036,.0035,.0032,.0026,.0016]),6,1.0),SKIN,.97)
            F.raw(*tube(P,np.array([.0006,.0010,.0013,.0015,.0016,.0017,.0017,.0016,.0015,.0012,.0007])*(1.25 if s.fem or s.kid else 1.0),5,1.0),DARK,.9)
            if s.fem and not shut: e=P[-1 if sx>0 else 0]; F.raw(*tube([e,e+V(sx*.0040,.0016,-.0018)],np.array([.0011,.0003]),4),DARK,.9)
            by=.0315 if not s.old else .029; B=arc(f,sx*.0330,by,.0165,.0050 if not s.fem else .0042,m=8,skew=sx*-.0008); w=np.array([.0012,.0024,.0029,.0030,.0029,.0026,.0019,.0009])*(1 if not s.fem else .72); w=w if sx<0 else w[::-1]; w=w[::-1]; F.raw(*tube(B+V(0,0,.0006),w,5,.9,up=(0,0,1)),HAIR,.95)
        # 입술: 위·아래
        sm=s.o.get('smile',.0022); 
        for (y,h,r,wd) in ((-.0541,-.0006,.0027,.0178),(-.0586,-.0022,.0035,.0140)):
            L=arc(f,0,y+sm*.7,wd,h-sm,m=9); ww=np.array([.30,.60,.85,.98,.9 if y>-.055 else 1.05,.98,.85,.60,.30])*r; F.raw(*tube(L+V(0,0,.0003),ww*(1 if not s.old else .7),6,.75,up=(0,0,1)),LIP)
    def hairline(s,p,front,side,back):   # 머리카락이 나는 곳: 얼굴 쪽을 오려 내는 값(+ 이면 잘라 냄)
        a=np.arctan2(np.abs(p[...,0]),p[...,2]); y=np.interp(a,[0,.55,1.05,1.32,1.62,1.95,3.15],[front,front-.002,front-.022,side+.010,side,back+.01,back]); return y-p[...,1]
    def hair(s):
        o=s.o; st=o['hair']; F=s.F; sk=lambda p,e: smin(ell(p,(0,.028,-.012),(.0775+e,.088+e*1.15,.0935+e)),ell(p,(0,-.030,-.012),(.064+e,.075,.080+e*.8)),.04)
        str_=lambda p,am=.0020,fr=34: am*np.sin(np.arctan2(p[...,0],p[...,2]+.01)*fr+np.sin(p[...,1]*60)*1.2+p[...,1]*25)+am*.5*np.sin(np.arctan2(p[...,0],p[...,2])*fr*2.3+1)
        lo,hi,tg=V(-.13,-.16,-.16),V(.13,.17,.14),640
        if st in('short','two','bald'):
            e=.0115 if st!='bald' else .006
            def f(p):
                d=sk(p,e)-str_(p)*(1 if st!='bald' else .4)
                if st=='two': d=smin(d,ell(p,(.010,.086,.030),(.066,.034,.058)),.020)   # 윗머리 볼륨
                else: d=smin(d,ell(p,(-.008,.092,.016),(.058,.026,.062)),.025) if st=='short' else d
                c=s.hairline(p,.062 if st!='two' else .050,.006,-.066); 
                if st=='bald': c=np.maximum(c,.02-(np.abs(p[...,0])*1.2+np.maximum(-p[...,2],0)*.9)+np.maximum(p[...,1]-.03,0)*1.4)
                fr=np.sin(p[...,0]*150+1)*.0035; return smax(smax(d,c+fr,.006),-(s.skull(p)+.004),.002)
        elif st in('bob','long','perm'):
            low=dict(bob=-.092,long=-.255,perm=-.062)[st]; lo=V(-.15,low-.03,-.18); e=.0125 if st!='perm' else .024; tg=800
            def f(p):
                d=sk(p,e); 
                if st!='perm':   # 옆·뒤로 내려오는 머리
                    y=p[...,1]; w=prof([-.26,-.18,-.10,-.02,.04],[.070,.082,.090 if st=='bob' else .086,.090,.082],y); dp=prof([-.26,-.18,-.10,-.02,.04],[.036,.048,.068,.086,.09],y); r=np.sqrt((p[...,0]/w)**2+((p[...,2]-prof([-.26,-.16,-.08,.0],[-.062,-.052,-.036,-.026],y))/dp)**2); c=(r-1)*np.minimum(w,dp)*.9; c=smax(c,np.maximum(low-y+.006*np.sin(p[...,0]*90),y-.05),.012); d=smin(d,c,.025); d=d-str_(p,.0022,40)
                    bang=o.get('bang',1); front=.030 if bang else .070; fc=np.maximum(np.abs(p[...,0])-prof([-.26,-.10,.0,.05,.09],[.052,.056,.0605,.058,.03],y),.0-0*y); face=np.maximum(np.abs(p[...,0])-prof([-.30,-.10,.0,.045,.09],[.050,.0565,.0615,.060,.040],y),-(p[...,2]-.022)); cut=np.maximum(face,y-front-(.0035*np.sin(p[...,0]*170) if bang else .010*np.cos(p[...,0]*26)-.012)); d=smax(d,-cut,.006)
                    neck=np.maximum(ln(p[...,[0,2]]-V(0,.0))- .058,y+.075); d=smax(d,-neck,.006)
                else:
                    b=.0065*np.sin(p[...,0]*165)*np.sin(p[...,1]*165+1)*np.sin(p[...,2]*165+2); d=d-b*1.3; d=smax(d,s.hairline(p,.054,-.030,-.075),.012)
                return smax(d,-(s.skull(p)+.004),.002)
        elif st in('pony','bun'):
            lo=V(-.13,-.26,-.24); tg=740
            def f(p):
                d=sk(p,.0085)-str_(p,.0016,46); d=smax(d,s.hairline(p,.066,.000,-.058),.007)
                if st=='pony': t=smin(cone(p,(0,.048,-.105),(0,.020,-.150),.018,.030),cone(p,(0,.020,-.150),(0,-.190,-.148),.031,.012),.02)-str_(p,.0018,18); d=smin(d,t,.006)
                else: d=smin(d,ln(p-V(0,.095,-.075))-.036-.002*np.sin(p[...,0]*160+p[...,1]*120),.006)
                return smax(d,-(s.skull(p)+.004),.002)
        elif st=='cap' or st=='beanie':
            def f(p):
                d=sk(p,.0125); return smax(d,s.hairline(p,.050,.030,.012),.004)
            F.add(f,lo,hi,.0045 if s.hi else .007,BAG,int(620*s.k))
            if st=='cap':
                def v(p):
                    q=p-V(0,.046,.085); q=q@rot('x',-14); d=ell(q,(0,.0,.012),(.070,.012,.074)); d=np.maximum(np.abs(q[...,1]+ (q[...,0]/.075)**2*.018)-.0028,ln(q[...,[0,2]]*V(1,.92)-V(0,.008))-.071); return smax(d,-(q[...,2]+.022),.003)
                F.add(v,(-.09,-.01,.03),(.09,.09,.19),.0045,BAG,int(200*s.k)); 
            f0=lambda p: smax(smax(sk(p,.0065)-str_(p,.0012),s.hairline(p,.030,-.012,-.062),.005),p[...,1]-.055,.004); F.add(lambda p: smax(f0(p),-(s.skull(p)+.004),.002),lo,hi,.0045,HAIR,int(420*s.k)); return
        F.add(f,lo,hi,.0042 if s.hi else .0065,HAIR,int(tg*s.k))
    def build(s,hi=True):
        s.hi=hi; s.k=1 if hi else .36; s.F.hk=1 if hi else 1.5; s.F.add(s.face,(-.10,-.18,-.12),(.10,.13,.12),.0040 if hi else .006,SKIN,1300 if hi else 430); 
        if hi: s.eyes()
        else: 
            for sx in(-1,1): s.F.raw(*tube([V(sx*.0235,.0065,.0822),V(sx*.0310,.0072,.0800),V(sx*.0390,.0065,.0762)],np.array([.004,.0085,.004]),5,.8),DARK); B=arc(s.face,sx*.0330,.0315,.0165,.004,m=3); s.F.raw(*tube(B,np.array([.002,.0034,.002]),4,.8),HAIR)
            s.F.raw(*tube(arc(s.face,0,-.0560,.0165,-.003,m=3),np.array([.001,.0040,.001]),4,.7),LIP)
        s.hair(); g=s.o.get('glasses')
        if g and hi:
            for sx in(-1,1):
                c=V(sx*.0335,.004,.0985); a=np.linspace(0,2*np.pi,17); P=np.stack([c[0]+np.sign(np.cos(a))*np.abs(np.cos(a))**.8*.0225,c[1]+np.sign(np.sin(a))*np.abs(np.sin(a))**.8*.0185,c[2]-np.abs(np.cos(a))*0-(c[0]+np.cos(a)*.0225)**2*3.0],-1); s.F.raw(*tube(P,.0013,5,caps=False),DARK); s.F.raw(*tube([V(sx*.0560,.010,.0880),V(sx*.074,.012,.070),V(sx*.083,.010,.0)],.0014,5),DARK)
            s.F.raw(*tube([V(-.011,.006,.0990),V(0,.0085,.1010),V(.011,.006,.0990)],.0013,5),DARK)
        if s.o.get('mask'):
            f=lambda p: smax(smax(smin(s.skull(p),ell(p,(0,-.030,.080),(.018,.030,.024)),.02)-.0065,np.maximum(p[...,1]+.014+np.abs(p[...,0])*.12,-.104-p[...,1]),.004),np.maximum(np.abs(p[...,0])-.064,.030-p[...,2]),.006); s.F.add(f,(-.08,-.13,.01),(.08,.01,.13),.0036,WHITE,int(420*s.k))
        if s.o.get('buds') and hi:
            for sx in(-1,1): s.F.raw(*tube([V(sx*.084,-.004,.004),V(sx*.085,-.014,.008),V(sx*.083,-.034,.012)],np.array([.0042,.0032,.0018]),6),WHITE)
        m=s.F.bake(); v=m['v']; b=np.zeros(len(v)); 
        for c,r,w in ((V(.047,-.026,.070),.024,.75),(V(-.047,-.026,.070),.024,.75),(V(0,-.022,.101),.013,.5),(V(.083,0,-.01),.03,.55),(V(-.083,0,-.01),.03,.55),(V(0,-.10,.06),.018,.25)): b=np.maximum(b,w*np.exp(-(ln(v-c)/r)**2))
        m['b']=np.where(m['c']==SKIN,b,0); m['a']=np.where(m['c']==WHITE,np.maximum(m['a'],.8),m['a']); m['a']=m['a']*np.interp(v[:,1],[-.18,-.13],[.55,1]) if 1 else m['a']; return m
HEADS=dict(
 m_short=dict(hair='short'), m_two=dict(hair='two',buds=1), m_glass=dict(hair='short',glasses=1,smile=.001), m_old=dict(hair='bald',old=1,glasses=1), m_cap=dict(hair='cap',mask=1),
 f_bob=dict(hair='bob',fem=1), f_long=dict(hair='long',fem=1,bang=0), f_pony=dict(hair='pony',fem=1,buds=1), f_old=dict(hair='perm',fem=1,old=1), f_beanie=dict(hair='beanie',fem=1), k_short=dict(hair='two',kid=1), k_long=dict(hair='long',fem=1,kid=1))
if __name__=='__main__':
    from mkhand import pack
    for k in sys.argv[1:] or HEADS: t=time.time(); m=Head(HEADS[k]).build(True); pack(m,f'../h_{k}.json'); print(k,len(m['v']),len(m['t']),round(time.time()-t,1),'s')
