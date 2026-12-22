import numpy as np
from skimage.measure import marching_cubes
import fast_simplification as fs
V=lambda *a: np.array(a,dtype=np.float64)
def n(v): return v/np.linalg.norm(v)
def ln(p): return np.sqrt((p*p).sum(-1))
def cone(p,a,b,r1,r2):
    a,b=np.asarray(a,float),np.asarray(b,float); pa=p-a; ba=b-a; h=np.clip((pa@ba)/(ba@ba),0,1); return ln(pa-h[...,None]*ba)-(r1+(r2-r1)*h)
def along(p,a,b):
    a,b=np.asarray(a,float),np.asarray(b,float); ba=b-a; return ((p-a)@ba)/np.sqrt(ba@ba)
def ell(p,c,r,R=None):
    q=p-np.asarray(c,float); q=q if R is None else q@R; r=np.asarray(r,float); k0=ln(q/r); k1=ln(q/(r*r)); return k0*(k0-1)/np.maximum(k1,1e-9)
def box(p,c,b,r=0,R=None):
    q=p-np.asarray(c,float); q=q if R is None else q@R; q=np.abs(q)-(np.asarray(b,float)-r); return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def rot(ax,deg):
    t=np.radians(deg); c,s=np.cos(t),np.sin(t); return {'x':np.array([[1,0,0],[0,c,-s],[0,s,c]]),'y':np.array([[c,0,s],[0,1,0],[-s,0,c]]),'z':np.array([[c,-s,0],[s,c,0],[0,0,1]])}[ax]
def prof(ys,vs,y):
    from scipy.interpolate import PchipInterpolator
    f=PchipInterpolator(ys,vs); return f(np.clip(y,ys[0],ys[-1]))
def mesh(f,lo,hi,h,target=None,agg=4,again=3):
    lo,hi=np.asarray(lo,float),np.asarray(hi,float); nn=np.maximum(4,np.ceil((hi-lo)/h).astype(int)+1); ax=[lo[i]+np.arange(nn[i])*h for i in range(3)]; g=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    d=np.concatenate([f(c) for c in np.array_split(g,max(1,len(g)//400000))]).reshape(nn)
    v,t,_,_=marching_cubes(d,0,spacing=(h,h,h)); v=v+lo; t=t[:,::-1] if False else t
    if target and len(t)>target:
        v,t=slim(v,t,int(target),h)
        if len(t)>2.0*target and again: return mesh(f,lo,hi,h*1.35,target,agg,again-1)   # 줄지 않는 모양은 조금 성기게 다시
        v=v.astype(float)
    # 표면으로 다시 붙이기 + 법선
    for _ in range(2): N,dd=grad(f,v); v=v-N*np.clip(dd,-h,h)[:,None]*.9
    N,_=grad(f,v); return v,orient(v,t,N),N
def slim(v,t,target,h):
    from scipy.spatial import cKDTree
    rng=np.random.default_rng(1); ref=v[rng.choice(len(v),min(len(v),5000),replace=False)]; size=ln(v.max(0)-v.min(0)); tol=max(h*1.15,size*.0065)
    for g in (1,1.25,1.6,2.1,3.0):
        for ag in (2,4,5.5,7,8.5):
            a,b=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=int(target*g),agg=ag)
            if len(b)<8 or (len(b)>target*g*1.12 and not (ag>5 and len(b)<target*4)): continue
            p,q,r=a[b[:,0]],a[b[:,1]],a[b[:,2]]; ar=ln(np.cross(q-p,r-p)); i=rng.choice(len(b),9000,p=ar/ar.sum()); u=rng.random((9000,2)); m=u.sum(1)>1; u[m]=1-u[m]; S=p[i]+(q-p)[i]*u[:,:1]+(r-p)[i]*u[:,1:]
            if np.quantile(cKDTree(S).query(ref)[0],.997)<tol+size*.006+1.5*np.sqrt(ar.sum()/2/9000) and np.quantile(cKDTree(v).query(S)[0],.99)<tol*1.3: return a,b
            break
    return v,t
def vol(v,t): a,b,c=(v[t[:,i]].astype(float) for i in range(3)); return abs((a*np.cross(b,c)).sum()/6)+1e-12
def grad(f,v,e=1e-3):
    d=f(v); G=np.stack([f(v+np.eye(3)[i]*e)-f(v-np.eye(3)[i]*e) for i in range(3)],-1); return G/np.maximum(ln(G),1e-9)[:,None],d
def orient(v,t,N):   # 면의 앞뒤는 한 덩어리로 정해요(한 장씩 고치면 치맛단처럼 꺾인 곳이 뒤집혀 구멍이 나요)
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); t=t[:,[0,2,1]] if (fn*(N[t].mean(1))).sum()<0 else t; return t[ln(fn)>1e-10]
def fixwind(v,t,N):
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); s=(fn*(N[t].mean(1))).sum(-1); t=t.copy(); b=s<0; t[b]=t[b][:,[0,2,1]]; ok=ln(fn)>1e-10; return t[ok]
class Fig:
    """조각(모양 함수 f, 색 번호 pal)을 모아 한 덩어리로"""
    def __init__(s,hk=1.0): s.parts=[]; s.f=[]; s.hk=hk
    def add(s,f,lo,hi,h,pal,target,ao=True,k=1.0):
        v,t,N=mesh(f,lo,hi,h*s.hk,target); s.parts.append([v,t,N,pal,k]); 
        if ao: s.f.append((f,np.asarray(lo)-.02,np.asarray(hi)+.02))
        return s
    def raw(s,v,t,N,pal,k=1.0): s.parts.append([np.asarray(v,float),np.asarray(t,int),np.asarray(N,float),pal,k]); return s
    def scene(s,p):
        d=np.full(len(p),1.0)
        for f,lo,hi in s.f:
            m=((p>lo)&(p<hi)).all(-1)
            if m.any(): d[m]=np.minimum(d[m],f(p[m]))
        return d
    def bake(s,ground=None):
        P,T,N,C,A=[],[],[],[],[]; o=0
        for v,t,nn,pal,k in s.parts:
            ao=np.zeros(len(v)); w=0
            for i,e in enumerate([.008,.02,.045,.09]): q=1/(1.5**i); ao+=q*np.clip((e-s.scene(v+nn*e))/e,0,1); w+=q
            a=np.clip(1-ao/w*1.15,.25,1)*k
            P.append(v);T.append(t+o);N.append(nn);C.append(np.full(len(v),pal));A.append(np.clip(a,0,1.0)); o+=len(v)
        return dict(v=np.concatenate(P),t=np.concatenate(T),n=np.concatenate(N),c=np.concatenate(C).astype(np.uint8),a=np.concatenate(A))
def tube(pts,r,seg=6,flat=1.0,up=(0,1,0),caps=True):
    """점들을 잇는 관(머리끈·눈썹·가방끈). r: 숫자 또는 점마다"""
    pts=np.asarray(pts,float); m=len(pts); r=np.full(m,r) if np.isscalar(r) else np.asarray(r); T=np.gradient(pts,axis=0); T/=ln(T)[:,None]; up=np.asarray(up,float); V_,N_=[],[]
    for i in range(m):
        u=up if up.ndim==1 else up[i]; s=np.cross(T[i],u); s=np.cross(T[i],V(.31,.2,.93)) if np.linalg.norm(s)<.05 else s; s=s/max(1e-9,np.linalg.norm(s)); w=np.cross(s,T[i])
        for k in range(seg): a=2*np.pi*k/seg; d=np.cos(a)*s+np.sin(a)*w*flat; V_.append(pts[i]+d*r[i]); nn=np.cos(a)*s*flat+np.sin(a)*w; N_.append(nn/np.linalg.norm(nn))
    F=[]
    for i in range(m-1):
        for k in range(seg): a=i*seg+k; b=i*seg+(k+1)%seg; F+=[[a,b,a+seg],[b,b+seg,a+seg]]
    if caps:
        for i,sg in ((0,-1),(m-1,1)): c=len(V_); V_.append(pts[i]+T[i]*sg*r[i]*.6); N_.append(T[i]*sg); F+=[[c,i*seg+k,i*seg+(k+1)%seg] for k in range(seg)]
    V_,N_=np.array(V_),np.array(N_); return V_,fixwind(V_,np.array(F),N_),N_
