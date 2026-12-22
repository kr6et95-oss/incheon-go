from hand import *
import json,sys,time
def pack(m,name): json.dump(dict(v=np.round(m['v'],5).ravel().tolist(),n=np.round(m['n'],3).ravel().tolist(),t=m['t'].ravel().tolist(),c=m['c'].tolist(),a=np.round(m['a'],3).tolist(),b=np.round(m.get('b',np.zeros(len(m['v']))),3).tolist()),open(name,'w'))
def cardpose():
    P=dict(POSE['card']); P['i']=(7,[9,22,13]); P['m']=(0,[12,23,13]); P['r']=(-7,[22,36,20]); P['p']=(-15,[27,42,24]); th=np.radians(25); fw=V(0,-np.sin(th),-np.cos(th)); N=V(0,np.cos(th),-np.sin(th)); h=Hand({**P}); pads=[h.F[k][0][3]-h.F[k][1][2]*RAD[k][2]-N*RAD[k][2]*.93 for k in 'im']; o=min(p@N for p in pads); 
    c=(pads[0]+pads[1])/2; c=c-N*((c@N)-o); tp=c-fw*.016+V(-.006,0,0); tip=tp-N*(.0082+.002); ip=tip-fw*.022*1.0+V(-.016,0,0)-N*.0045+V(0,.003,0); mcp=V(-.043,-.030,-.050); P['t']=[V(-.021,-.010,-.022),mcp,ip,tip+fw*.007+V(.004,0,0)]; P['tn']=-N+V(-.5,0,0)
    return P,dict(o=c,fw=fw,N=N)
def arm(h,sleeve=True):
    f=h.sdf; lo,hi=h.bounds(); hi=np.maximum(hi,[.05,.03,.075]); F=Fig()
    fore=lambda p: cone(p,(0,.001,-.004),(.002,-.002,.12),.0235,.031)
    sk=lambda p: smax(smin(f(p),ell(p,(.001,-.001,.05),(.030,.022,.075)),.016),p[...,2]-.066,.002)
    return sk,lo,hi
H=.0016
def fp():
    """1인칭 오른팔: 카드를 쥔 손"""
    P,C=cardpose(); h=Hand(P); sk,lo,hi=arm(h); F=Fig(); F.add(sk,lo,hi,H,SKIN,7600)
    for q in h.nails(): F.raw(*nail_mesh(*q),NAIL)
    # 소매: 골이 진 소맷부리 + 주름진 팔
    A,B=V(.001,0,.050),V(.030,-.020,.42); ax=n(B-A)
    def sleeve(p):
        t=along(p,A,B); d=cone(p,A+ax*.02,B,.0385,.056); q=p-A; side=q@V(1,0,0); up=q@V(0,1,0); a=np.arctan2(up,side)
        fold=.0030*np.sin(t*118+1.5*np.sin(a*1.0+.6))*np.exp(-((t-.075)/.055)**2)+.0024*np.sin(t*62+1.9*np.cos(a+1))*np.exp(-((t-.17)/.08)**2)+.0012*np.sin(t*150+a*2)*np.exp(-((t-.10)/.09)**2)
        d=d-fold; return smax(d,-(t-.030),.004)
    def cuff(p):
        t=along(p,A,B); q=p-A-t[...,None]*ax; a=np.arctan2(q[...,1],q[...,0]); r=ln(q*V(1,1.12,1)); prof_=.0345+.0022*np.sin(np.clip((t+.006)/.040,0,1)*np.pi); d=r-prof_-.0007*np.cos(a*44); d=smax(d,np.abs(t-.014)-.020,.004); return smax(d,.0295-r,.002)
    F.add(sleeve,(-.06,-.09,.05),(.10,.07,.40),.0028,TOP,2600); F.add(cuff,(-.05,-.05,.036),(.05,.05,.092),.0014,CUFF,2600)
    m=F.bake(); m['b']=np.where(m['c']==SKIN,blush(h,m['v']),0); m['meta']={k:[round(float(x),5) for x in v] for k,v in C.items()}; return m
