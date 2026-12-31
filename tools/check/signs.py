# 간판이 벽에 붙어 있는지, 가려지지 않았는지 · 문 밑이 땅과 맞는지
import sys,os,re; from objects import *; sys.path.insert(0,TOOLS); import glbread
S=dict(zip("dapdong goryeogung incheon-dohobu camp-market sorae-port central-park jeondeungsa gwangseongbo munhaksan ara-waterway incheon-lock wolmi-observatory wolmi-theme-park wolmi-sea-train paeru palmido-lighthouse sudoguksan-museum icn-terminal".split(),"dapdong ganghwa dohobu campmarket sorae centralpark jeondeung gwangseongbo munhaksan ara lock observatory themepark seatrain chinatown palmido daldongne airport".split()))
W=dict(zip("dapdong goryeogung incheon-dohobu camp-market sorae-port central-park jeondeungsa gwangseongbo munhaksan ara-waterway incheon-lock wolmi-observatory wolmi-theme-park wolmi-sea-train paeru".split(),"dapdong ganghwa dohobu camp sorae songdo jeondeung gwangseong munhak ara wolmi wolmi wolmi wolmi paeru".split()))
def ext(f):
    p=f"{os.path.dirname(TOOLS)}/assets/walk/{f}.glb"
    if not os.path.exists(p): return {}
    js,_=glbread.read_glb(p); return js["scenes"][0].get("extras",{})
class Grid:
    def __init__(g,o,c=3.):
        g.o=o; g.c=c; T=o.T; a=np.floor(T[:,:,[0,2]].min(1)/c).astype(int); b=np.floor(T[:,:,[0,2]].max(1)/c).astype(int); n=(b-a+1); big=(n.prod(1)>400); g.big=np.flatnonzero(big); K=[];I=[]; idx=np.flatnonzero(~big)
        mx=n[idx].max(0)
        for i in range(mx[0]):
            for j in range(mx[1]):
                m=(n[idx,0]>i)&(n[idx,1]>j)
                if m.any(): q=idx[m]; K.append((a[q,0]+i)*100003+(a[q,1]+j)); I.append(q)
        K=np.concatenate(K);I=np.concatenate(I); s=np.argsort(K,kind="stable"); g.K=K[s];g.I=I[s]
    def near(g,x0,x1,z0,z1):
        r=[g.big]; 
        for i in range(int(np.floor(x0/g.c)),int(np.floor(x1/g.c))+1):
            for j in range(int(np.floor(z0/g.c)),int(np.floor(z1/g.c))+1): k=i*100003+j; a,b=np.searchsorted(g.K,[k,k+1]); r.append(g.I[a:b])
        return np.unique(np.concatenate(r))
def ray(T,o,d,tmax):
    """세모들 T(n,3,3) 에 광선 o(m,3) 방향 d(3) → 가장 가까운 거리(m), 세모 번호"""
    e1=T[:,1]-T[:,0];e2=T[:,2]-T[:,0];h=np.cross(np.broadcast_to(d,e2.shape),e2);a=(e1*h).sum(1);ok=np.abs(a)>1e-9;T,e1,e2,h,a=T[ok],e1[ok],e2[ok],h[ok],a[ok];ix=np.flatnonzero(ok); R=np.full(len(o),np.inf);J=np.full(len(o),-1)
    if not len(T): return R,J
    for i in range(len(o)):
        s=o[i]-T[:,0];u=(s*h).sum(1)/a;q=np.cross(s,e1);v=q@d/a;t=(e2*q).sum(1)/a;m=(u>=-1e-4)&(v>=-1e-4)&(u+v<=1.0001)&(t>1e-4)&(t<tmax)
        if m.any(): k=np.where(m,t,np.inf).argmin();R[i]=t[k];J[i]=ix[k]
    return R,J
def signs(s,g,G):
    L=(ext(S[s]+"-movers").get("signs",[])+ext(S[s]).get("signs",[]))+(ext(W[s]+"-town").get("signs",[]) if s in W else []); out=[]
    for it in L:
        if not it.get("w") or it.get("road") or it.get("vertical") and 0: continue
        x,y,z=it["at"]; d,_=g.kd.query([x,z]); 
        if d>25: continue
        a=it.get("yaw",0); n=np.array([np.sin(a),0,np.cos(a)]); r=np.array([np.cos(a),0,-np.sin(a)]); w,h=it["w"]*.42,it["h"]*.36; P=np.array([[x,y,z]+r*i*w+np.array([0,j*h,0]) for i in (-1,-.5,0,.5,1) for j in (-1,0,1)]); q=G.near(x-w-1,x+w+1,z-w-1,z+w+1); T=g.T[q]; m=(T[:,:,1].max(1)>y-h-.6)&(T[:,:,1].min(1)<y+h+.6); T=T[m]
        b,_=ray(T,P+n*.03,-n,1.2); f,_=ray(T,P+n*.03,n,.8); back=np.isfinite(b).mean(); bd=np.median(b[np.isfinite(b)]) if back else 9; fr=(f<.6).mean()
        if back<.35 or bd>.6 or fr>.5: out.append((str(it.get("t",""))[:16],[round(v,1) for v in it["at"]],"뒤",round(back,2),round(float(bd),2),"앞막힘",round(fr,2),"크기",[it["w"],it["h"]],round(d,1)))
    return L,out
def doors(g,G):
    sz=g.hi-g.lo; hor=np.hypot(sz[:,0],sz[:,2]); c=np.flatnonzero((sz[:,1]>1.8)&(sz[:,1]<2.75)&(hor>.65)&(hor<3.2)); ctr=(g.lo+g.hi)/2; gy,d=g.ground(ctr[c,0],ctr[c,2],g.lo[c,1]); c=c[(d<9)&(np.abs(g.lo[c,1]-gy)<4)]; first=np.full(g.nc,-1); u,i=np.unique(g.comp,return_index=True); first[u]=i; order=np.argsort(g.comp,kind="stable"); st=np.searchsorted(g.comp[order],c); en=np.searchsorted(g.comp[order],c+1); out=[]
    for k,a,b in zip(c,st,en):
        t=order[a:b]; N=g.N[t]; A=g.a[t]; v=np.abs(N[:,1])<.2
        if not v.any(): continue
        # 넓은 면의 방향
        i=t[v][A[v].argmax()]; n=g.N[i].copy(); n[1]=0; n/=np.linalg.norm(n); pr=g.T[t].reshape(-1,3)@n; thick=pr.max()-pr.min()
        if thick>.34: continue
        r=np.array([n[2],0,-n[0]]); q=g.T[t].reshape(-1,3)@r; wide=q.max()-q.min()
        if not .65<wide<3: continue
        C=ctr[k]; y0=g.lo[k,1]; best=None
        for sg in (1,-1):
            o=C+n*sg*(thick/2+.35); o[1]=y0+1.0; Q=G.near(o[0]-1.2,o[0]+1.2,o[2]-1.2,o[2]+1.2); T=g.T[Q]; R,_=ray(T,np.array([o,o+r*wide*.3,o-r*wide*.3]),np.array([0.,-1.,0.]),9.); F,_=ray(T,np.array([o]),-n*sg,1.2)
            if np.isfinite(R).any(): gap=float(np.median(R[np.isfinite(R)]))-1.0; best=(gap,sg) if best is None or abs(gap)<abs(best[0]) else best
        if best and (best[0]>.27 or best[0]<-.35): out.append((round(best[0],2),C.round(1).tolist(),"크기",[round(float(wide),2),round(float(sz[k,1]),2),round(float(thick),2)],g.name(k),g.C[t[0]].tolist()))
    return len(c),out
if __name__=="__main__":
    for s in sys.argv[1:]:
        g=Ob(s); G=Grid(g); L,o=signs(s,g,G); print(s,"간판",len(L),"이상",len(o)); [print("  ",*q) for q in o[:25]]; n,D=doors(g,G); print("  문 크기",n,"어긋남",len(D)); [print("   ",*q) for q in sorted(D,key=lambda q:-abs(q[0]))[:25]]; json.dump([o,D],open(f"{D_}/{s}.sd","w"),default=float)
