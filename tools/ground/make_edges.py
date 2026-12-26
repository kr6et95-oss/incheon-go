"""바닥 경계 마감 자료 만들기: python3 make_edges.py 장면 … → assets/walk/edges/<장면>.json (walk-edges.js 가 읽어요)"""
import sys,time,json,numpy as np
from ground import *
KIND={frozenset((A,P)):0,frozenset((G,A)):1,frozenset((G,P)):1,frozenset((G,C)):1,frozenset((A,C)):2,frozenset((P,C)):3,frozenset((P,D)):3,frozenset((C,D)):3,frozenset((A,D)):3,frozenset((G,D)):4}
def runs(E):
    ij=E["i"]*10+E["j"]; v=~E["cov"]&~E["dup"]&(E["j"]>=0)&(E["i"]!=E["j"]); key=np.where(v,ij,-1); r=E["r"]; n=len(r)
    st=np.flatnonzero(np.r_[True,r[1:]!=r[:-1]]); en=np.r_[st[1:],n]; out=[]
    for s,e in zip(st,en):
        k=key[s:e].copy()
        if (k<0).all(): continue
        # 물건에 가려 잠깐 끊긴 자리(한 토막)는 이어요
        for q in range(1,len(k)-1):
            if k[q]<0 and k[q-1]>=0 and k[q-1]==k[q+1] and not E["dup"][s+q] and E["L"][s+q]<1: k[q]=k[q-1]
        idx=np.arange(s,e)
        if (k==k[0]).all(): out.append((idx,int(k[0]),True)); continue
        c=np.flatnonzero(k!=np.roll(k,1))[0]; k=np.roll(k,-c); idx=np.roll(idx,-c); b=np.flatnonzero(np.r_[True,k[1:]!=k[:-1]]); f=np.r_[b[1:],len(k)]
        for x,y in zip(b,f):
            if k[x]>=0: out.append((idx[x:y],int(k[x]),False))
    return out
def simp(P,tx=.02,ty=.012):
    """가운데 점들을 줄여요(평면 tx, 높이 ty 안에서)"""
    keep=np.zeros(len(P),bool); keep[[0,-1]]=True; st=[(0,len(P)-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        A_,B_=P[a],P[b]; d=B_[:2]-A_[:2]; L=np.hypot(*d); Q=P[a+1:b]
        if L<1e-6: t=np.zeros(len(Q)); ds=np.hypot(*(Q[:,:2]-A_[:2]).T)
        else: t=np.clip(((Q[:,:2]-A_[:2])@d)/L/L,0,1); ds=np.hypot(*(Q[:,:2]-A_[:2]-t[:,None]*d).T)
        dh=np.abs(Q[:,2:]-(A_[2:]+t[:,None]*(B_[2:]-A_[2:]))).max(1); s=np.maximum(ds/tx,dh/ty); m=int(s.argmax())
        if s[m]>1: keep[a+1+m]=True; st+=[(a,a+1+m),(a+1+m,b)]
    return P[keep]
GG=None
def lines(E,g=None):
    global GG; GG=g
    L=[]
    for idx,k,closed in runs(E):
        i,j=k//10,k%10; kind=KIND.get(frozenset((i,j)))
        if kind is None or E["ob"][idx].mean()>.6 or E["L"][idx].sum()<.35: continue
        zi,zo=E["zi"][idx],E["zo"][idx]; ok=np.isfinite(zi)&np.isfinite(zo)
        if not ok.any(): continue
        s=np.cumsum(E["L"][idx])-E["L"][idx]/2; zi=np.interp(s,s[ok],zi[ok]); zo=np.interp(s,s[ok],zo[ok]); nd=np.r_[0,np.cumsum(E["L"][idx])]
        def at(z):
            if len(s)<2: return np.interp(nd,s,z)
            y=np.interp(nd,s,z); y[0]=z[0]+(z[0]-z[1])*(s[0]-nd[0])/(s[1]-s[0]); y[-1]=z[-1]+(z[-1]-z[-2])*(nd[-1]-s[-1])/(s[-1]-s[-2]); return np.clip(y,z.min()-.1,z.max()+.1)
        P_=np.c_[np.r_[E["a"][idx],E["b"][idx][-1:]],at(zi),at(zo)]; P_=simp(P_); gc=None
        if kind==4:   # 풀밭 쪽 빛깔: 흙 위로 자라 나온 풀 가장자리를 같은 빛깔로
            tt=E["ti"][idx] if i==G else E["to"][idx]; tt=tt[tt>=0]; gc=GG.col[tt][:,:,:3].reshape(-1,3).mean(0).round().astype(int).tolist() if len(tt) else [58,82,18]
        L.append((kind,i,j,closed,P_,gc))
    return L
def seams(E,g):
    """같은 바닥인데 옛 장면과 새 동네의 이음매라 높이가 어긋난 곳(비스듬한 띠로 이어요)과, 두 바닥 사이가 벌어져 밑이 비치는 틈(덮어요)"""
    out=[]; v=~E["cov"]; ti,to=E["ti"],E["to"]; d=E["b"]-E["a"]; L=np.maximum(np.hypot(*d.T),1e-6); d=d/L[:,None]; rt=np.stack([d[:,1],-d[:,0]],1)   # rt: 바깥쪽
    def h4(q,o,cls,z):   # q 점에서 바깥으로 o 만큼 떨어진 자리의 바닥 높이
        p,t,h=g.at(q+rt_*o); ok=(g.k[t]==cls[p])&(np.abs(h-z[p])<.3); f=first_by(p[ok],h[ok],len(q)); r=z.copy(); r[f>=0]=h[ok][f[f>=0]]; return r
    s=np.flatnonzero(v&~E["dup"]&(E["i"]==E["j"])&(ti>=0)&(to>=0)); s=s[(np.abs(E["zi"]-E["zo"])[s]>.006)&(g.F[ti[s]]!=g.F[to[s]])]
    if len(s):
        rt_=rt[s]; c=E["i"][s]; Y=[h4(E[e][s],o,c,E[z][s]) for e in "ab" for o,z in ((-.05,"zi"),(.05,"zo"))]   # a안 a밖 b안 b밖
        for n,e in enumerate(s):
            up=E["zi"][e]>E["zo"][e]; w=.16+min(.5,abs(E["zi"][e]-E["zo"][e])*4); r=rt_[n]*(1 if up else -1); hi_=(Y[0][n],Y[2][n]) if up else (Y[1][n],Y[3][n]); lo_=(Y[1][n],Y[3][n]) if up else (Y[0][n],Y[2][n]); t=to[e] if up else ti[e]
            A_,B_=E["a"][e]-d[e]*.02,E["b"][e]+d[e]*.02; A0,B0=A_-r*.03,B_-r*.03; A1,B1=A_+r*w,B_+r*w; q=[[A0[0],hi_[0]+.005,A0[1]],[B0[0],hi_[1]+.005,B0[1]],[B1[0],lo_[1]+.004,B1[1]],[A1[0],lo_[0]+.004,A1[1]]]; out.append((q,g.col[t].mean(0),int(g.k[t])))
    s=np.flatnonzero(v&(E["j"]<0)&~E["ob"]&~E["hi"]&(ti>=0)); gap=0
    for o in (.14,.24,.38,.55):
        if not len(s): break
        m=(E["a"][s]+E["b"][s])/2+rt[s]*o; p,t,h=g.at(m); ok=(g.k[t]!=O)&(np.abs(h-E["zi"][s][p])<.2); f=first_by(p[ok],h[ok],len(s)); hit=f>=0
        for n in np.flatnonzero(hit):
            e=s[n]; r=rt[e]; tt=ti[e]; z0=E["zi"][e]; z1=h[ok][f[n]]; A_,B_=E["a"][e],E["b"][e]; fy=lambda q:g.pa[tt]*q[0]+g.pc[tt]*q[1]+g.pb[tt]; ya,yb=fy(A_),fy(B_); dz=z1-z0
            q=[[*(A_-r*.03),0],[*(B_-r*.03),0],[*(B_+r*(o+.06)),0],[*(A_+r*(o+.06)),0]]; q=[[q[0][0],ya+.004,q[0][1]],[q[1][0],yb+.004,q[1][1]],[q[2][0],yb+dz+.004,q[2][1]],[q[3][0],ya+dz+.004,q[3][1]]]; out.append((q,g.col[tt].mean(0),int(E["i"][e]))); gap+=1
        s=s[~hit]
    return out,gap
def export(s,L,g,out,S=()):
    d=dict(v=1,k=[],n=[],p=[],q=[])
    q=np.array([.01,.01,.002,.002])
    for kind,i,j,cl,P_,gc in L:
        I=np.round(P_/q).astype(int); d["k"].append([kind,i,j,int(cl)]+(gc or [])); d["n"].append(len(I)); d["p"]+=np.vstack([I[:1],np.diff(I,axis=0)]).ravel().tolist()
    F_=[(np.array(t),c) for t,c in zip(*g.patches[:2])] if len(g.patches) and len(g.patches[0]) else []
    for q,c,k in S: q=np.array(q); c=np.r_[np.round(c[:3]/6)*6,TAG[k] if c[3]==255 and s not in PORT else c[3]]; F_+=[(q[[0,1,2]],c),(q[[0,2,3]],c)]
    if F_:   # 덮는 조각: 빛깔마다 묶어 세모 자리(1 cm · 높이 2 mm)
        by={}
        for t,c in F_:
            i=np.round(t/[.01,.002,.01]).astype(int)
            if abs((i[1,0]-i[0,0])*(i[2,2]-i[0,2])-(i[2,0]-i[0,0])*(i[1,2]-i[0,2]))<8: continue
            by.setdefault(tuple(np.round(c).astype(int).tolist()),[]).append(i.ravel())
        for c,t in by.items(): t=np.array(t); f=t.reshape(-1,3); d["q"].append([*c,*f[0].tolist(),*np.diff(f,axis=0).ravel().tolist()])
    json.dump(d,open(out,"w"),separators=(",",":"))
if __name__=="__main__":
    import gzip,os; from check_ground import full,report
    for s in sys.argv[1:]:
        g=full(s); report(g,s); E=scan(g); L=lines(E,g); S_,gap=seams(E,g); out=f"{ROOT}/assets/walk/edges/{s}.json"; os.makedirs(os.path.dirname(out),exist_ok=True); export(s,L,g,out)
        n=[0]*5; m=[0]*5
        for l in L: n[l[0]]+=len(l[4])-1; m[l[0]]+=np.hypot(*np.diff(l[4][:,:2],axis=0).T).sum()
        print(s,"줄",len(L),"토막",n,"길이",[round(x) for x in m],"이음매",len(S_)-gap,"틈",gap,"덮개",len(g.patches[0]) if len(g.patches) else 0,"파일",os.path.getsize(out)//1024,"KB gz",len(gzip.compress(open(out,"rb").read()))//1024,flush=True)
