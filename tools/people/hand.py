from sdf import *
SKIN,HAIR,TOP,PANTS,SHOE,SOLE,ACC,BAG,DARK,SCREEN,WHITE,LIP,INNER,METAL,NAIL,CUFF=range(16)
LEN=dict(i=(.040,.025,.021),m=(.044,.028,.022),r=(.041,.026,.022),p=(.032,.020,.019)); RAD=dict(i=(.0093,.0084,.0076),m=(.0095,.0086,.0078),r=(.0090,.0081,.0074),p=(.0080,.0071,.0065))
MCP=dict(i=V(-.0285,.004,-.088),m=V(-.0085,.0072,-.0925),r=V(.0118,.0050,-.0875),p=V(.0300,-.0005,-.0765))
def finger(k,yaw,fl):
    p=[MCP[k]]; th=0; D=[]
    for L,a in zip(LEN[k],fl): th+=np.radians(a); y=np.radians(yaw); d=V(np.sin(y)*np.cos(th),-np.sin(th),-np.cos(y)*np.cos(th)); D.append(d); p.append(p[-1]+d*L)
    return p,D
class Hand:
    def __init__(s,pose):
        """pose: {i:(yaw,[a,b,c]),…, t:[CMC,MCP,IP,TIP]}"""
        s.F={k:finger(k,*pose[k]) for k in 'imrp'}; s.t=[np.asarray(q,float) for q in pose['t']]; s.nrm=pose.get('tn',V(0,1,0))
    def palm(s,p):
        d=box(p,(-.001,-.0015,-.043),(.0365,.0118,.037),.0115)
        d=smin(d,ell(p,(-.022,-.010,-.040),(.020,.014,.032)),.012)       # 엄지 두덩
        d=smin(d,ell(p,(.024,-.009,-.045),(.015,.012,.036)),.012)         # 새끼 쪽 두덩
        d=smin(d,box(p,(0,0,-.004),(.0275,.0165,.030),.0155),.018)          # 손목
        for k in 'imrp': d=smin(d,cone(p,(MCP[k][0]*.35,.0075,-.012),MCP[k]+V(0,.0010,.010),.0035,.0058),.006); d=smin(d,ln((p-(MCP[k]+V(0,.0014,.001)))*V(1.05,1,.85))-.0098,.0045)   # 손등 힘줄과 손가락 뿌리 마디
        return d
    def fing(s,p,k):
        q,D=s.F[k]; R=RAD[k]; d=cone(p,q[0],q[1],R[0]*1.04,R[1]*.98); d=smin(d,cone(p,q[1],q[2],R[1]*.99,R[2]),.0025); d=smin(d,cone(p,q[2],q[3]-D[2]*R[2],R[2]*.99,R[2]*.90),.0025)
        for j,(c,dd,r) in enumerate([(q[1],D[0]+D[1],R[1]),(q[2],D[1]+D[2],R[2])]):   # 마디: 등쪽으로 조금 도드라지고, 양옆이 볼록
            d=smin(d,ln(p-c)-r*1.045,.003)
        return d
    def thumb(s,p):
        a,b,c,e=s.t; d=cone(p,a,b,.0140,.0100); d=smin(d,cone(p,b,c,.0099,.0090),.004); u=n(e-c); d=smin(d,cone(p,c,e-u*.008,.0098,.0082),.004); return d
    def sdf(s,p):
        pl=s.palm(p); out=None
        for k in 'imrp':
            f=smin(pl,s.fing(p,k),.0065); out=f if out is None else smin(out,f,.0012)
        return smin(out,smin(pl,s.thumb(p),.014),.0016)
    def nails(s):
        N=[]
        for k in 'imrp': q,D=s.F[k]; d=D[2]; y=np.radians(0); side=n(np.cross(d,V(0,1,0))) if abs(d[1])<.99 else V(1,0,0); up=n(np.cross(side,d)); up=up if (up@s_up(D))>0 else -up; N.append((q[3]-d*RAD[k][2]*1.25+up*RAD[k][2]*.60,d,up,RAD[k][2]*.80,RAD[k][2]*.42,.0074))
        a,b,c,e=s.t; d=n(e-c); up=n(s.nrm-d*(s.nrm@d)); N.append((e-d*.0115+up*.0052,d,up,.0072,.0038,.0092)); return N
    def bounds(s):
        P=np.array([q for k in 'imrp' for q in s.F[k][0]]+s.t+[V(-.045,-.03,.03),V(.045,.03,-.09)]); return P.min(0)-.014,P.max(0)+.014
def s_up(D):
    # 손가락 등쪽: 굽는 쪽(-y)의 반대
    d=D[2]; u=V(0,1,0)-d*d[1]
    return u if np.linalg.norm(u)>.2 else V(0,0,-1)*np.sign(-d[1] or 1)
def blush(h,v):
    b=np.zeros(len(v))
    for k in 'imrp':
        q,_=h.F[k]
        for c,r,w in ((q[3],.013,.9),(q[1],.008,.35),(q[2],.007,.3),(q[0],.010,.4)): b=np.maximum(b,w*np.exp(-(ln(v-c)/r)**2))
    b=np.maximum(b,.9*np.exp(-(ln(v-h.t[3])/.015)**2)); return b
def nail_mesh(c,d,up,rx,ry,rz):
    side=np.cross(d,up); R=np.stack([side,up,d],-1); U=[];F=[];N=[]; nu,nv=12,4
    for j in range(nv+1):
        ph=j/nv*np.pi/2
        for i in range(nu):
            a=2*np.pi*i/nu; sx=np.sign(np.cos(a))*abs(np.cos(a))**.7; sz=np.sign(np.sin(a))*abs(np.sin(a))**.7; l=V(sx*np.sin(ph),np.cos(ph),sz*np.sin(ph)); U.append(c+R@(l*V(rx,ry,rz))); q=R@(l/V(rx,ry,rz)); N.append(q/np.linalg.norm(q))
    for j in range(nv):
        for i in range(nu): a=j*nu+i; b=j*nu+(i+1)%nu; F+=[[a,b,a+nu],[b,b+nu,a+nu]]
    U,N=np.array(U),np.array(N); return U,fixwind(U,np.array(F),N),N
POSE=dict(
 card=dict(i=(4,[24,26,12]),m=(0,[26,30,14]),r=(-3,[38,46,24]),p=(-9,[44,52,28]),t=[(-.021,-.008,-.022),(-.040,-.026,-.054),(-.034,-.0405,-.0865),(-.020,-.0465,-.1130)],tn=V(-.3,-1,.1)),
 relax=dict(i=(3,[18,26,14]),m=(0,[24,32,18]),r=(-3,[29,36,20]),p=(-8,[33,38,22]),t=[(-.021,-.008,-.022),(-.043,-.020,-.052),(-.048,-.028,-.080),(-.046,-.034,-.105)],tn=V(-1,.2,0)),
 grip=dict(i=(2,[62,78,46]),m=(0,[64,80,48]),r=(-1,[66,80,48]),p=(-3,[66,78,46]),t=[(-.021,-.010,-.022),(-.036,-.034,-.044),(-.022,-.052,-.064),(.002,-.058,-.076)],tn=V(0,-.6,-1)),
 strap=dict(i=(2,[48,64,44]),m=(0,[50,66,44]),r=(-1,[52,66,44]),p=(-3,[54,68,44]),t=[(-.021,-.010,-.022),(-.040,-.036,-.044),(-.030,-.060,-.066),(-.008,-.068,-.084)],tn=V(0,-.6,-1)),   # 손잡이 고리(지름 2 cm)를 쥔 손
 pole=dict(i=(2,[42,72,60]),m=(0,[44,72,60]),r=(-1,[46,72,60]),p=(-3,[48,72,58]),t=[(-.021,-.010,-.022),(-.045,-.030,-.048),(-.037,-.057,-.072),(-.014,-.066,-.091)],tn=V(0,-.8,-.6)),   # 기둥(지름 3 cm)
 phone=dict(i=(6,[30,44,34]),m=(2,[34,50,38]),r=(-2,[36,54,40]),p=(-7,[36,52,40]),t=[(-.021,-.008,-.022),(-.050,-.018,-.046),(-.062,-.030,-.072),(-.056,-.044,-.094)],tn=V(-1,.3,-.2)),
)
GC=dict(strap=V(0,-.031,-.083),pole=V(0,-.0275,-.0935),grip=V(0,-.029,-.070))   # 쥔 손 안쪽의 한가운데(손 좌표)
if __name__=='__main__':
    import json,sys
    for nm in POSE:
        h=Hand(POSE[nm]); print(nm,{k:h.F[k][0][3].round(4).tolist() for k in 'imrp'})
