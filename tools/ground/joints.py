"""길과 길이 만나는 자리 다시 그리기: python3 joints.py 장면 … → assets/walk/edges/<장면>.json (2026-12-26)
"길이 칼로 자른 듯 끝나고, 흙길은 옆구리에 그냥 붙어 있다"는 말을 듣고 만들었어요. make_edges.py 가 하던 일을 이어받아, 쓰는 차례는
  dump_ground.mjs(바닥 꺼내기) · ../check/dump_all.mjs(구멍 찾기에 쓸 모든 물건, OB) · 나무 자리(TREES/<장면>.trees, [[x, z] …] 없어도 돼요) → joints.py → ../check/kerb_clean.py w
하는 일
  want()     바닥을 10 cm 칸 그림으로 떠서 톱니·계단꼴 가장자리를 펴고, 두 길이 만나는 오목한 모서리를 둥글게 메우고, 땅에 뚫린 구멍을 막아요
  links()    풀밭에서 뚝 끝나던 길을 몇 걸음 앞의 다른 길까지 잇고, lone() 은 어디에도 이어지지 않은 빈 포장 조각을 풀로 덮어요
  drape()    바뀐 자리를 밑의 땅 모양대로 덮는 조각(q)으로 만들어요
  blends()   풀밭–흙·흙–포장은 돌을 놓지 않고 두 바닥이 섞여 번지는 띠(종류 4·5)로, mouths() 는 길 어귀를 낮춤 경계석(비스듬히 눕힌 돌, 종류 6)으로 곧게 마감해요
  unzig()    왔다 갔다 하는 경계석 줄만 펴고, slim() 은 보이지 않는 조각을 빼요
주의(2026-12-27, w372): 이 도구를 그대로 돌리면 나무 데크·염전 물·횡단보도 줄·광장 무늬처럼 "일부러 놓은 바닥"까지 포장이나 돌띠로 덮어요.
  지금 배포된 자료는 돌린 뒤에 그런 자리를 앞 모습으로 되돌리고 손본 거예요. 다시 돌렸다면 앞 자료와 위에서 겹쳐 보고(빛깔이 16 넘게 바뀐 자리), 학생이 걷는 길에서 눈높이로 꼭 확인하세요.
"""
import sys,os,json,time,gzip,pickle,ctypes,subprocess,numpy as np,cv2,shapely,rasterio.features as rf
from affine import Affine; from scipy import ndimage as nd; from shapely import STRtree; from shapely.geometry import Polygon,Point,LineString
from ground import *; from ground import mk as mk_; import make_edges as e3
HERE=os.path.dirname(os.path.abspath(__file__))
def clib(n):
    so=os.path.join(HERE,n+".so")
    if not os.path.exists(so): subprocess.run(["gcc","-O3","-march=native","-shared","-fPIC",os.path.join(HERE,n+".c"),"-o",so,"-lm"],check=True)
    return ctypes.CDLL(so)
lib=clib("rast"); mk=clib("mark"); from check_ground import full
CACHE=os.environ.get("JOINTS_CACHE",GD); TREES=os.environ.get("TREES",GD)
def get(s):
    f=f"{CACHE}/{s}.pkl"; src=f"{GD}/{s}.json"; os.makedirs(CACHE,exist_ok=True)
    if os.path.exists(f) and os.path.getmtime(f)>os.path.getmtime(src): return pickle.load(open(f,"rb"))
    g=full(s); del g.tree
    if hasattr(g,"bnd"): del g.bnd
    pickle.dump(g,open(f,"wb")); return g
def load_(s):
    g=get(s); g.tree=STRtree(g.poly); return g
def ends(g,w=(0.8,14)):
    """띠 모양 길이 잘린 듯 끝나는 자리: 이어진 두 모서리가 다 꺾이고 사이 변이 길 너비만큼인 곳"""
    out=[]
    for i in (A,P,C,D):
        for u in g.U[i]:
            if u.area<6: continue
            for R in [u.exterior]:
                q=np.array(shapely.simplify(LineString(R.coords),.12).coords)[:-1]; n=len(q)
                if n<4: continue
                ccw=R.is_ccw; q=q if ccw else q[::-1]
                e=np.roll(q,-1,0)-q; L=np.hypot(*e.T); d=e/np.maximum(L,1e-6)[:,None]; tu=np.degrees(np.arctan2(np.roll(d,1,0)[:,0]*d[:,1]-np.roll(d,1,0)[:,1]*d[:,0],(np.roll(d,1,0)*d).sum(1)))   # tu[k]: 꼭짓점 k 에서 꺾인 각(+ 왼쪽=볼록)
                for k in range(n):
                    if not w[0]<L[k]<w[1]: continue
                    a,b=tu[k],tu[(k+1)%n]
                    if a<35 or b<35 or not 130<a+b<230: continue
                    if min(L[k-1],L[(k+1)%n])<max(1.,.35*L[k]): continue
                    out.append((i,q[k],q[(k+1)%n],np.array([d[k][1],-d[k][0]])))   # 바깥쪽
    return out
def touch(g,i,a,b,nn):
    """끝 변 바깥 .25 m 에 무엇이 있는지"""
    m=max(3,int(np.hypot(*(b-a))/.4)); t=(np.arange(m)+.5)/m; pin=a+(b-a)*t[:,None]-nn*.25; q=a+(b-a)*t[:,None]+nn*.25
    def top(q,cap=None):
        p,tt,h=g.at(q); ok=g.k[tt]!=O
        if cap is not None: ok&=np.abs(h-cap[p])<.45
        f=first_by(p[ok],h[ok],len(q)); r=np.full(len(q),-1); z=np.full(len(q),np.nan); m_=f>=0; r[m_]=g.k[tt[ok][f[m_]]]; z[m_]=h[ok][f[m_]]; return r,z
    k0,z0=top(pin); z0=np.where(np.isfinite(z0),z0,np.nanmean(z0) if np.isfinite(z0).any() else 0); k1,z1=top(q,z0); return k0,z0,k1,z1
# 바닥 경계 다듬기: 들쭉날쭉한 톱니·계단꼴 경계를 펴고, 길과 길이 만나는 오목한 모서리를 둥글게 메워요
pp=lambda a:a.ctypes.data_as(ctypes.c_void_p); S=.1
def raster(g,x0,z0,W,H):
    bb=g._bb if hasattr(g,"_bb") else np.c_[g.XY.min(1),g.XY.max(1)]; g._bb=bb; m=(bb[:,0]<x0+W*S)&(bb[:,2]>x0)&(bb[:,1]<z0+H*S)&(bb[:,3]>z0)
    idx=np.flatnonzero(m&(g.k<5)); top=np.full(W*H,-1e9,np.float32); who=np.full(W*H,-1,np.int32); sec=top.copy(); sw=who.copy()
    if len(idx): lib.rast(len(idx),pp(np.ascontiguousarray(g.T[idx])),pp(np.ascontiguousarray(g.k[idx].astype(np.int32))),W,H,ctypes.c_double(x0),ctypes.c_double(z0),ctypes.c_double(S),pp(top),pp(who),pp(sec),pp(sw))
    who=np.where(who>=0,idx[np.maximum(who,0)] if len(idx) else -1,-1); sw=np.where(sw>=0,idx[np.maximum(sw,0)] if len(idx) else -1,-1); g._sec=(sec.reshape(H,W),sw.reshape(H,W)); o=np.flatnonzero(m&(g.k==O)); ob=np.zeros(W*H,np.uint8)
    if len(o): mk.mark(len(o),pp(np.ascontiguousarray(g.T[o])),W,H,ctypes.c_double(x0),ctypes.c_double(z0),ctypes.c_double(S),pp(top),ctypes.c_float(.05),ctypes.c_float(2.),pp(ob))
    return top.reshape(H,W),who.reshape(H,W),ob.reshape(H,W)>0
def reachm(g,x0,z0,W,H,top):
    R,cell=g.R; m=(R[:,0]>x0-1)&(R[:,0]<x0+W*S+1)&(R[:,1]>z0-1)&(R[:,1]<z0+H*S+1); r=R[m]; c=.5; n1,n2=int(H*S/c)+4,int(W*S/c)+4; ok=np.zeros((H,W),bool)
    if not len(r): return ok
    i=((r[:,1]-z0)/c).astype(int)+2; j=((r[:,0]-x0)/c).astype(int)+2; hi=np.full((n1,n2),-1e9); lo=np.full((n1,n2),1e9); I=(np.clip(i,0,n1-1),np.clip(j,0,n2-1)); np.maximum.at(hi,I,r[:,2]); np.minimum.at(lo,I,r[:,2]); q=int(cell/c)+1; hi=nd.maximum_filter(hi,2*q+1); lo=nd.minimum_filter(lo,2*q+1); k=int(c/S); up=lambda a:np.kron(a[2:-2,2:-2],np.ones((k,k)))[:H,:W]; return (top<up(hi)+.3)&(top>up(lo)-.3)
disk=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)).astype(np.uint8)
dil=lambda m,r:cv2.dilate(m.astype(np.uint8),disk(r))>0
# 바닥 경계 다시 그리기 (tools/check/ground_joints.py 로 옮겨요)
# 1) 번진 세모(옛 장면의 시멘트→풀 번짐)를 화소마다 갈라 또렷한 두 바닥으로  2) 톱니·계단꼴 경계 펴기  3) 길이 만나는 오목한 모서리를 둥글게  → 덮는 조각과 새 경계줄
UP=2
def clipr(g,a,b,c,d):
    try: return shapely.clip_by_rect(g,a,b,c,d)
    except Exception: return shapely.intersection(shapely.make_valid(g),shapely.box(a,b,c,d))
def pixcol(g,who,x0,z0):
    H,W=who.shape; j,i=np.meshgrid(np.arange(W),np.arange(H)); m=who>=0; t=who[m]; T=g.T[t]; px=x0+(j[m]+.5)*S; pz=z0+(i[m]+.5)*S
    A=T[:,0]; b=T[:,1]-A; c=T[:,2]-A; Dn=b[:,0]*c[:,2]-b[:,2]*c[:,0]; Dn=np.where(np.abs(Dn)<1e-9,1e-9,Dn); u=((px-A[:,0])*c[:,2]-(pz-A[:,2])*c[:,0])/Dn; v=(b[:,0]*(pz-A[:,2])-b[:,2]*(px-A[:,0]))/Dn; w=np.stack([1-u-v,u,v],1).clip(0,1); C=(g.col[t][:,:,:3]*w[:,:,None]).sum(1)
    out=np.zeros((H,W,3),np.float32); out[m]=C; return out
def hazy(g):
    if hasattr(g,"_hz"): return g._hz
    c=g.col[:,:,:3].astype(float); mx=np.maximum(c.max(2),1); hue=(c[:,:,1]-c[:,:,0])/mx; sat=(mx-c.min(2))/mx; tag=g.col[:,0,3]; g._hz=(np.maximum(np.ptp(hue,axis=1),np.ptp(sat,axis=1))>.12)&(tag==111)&(g.k<5); return g._hz
def base(g,x0,z0,W,H):
    top,who,ob=raster(g,x0,z0,W,H); k=np.where(who>=0,g.k[who],-1).astype(int); hz=np.where(who>=0,hazy(g)[who],False); col=pixcol(g,who,x0,z0)
    c=col/255; r,gg,b=c[...,0],c[...,1],c[...,2]
    grassy=(gg>r*1.06)&(gg>b*1.22); k0=k.copy(); k=np.where(hz,np.where(grassy,G,C),k); return top,who,ob,k0,k,hz,col
def protect(k,top):
    th=np.zeros_like(k,bool)
    for i in (P,C):   # 차도보다 솟은 가는 돌줄(이미 놓여 있던 경계석 토막)은 짧아도 그대로
        m=k==i
        if not m.any(): continue
        t=m&~dil(cv2.erode(m.astype(np.uint8),disk(2))>0,3); L,n=nd.label(t,np.ones((3,3)))
        for q,s in enumerate(nd.find_objects(L)):
            if max(s[0].stop-s[0].start,s[1].stop-s[1].start)*S<.5: continue
            s=tuple(slice(max(0,v.start-3),v.stop+3) for v in s); b=L[s]==q+1; r=dil(b,2)&~b&(k[s]>=0)
            if r.any() and np.median(top[s][b])-np.percentile(top[s][r],10)>.05: th[s]|=b
    for i in range(5):
        m=k==i
        if not m.any(): continue
        # 폭 1.3 m 안쪽의 긴 띠(화단·갓돌 길)는 일부러 놓은 것
        rr=6 if i in (G,A,P,C) else 3; op=dil(cv2.erode(m.astype(np.uint8),disk(rr))>0,rr+1); t=m&~op; L,n=nd.label(t,np.ones((3,3)))
        if not n: continue
        for q,s in enumerate(nd.find_objects(L)):
            if np.hypot(s[0].stop-s[0].start,s[1].stop-s[1].start)*S<=3.: continue
            b=L[s]==q+1
            if i==G:   # 풀 띠: 흙길 옆에 낀 풀 쐐기나 실낱은 화단이 아니에요
                s2=tuple(slice(max(0,v.start-4),v.stop+4) for v in s); b2=L[s2]==q+1; r=dil(b2,3)&~b2
                if (k[s2][r]==D).mean()>.04 or cv2.distanceTransform(b2.astype(np.uint8),cv2.DIST_L2,3).max()*S<.17: continue
            th[s]|=b
    return th
def shard(b,k,top):
    """풀밭에 외따로 놓인 세모·조각난 포장(네모난 돌판은 그대로)"""
    ring=dil(b,1)&~b; r2=dil(b,3)&~b
    if (k[ring]==G).mean()<.97: return False
    c,_=cv2.findContours(b.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); (w,h)=cv2.minAreaRect(c[0])[1]
    return b.sum()/max((w+1)*(h+1),1)<.74 and abs(float(np.median(top[b]))-float(np.median(top[r2])))<.10
def oball(s):
    """장면의 모든 세모(건물·물건·먼 땅까지): 땅에 뚫린 구멍을 찾을 때 써요"""
    sys.path.insert(0,os.path.join(HERE,"../check"))
    try:
        from feet import Ob; g=Ob(s); T=np.asarray(g.T,np.float32); return T,np.c_[T[:,:,0].min(1),T[:,:,2].min(1),T[:,:,0].max(1),T[:,:,2].max(1)]
    except Exception as e: print("  물건 자료 없음",e); return None
def holes(oa,val,top,x0,z0,near_):
    """둘레가 다 땅인데 아무것도 없어서 밑이 들여다보이는 자리"""
    H,W=val.shape; out=np.zeros_like(val)
    if oa is None: return out
    T,bb=oa; m=(bb[:,0]<x0+W*S)&(bb[:,2]>x0)&(bb[:,1]<z0+H*S)&(bb[:,3]>z0)
    ref=top[near_[0],near_[1]].astype(np.float32); o=np.zeros(W*H,np.uint8); Tm=np.ascontiguousarray(T[m].astype(np.float64)); r_=np.ascontiguousarray(ref.ravel()); mk.mark(len(Tm),pp(Tm),W,H,ctypes.c_double(x0),ctypes.c_double(z0),ctypes.c_double(S),pp(r_),ctypes.c_float(-.9),ctypes.c_float(80.),pp(o))
    e=(~val)&(o.reshape(H,W)==0); L,n=nd.label(e)
    if not n: return out
    a=nd.sum_labels(e,L,range(1,n+1))*S*S; ob_=nd.find_objects(L)
    for q in np.flatnonzero((a>.02)&(a<60)):
        s=ob_[q]
        if s[0].start<2 or s[1].start<2 or s[0].stop>H-2 or s[1].stop>W-2: continue
        s=tuple(slice(max(0,v.start-3),v.stop+3) for v in s); b=L[s]==q+1; ring=dil(b,2)&~b; v_=val[s][ring]
        if v_.mean()<.5: continue
        h=top[s][ring&val[s]]
        if np.ptp(h)<1.6: out[s]|=b
    return out
def untangle(g,k,top,who,x0,z0):
    """비스듬한 두 판이 종이 한 장 차이로 서로 뚫고 지나가며 만든 세모 조각(붉은 길 위의 아스팔트 조각, 풀밭에 솟은 석재 조각)은 둘러싼 바닥으로"""
    H,W=k.shape; bb=g._bb; m_=(bb[:,0]<x0+W*S)&(bb[:,2]>x0)&(bb[:,1]<z0+H*S)&(bb[:,3]>z0); ks=np.full((H,W),-1); sec=np.full((H,W),-1e9,np.float32)   # ks: 맨 위와 다른 갈래 가운데 가장 높은 바닥
    for i in range(5):
        ix=np.flatnonzero(m_&(g.k==i))
        if not len(ix): continue
        t_=np.full(W*H,-1e9,np.float32); w_=np.full(W*H,-1,np.int32); a_=t_.copy(); b_=w_.copy(); lib.rast(len(ix),pp(np.ascontiguousarray(g.T[ix])),pp(np.ascontiguousarray(g.k[ix].astype(np.int32))),W,H,ctypes.c_double(x0),ctypes.c_double(z0),ctypes.c_double(S),pp(t_),pp(w_),pp(a_),pp(b_))
        t_=t_.reshape(H,W); z=(k!=i)&(t_>sec); ks[z]=i; sec[z]=t_[z]
    amb=(k>=0)&(ks>=0)&(top-sec<.05)
    if not amb.any(): return k
    k=k.copy(); K0=[None]
    if g.name in CRAFTED:   # 차이나타운: 붉은 길과 아스팔트 길이 같은 높이로 겹쳐 있어요. 톱니처럼 갈마드는 자리에서는 붉은 길이 이겨요(가운데 가는 띠는 그대로)
        hv=(k==P)|(k==C); u=hv&amb&(ks==A); a_=(k==A)&amb&((ks==P)|(ks==C)); x=dil(u,1)&a_
        if x.sum()>15:
            z=a_&(cv2.morphologyEx((k==A).astype(np.uint8),cv2.MORPH_OPEN,disk(6))>0)&dil(x,35); z=dil(z,2)&a_; k0=k.copy(); k[z]=ks[z]; ks[z]=A; g._tan=getattr(g,"_tan",0)+z.sum()*S*S
        q=(g.col[np.maximum(who,0)].astype(int).mean(2)[...,:3].astype(int)//40); K0.append(q[...,0]*36+q[...,1]*6+q[...,2])
    for rep in range(3):
        ch=0
        for i,kc in [(i,None) for i in range(5)]+([(i,c) for i in (P,C) for c in np.unique(K0[1][(k==i)&amb])] if len(K0)>1 else []):
            m=(k==i) if kc is None else (k==i)&(K0[1]==kc); L,n=nd.label(m)
            if not n: continue
            E=m&dil(~m,1); ec=np.bincount(L[E],minlength=n+1); ac=np.bincount(L[E&amb],minlength=n+1); sz=np.bincount(L.ravel(),minlength=n+1); ob_=nd.find_objects(L)
            wd=cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,3) if kc is None else None
            for q in np.flatnonzero((ac>.45*np.maximum(ec,1))&(sz<3000)&(sz>=3)):
                if not q: continue
                s=ob_[q-1]
                if (s[0].start<1 or s[1].start<1 or s[0].stop>H-1 or s[1].stop>W-1) and not (wd is not None and wd[s][L[s]==q].max()<4.5): continue   # 가늘고 긴 조각은 칸을 넘어가도 같게 다뤄요
                s=tuple(slice(max(0,v.start-9),v.stop+9) for v in s); b=L[s]==q; K_=k[s]; r=dil(b,1)&~b; cr=r&amb[s]&(ks[s]==i)
                if cr.sum()<.45*r.sum(): continue
                j=int(np.bincount(K_[cr],minlength=5).argmax())
                if (dil(b,8)&(K_==j)).sum()<.7*b.sum() or ((K_==j)&cr).sum()<.35*r.sum(): continue
                k[s][b]=j; ks[s][b]=i; ch+=1; g._tan=getattr(g,"_tan",0)+b.sum()*S*S
        if not ch: break
    return k
CRAFTED={"paeru"}   # 자유공원·차이나타운: 화단 갓돌까지 손으로 맞춰 놓은 옛 장면 자리는 메우지 않아요
def want(g,x0,z0,W,H,trees,sig=.5,R1=2.2):
    top,who,ob,k0,k,hz,col=base(g,x0,z0,W,H); sec_,sw_=g._sec; tan=k; k=untangle(g,k,top,who,x0,z0); tan=(tan!=k); val=k>=0; slit=(cv2.morphologyEx(val.astype(np.uint8),cv2.MORPH_CLOSE,disk(4),borderType=cv2.BORDER_REPLICATE)>0)&~val; hole=holes(getattr(g,'_oa',None),val,top,x0,z0,nd.distance_transform_edt(~val,return_distances=False,return_indices=True)) if (~val).any() and val.any() else np.zeros_like(val)
    g._hole=getattr(g,'_hole',0)+hole.sum()*S*S
    if slit.any() or hole.any():   # 비탈진 옆면 때문에 비어 보이는 가는 틈: 이웃 바닥으로 이어요(높이가 비슷할 때만)
        w_=cv2.GaussianBlur(val.astype(np.float32),(0,0),2.); t2=cv2.GaussianBlur(np.where(val,top,0).astype(np.float32),(0,0),2.)/np.maximum(w_,1e-6); hi_=nd.maximum_filter(np.where(val,top,-1e9),9); lo_=nd.minimum_filter(np.where(val,top,1e9),9); slit&=(w_>.02)&((hi_-lo_<.32)&dil(k==D,6)|(hi_-lo_<.15)&(g.name!='central-park'))   # 센트럴파크 물가는 갓돌 사이가 본디 벌어져 있어요
        if hole.any(): w2=cv2.GaussianBlur(val.astype(np.float32),(0,0),9.); t2=np.where(hole,cv2.GaussianBlur(np.where(val,top,0).astype(np.float32),(0,0),9.)/np.maximum(w2,1e-6),t2); slit|=hole
        ix=nd.distance_transform_edt(~val,return_distances=False,return_indices=True); k=np.where(slit,k[ix[0],ix[1]],k); who=np.where(slit,who[ix[0],ix[1]],who); col=np.where(slit[...,None],col[ix[0],ix[1]],col); top=np.where(slit,t2,top)
    rm=reachm(g,x0,z0,W,H,top)
    hi=nd.maximum_filter(np.where(who>=0,top,-1e9),3); lo=nd.minimum_filter(np.where(who>=0,top,1e9),3); cliff=(who>=0)&(hi-lo>.17); thin=protect(k,top)&~dil(hz,3)
    hard_lock=dil(cliff,2)|dil(ob,1)|(k<0)|thin|((who>=0)&(g.F[np.maximum(who,0)]==0) if g.name in CRAFTED else False); lock=hard_lock|~dil(rm,4); wall=np.zeros((H,W),np.uint8)
    for tx,tz in trees: 
        i,j=int((tz-z0)/S),int((tx-x0)/S)
        if -9<i<H+9 and -9<j<W+9: cv2.circle(wall,(j,i),6,1,-1)
    sg=dil(hz,6); B=np.stack([cv2.GaussianBlur((k==i).astype(np.float32),(0,0),sig/S) for i in range(5)]); n=np.where(k>=0,B.argmax(0),-1)
    if hz.any(): B=np.stack([cv2.GaussianBlur((k==i).astype(np.float32),(0,0),.9/S) for i in range(5)]); n=np.where(sg&(k>=0),B.argmax(0),n)
    d_=(k==D).astype(np.uint8)   # 넓은 흙마당의 계단꼴 가장자리는 더 크게 둥글려요(좁은 오솔길은 그대로)
    if d_.any():
        wd=cv2.dilate(cv2.morphologyEx(d_,cv2.MORPH_OPEN,disk(16)),disk(12))>0
        if wd.any(): b_=[cv2.GaussianBlur((k==i).astype(np.float32),(0,0),11.) for i in (G,D)]; z=wd&((k==G)|(k==D))&~dil((k!=G)&(k!=D),6); n=np.where(z,np.where(b_[1]>b_[0],D,G),n)
    # 네모반듯한 판의 모서리는 깎지 않아요: 단단한 바닥은 뾰족한 가시일 때만 잘라요
    hd_=(k>0)&(k!=D); wh_=cv2.GaussianBlur(hd_.astype(np.float32),(0,0),4.); gup=np.where((k==G)&(wh_>1e-3),top-cv2.GaussianBlur(np.where(hd_,top,0).astype(np.float32),(0,0),4.)/np.maximum(wh_,1e-3),0)   # 풀밭이 옆 포장보다 얼마나 솟았는지
    stp=np.zeros_like(k,bool)   # 턱이 진 보도 모서리: 깎거나 메우면 높이가 어긋난 귀퉁이가 드러나므로 그대로 둬요
    for j in range(5):
        z=(n==j)&(k!=j)&(k>0)&~hz
        if not z.any(): continue
        mj=(k==j).astype(np.float32); wj=cv2.GaussianBlur(mj,(0,0),4.); stp|=z&(wj>1e-3)&(np.abs(top-cv2.GaussianBlur(np.where(k==j,top,0).astype(np.float32),(0,0),4.)/np.maximum(wj,1e-3))>.04)
    ch=(n!=k)&~lock&~stp&~((k==G)&(n>0)&(n!=D)&(gup>.03)); ch&=dil(cv2.erode(ch.astype(np.uint8),disk(1))>0,2); n2=k.copy(); soft_=lambda q:(q==G)|(q==D)
    for sel,mn in ((ch&soft_(k)&soft_(n),.05),(ch&(k==G)&~soft_(n),.05),(ch&~soft_(k)&~sg,.15),(ch&(k==D)&~soft_(n),.05),(ch&sg,.05)):
        L,m=nd.label(sel)
        if not m: continue
        a=nd.sum_labels(sel,L,range(1,m+1))*S*S; ob_=nd.find_objects(L)
        for q in np.flatnonzero(a>=mn): s=ob_[q]; b_=L[s]==q+1; n2[s][b_]=n[s][b_]
    fil=np.zeros_like(k,bool); lk2=lock|(wall>0)
    # 찻길·보도 위로 흙 오솔길이 겹쳐 깔린 자리: 길이 이겨요(아스팔트 위에 흙띠가 얹혀 보이지 않게)
    if (k==D).any():
        d_=(k==D).astype(np.uint8); trail=(d_>0)&~(cv2.morphologyEx(d_,cv2.MORPH_OPEN,disk(22),borderType=cv2.BORDER_REPLICATE)>0); ks=np.where(sw_>=0,g.k[sw_],-1); on=trail&np.isin(ks,(A,P))&(top-sec_<.22)&(top-sec_>-.01); hp=((k==A)|(k==P)).astype(np.uint8)
        if hp.any() and trail.any(): th_=trail&(cv2.morphologyEx(hp,cv2.MORPH_CLOSE,disk(17),borderType=cv2.BORDER_REPLICATE)>0); ix_=nd.distance_transform_edt(hp==0,return_distances=False,return_indices=True); ks=np.where(th_&~on,k[ix_[0],ix_[1]],ks); on|=th_
        on=cv2.morphologyEx(on.astype(np.uint8),cv2.MORPH_OPEN,disk(3))>0; L,m=nd.label(on)
        for q,ob_ in enumerate(nd.find_objects(L)):
            b_=L[ob_]==q+1
            if b_.sum()*S*S<1.: continue
            n2[ob_][b_]=ks[ob_][b_]; hard_lock[ob_][b_]=False; fil[ob_]|=b_; g._road=getattr(g,"_road",0)+b_.sum()*S*S
    for p in getattr(g,"_lo",[]):
        b=p.bounds
        if b[2]<x0 or b[0]>x0+W*S or b[3]<z0 or b[1]>z0+H*S: continue
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.array(p.exterior.coords)-[x0,z0])/S*8-4).astype(np.int32)],1,cv2.LINE_8,3); n2[(m>0)&(n2>0)]=G
    # 풀밭에서 뚝 끝나던 길: 몇 걸음 앞의 다른 길까지 이어요(reachout.py)
    for p,i in getattr(g,"_ln",[]):
        b=p.bounds
        if b[2]<x0 or b[0]>x0+W*S or b[3]<z0 or b[1]>z0+H*S: continue
        m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round((np.array(p.exterior.coords)-[x0,z0])/S*8-4).astype(np.int32)],1,cv2.LINE_8,3); m=(m>0)&(n2==G)&~hard_lock; n2[m]=i; fil|=m
    for r in (R1,1.4,.8):
        hard=n2>=1; f=(cv2.morphologyEx(hard.astype(np.uint8),cv2.MORPH_CLOSE,disk(int(r/S)),borderType=cv2.BORDER_REPLICATE)>0)&(n2==0)&~lock; f=cv2.morphologyEx(f.astype(np.uint8),cv2.MORPH_OPEN,disk(1))>0; L,m=nd.label(f)
        if not m: continue
        ob_=nd.find_objects(L); a=nd.sum_labels(f,L,range(1,m+1))*S*S; Lg,ng=nd.label(cv2.erode((n2==G).astype(np.uint8),disk(7),borderValue=1)); ga=np.bincount(Lg.ravel(),minlength=ng+1)*S*S
        for q in np.flatnonzero((a>=.08)&(a<=18)):
            s=tuple(slice(max(0,v.start-3),v.stop+3) for v in ob_[q]); b_=L[s]==q+1; ln=np.hypot(b_.any(1).sum(),b_.any(0).sum())*S; ring=dil(b_,1)&~b_; h=(n2[s][ring]>=1).mean()
            gi=np.bincount(Lg[s][b_],minlength=ng+1)*S*S; gi[0]=0
            if ((gi>.5*ga)&(ga>1.)&(gi>0)).any() and not (n2[s][ring]==D).mean()>.12: continue   # 뾰족한 귀퉁이가 아니라 작은 화단 하나를 통째로 덮는 셈이면 그대로 둬요
            gz=b_&(k[s]==G)&(wh_[s]>1e-3)
            if (n2[s][b_]==G).mean()>.5 and gz.any() and np.median(gup[s][gz])>.04: continue   # 갓돌로 돋운 화단 귀퉁이: 덮으면 솟은 테가 남아요
            if ln>r*4.2 or h>.93 or (lock[s][ring]).mean()>.06 or (wall[s][b_]>0).any(): continue
            gl,gn=nd.label(ring&(n2[s]==G),np.ones((3,3))); gs=nd.sum_labels(gl>0,gl,range(1,gn+1)) if gn else []
            if sum(v>=3 for v in gs)>=2 and not (n2[s][ring]==D).mean()>.12: continue   # 두 길 사이로 이어지는 화단 띠의 한 토막: 메우면 띠가 토막나요
            c=np.bincount(n2[s][ring][n2[s][ring]>=1],minlength=5)
            if not c.sum(): continue
            c2=c.copy(); c2[A]=0; cc=D if c[D]>.2*c.sum() else int(c2.argmax()) if c[A] and c2.sum()>.12*c.sum() else int(c.argmax())
            hd=dil(b_,3)&~b_&(k[s]==cc)
            if cc!=D and hd.any():   # 메울 풀밭이 이어 붙일 길보다 솟아 있으면 이음매에 풀빛 옆면이 드러나요
                gd=nd.gaussian_filter(np.where(hd,top[s],0).astype(np.float32),3.)/np.maximum(nd.gaussian_filter(hd.astype(np.float32),3.),1e-6); e_=dil(hd,3)&b_&(k[s]==G)
                if e_.any() and np.median((top[s]-gd)[e_])>.022: continue
            n2[s][b_]=cc; fil[s]|=b_   # 찻길 어귀의 귀퉁이는 길 쪽 바닥으로(차도 가장자리는 곧게 남아요)
    # 메운 자리의 안쪽 경계도 고르게
    if fil.any():
        B=np.stack([cv2.GaussianBlur((n2==i).astype(np.float32),(0,0),3.) for i in range(5)]); n3=np.where(n2>=0,B.argmax(0),-1); z=dil(fil,6)&~lock&~((n2==A)!=(n3==A)); n2=np.where(z,n3,n2)   # 차도 가장자리 줄은 그대로
    # 부스러기(.35 m² 아래 외톨이)는 둘레 바닥으로
    for i in range(5):
        L,m=nd.label((n2==i)&~thin)
        if not m: continue
        a=nd.sum_labels(n2==i,L,range(1,m+1))*S*S; ob_=nd.find_objects(L)
        near_hz=dil(hz,25) if hz.any() else np.zeros_like(k,bool)
        for q in np.flatnonzero(a<(5. if hz.any() and i>0 else 3. if i in (A,P,C) else .5)):
            s=tuple(slice(max(0,v.start-2),v.stop+2) for v in ob_[q]); b_=L[s]==q+1
            if (hard_lock[s][b_]).mean()>.3 or a[q]>=.5 and near_hz[s][b_].mean()<.2 and not shard(b_,n2[s],top[s]): continue
            ring=dil(b_,1)&~b_; c=np.bincount(n2[s][ring][n2[s][ring]>=0],minlength=5)
            if c.sum() and n2[s][ring].min()>=0: n2[s][b_]=int(c.argmax())
    return dict(tan=tan,slit=slit,top=top,who=who,k0=k0,k=k,n=n2,hz=hz&~hard_lock,lock=lock,col=col,ob=ob,rm=rm)
def tiles(g,TS=60.):
    R=g.R[0]; a=np.unique(np.floor(R[:,:2]/TS).astype(int),axis=0); q=set(); [q.add((x+dx,z+dz)) for x,z in a.tolist() for dx in (0,) for dz in (0,)]; return [(x*TS,z*TS,TS) for x,z in sorted(q)]
def treelist(s):
    f=f"{TREES}/{s}.trees"; return json.load(open(f)) if os.path.exists(f) else []
def redo(g,s,only=None):
    TR=np.array(treelist(s)).reshape(-1,2); M=60; Zs=[]; g._ut=[STRtree(g.U[i]) for i in range(5)]; g.soft=[]; NP={i:[] for i in range(5)}; OUT=[]; npt=0; st=np.zeros(3)
    for x0,z0,TS in tiles(g):
        if only and not any(x0-1<=x<=x0+TS+1 and z0-1<=z<=z0+TS+1 for x,z in only): continue
        X,Z_=x0-M*S,z0-M*S; W=int(TS/S)+2*M; tr=TR[(TR[:,0]>X-2)&(TR[:,0]<X+W*S+2)&(TR[:,1]>Z_-2)&(TR[:,1]<Z_+W*S+2)] if len(TR) else []
        r=want(g,X,Z_,W,W,tr); n,k0,hz=r["n"],r["k0"],r["hz"]; sl=r["slit"]&dil(r["rm"],6); ch=((n!=k0)|hz)&(n>=0)&(r["who"]>=0); ch|=sl
        cv=np.zeros((W,W),np.uint8)   # 두 판이 겹쳐 갈래 그림에서 빠져 있던 자리: 실제로 맨 위에 보이는 바닥으로 채워요(조각은 깔지 않아요)
        for i in range(5):
            if not len(g.U[i]): continue
            u=clipr(g.U[i][g._ut[i].query(shapely.box(X,Z_,X+W*S,Z_+W*S))],X,Z_,X+W*S,Z_+W*S); u=[p for p in u if not p.is_empty]
            if u: cv|=rf.rasterize(u,out_shape=(W,W),transform=Affine(S,0,X,0,S,Z_),fill=0,default_value=1,all_touched=True,dtype=np.uint8)
        nc=cv2.morphologyEx(((cv==0)&(n>=0)&(r["who"]>=0)&dil(r["rm"],6)&~dil(r["ob"],1)).astype(np.uint8),cv2.MORPH_OPEN,disk(1))>0; g._nc=getattr(g,"_nc",0)+nc[M:-M,M:-M].sum()*S*S
        cc=ch.copy(); cc[:M]=cc[-M:]=0; cc[:,:M]=cc[:,-M:]=0
        if not (cc.any() or nc[M:-M,M:-M].any()): continue
        st+=[(cc&hz).sum(),(cc&~hz).sum(),0]
        Zm=dil(ch|nc,5); box=shapely.box(x0,z0,x0+TS,z0+TS); af=Affine(S/UP,0,X,0,S/UP,Z_)
        # 갈래마다 매끈한 경계: 두 배로 키워 흐린 뒤 다시 갈라요
        U_=np.stack([cv2.GaussianBlur(cv2.resize((n==i).astype(np.float32),None,fx=UP,fy=UP,interpolation=cv2.INTER_LINEAR),(0,0),2.*UP) for i in range(-1,5)]); lab=U_.argmax(0).astype(np.uint8)
        keep=cv2.resize(dil(Zm,8).astype(np.uint8),None,fx=UP,fy=UP,interpolation=cv2.INTER_NEAREST)>0
        ps=[(shapely.geometry.shape(p),int(v)-1) for p,v in rf.shapes(lab,mask=keep,connectivity=4,transform=af)]
        geo=np.array([p for p,_ in ps],dtype=object); cl=np.array([v for _,v in ps]); geo=shapely.coverage_simplify(geo,.16); zp=[shapely.geometry.shape(p) for p,v in rf.shapes(Zm.astype(np.uint8),mask=Zm,connectivity=8,transform=Affine(S,0,X,0,S,Z_))]
        zp=shapely.unary_union(zp).buffer(.05).simplify(.06).intersection(box); Zs.append(zp)
        if hz.any(): h_=dil(hz&(n>=0),4); g.soft+=[shapely.geometry.shape(p).buffer(.05).simplify(.1) for p,v in rf.shapes(h_.astype(np.uint8),mask=h_,connectivity=8,transform=Affine(S,0,X,0,S,Z_))]
        cp=dil(ch&~sl,1)|dil(r['tan'],3)|(dil(ch&~sl&(k0==0)&(n>0),4)&(n>0)&(n!=D))|(dil(cv2.erode(sl.astype(np.uint8),disk(1))>0,2)&sl)
        c1=shapely.unary_union([shapely.geometry.shape(p) for p,v in rf.shapes(cp.astype(np.uint8),mask=cp,connectivity=8,transform=Affine(S,0,X,0,S,Z_))]).buffer(.06).simplify(.05).intersection(box)
        sp=shapely.unary_union([shapely.geometry.shape(p) for p,v in rf.shapes(sl.astype(np.uint8),mask=sl,connectivity=8,transform=Affine(S,0,X,0,S,Z_))]) if sl.any() else None
        # 높이: 높은 길에 잇대어 메운 자리는 그 길 높이까지 올려요
        top=r["top"]; pure=(~ch)&(n>=0)
        PT=[]
        for i in range(5):
            q=pieces(shapely.intersection(geo[cl==i],zp)) if (cl==i).any() else []
            NP[i]+=[p for p in q if p.area>1e-4]
            q=pieces(shapely.intersection(geo[cl==i],c1)) if (cl==i).any() else []
            if not len(q): continue
            own=pure&(n==i); nr=nd.distance_transform_edt(~own,return_distances=False,return_indices=True) if own.any() else None; wt=cv2.GaussianBlur(own.astype(np.float32),(0,0),15.); cg=cv2.GaussianBlur((r["col"]*own[...,None]).astype(np.float32),(0,0),15.)/np.maximum(wt,1e-6)[...,None]
            tags=np.where(r["who"]>=0,g.col[r["who"],0,3],0); tg=np.bincount(tags[own&(tags!=116)].astype(int),minlength=256) if own.any() else np.zeros(256,int)
            dq=None
            if i>0:
                bd=dil(ch&(n==i)&(k0==0),1)&own; e=ch&(n==i)&(k0==0)
                if bd.any() and e.any():
                    # 닿은 자리에서의 높이 차: 길 쪽 높이 - 바로 옆 풀밭 높이
                    gt=np.where(e,top,-1e9); near=nd.maximum_filter(gt,5); dl=np.where(bd&(near>-1e8),np.clip(top-near,0,.16),0); wb=(bd&(near>-1e8)).astype(np.float32); num=np.zeros_like(wb); den=np.zeros_like(wb)
                    for sg,wq in ((2.,1.),(5.,.08),(12.,.004)): num+=wq*cv2.GaussianBlur((dl*wb).astype(np.float32),(0,0),sg); den+=wq*cv2.GaussianBlur(wb,(0,0),sg)
                    dq=np.where(den>1e-7,num/np.maximum(den,1e-7),0)
            for p in q:
                if p.area<.004: continue
                PT.append((i,p,(X,Z_),cg,wt,int(tg.argmax()) if tg.sum() else TAG[i],dq,top,r["who"],own,tags,sp,nr,r["col"]))
        npt+=len(PT); dr=drape(g,PT,s)
        if len(dr[0]):
            OUT.append(dr); m_=(g._bb[:,0]<X+W*S)&(g._bb[:,2]>X)&(g._bb[:,1]<Z_+W*S)&(g._bb[:,3]>Z_)&(g.k<5); T_=np.ascontiguousarray(np.concatenate([g.T[m_],dr[0]])); k_=np.r_[g.k[m_],dr[3]]; t2=np.full(W*W,-1e9,np.float32); w2=np.full(W*W,-1,np.int32); a2=t2.copy(); b2=w2.copy()
            lib.rast(len(T_),pp(T_),pp(np.ascontiguousarray(k_.astype(np.int32))),W,W,ctypes.c_double(X),ctypes.c_double(Z_),ctypes.c_double(S),pp(t2),pp(w2),pp(a2),pp(b2)); t2=t2.reshape(W,W); w2=w2.reshape(W,W); v2=np.where(w2>=0,k_[np.maximum(w2,0)],-1); mis=(v2!=n)&(v2>=0)&(n>=0)&cc&~sl&(np.abs(t2-top)<.25); mis=cv2.morphologyEx(mis.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))>0; ex=[]
            for i in range(5):
                z=mis&(n==i)
                if not z.any(): continue
                own=pure&(n==i)
                if not own.any(): continue
                nr=nd.distance_transform_edt(~own,return_distances=False,return_indices=True); z=dil(z,1)&(n==i)
                for p_,_ in rf.shapes(z.astype(np.uint8),mask=z,connectivity=8,transform=Affine(S,0,X,0,S,Z_)):
                    p_=shapely.geometry.shape(p_).buffer(.02).simplify(.05)
                    for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(p_)):
                        xy=np.array(tri.exterior.coords)[:3]; I_=np.clip(((xy[:,1]-Z_)/S).astype(int),1,W-2); J_=np.clip(((xy[:,0]-X)/S).astype(int),1,W-2); y=np.max([t2[I_+u,J_+v] for u in (-1,0,1) for v in (-1,0,1)],0)
                        if (y<-1e8).any() or np.ptp(y)>.3: continue
                        c0=r["col"][nr[0][I_[0],J_[0]],nr[1][I_[0],J_[0]]]; tg=int(g.col[max(0,r["who"][nr[0][I_[0],J_[0]],nr[1][I_[0],J_[0]]]),0,3]); ex.append((np.c_[xy[:,0],y+.008,xy[:,1]],np.r_[np.round(c0/3)*3,TAG[i] if tg==255 and s not in PORT else tg],0,i))
            if ex: OUT.append((np.array([e[0] for e in ex]),np.array([e[1] for e in ex]),np.array([e[2] for e in ex],np.uint8),np.array([e[3] for e in ex],int))); g._mis=getattr(g,"_mis",0)+mis.sum()*S*S
    st[2]=npt; return Zs,NP,OUT,st
def cutgrid(p,c):
    return pieces(shapely.intersection(p,np.array([shapely.box(a-.03,b-.03,a+c+.03,b+c+.03) for a in np.arange(np.floor(p.bounds[0]/c)*c,p.bounds[2],c) for b in np.arange(np.floor(p.bounds[1]/c)*c,p.bounds[3],c)],dtype=object)))
def drape(g,PT,s):
    nT=[];nC=[];nF=[];nk=[]
    for i,p,(X,Z_),cg,wt,tg,dq,top,who,own,tags,sp,nr,craw in PT:
        cells=[(p,0)] if p.area<9 else [(q,0) for q in cutgrid(p,3)]
        while cells:
            w,dep=cells.pop()
            if w.area<.002: continue
            c=w.representative_point(); a,b=int(np.clip((c.y-Z_)/S,0,who.shape[0]-1)),int(np.clip((c.x-X)/S,0,who.shape[1]-1)); bb=w.bounds; j0,j1=int((bb[0]-X)/S),int((bb[2]-X)/S)+1; i0,i1=int((bb[1]-Z_)/S),int((bb[3]-Z_)/S)+1
            tag=None
            if nr is not None and wt[a,b]>1e-4:   # 가장 가까운 같은 바닥의 빛깔(붉은 벽돌과 흰 판석이 만나도 섞이지 않게)
                a1,b1=nr[0][a,b],nr[1][a,b]; ww=slice(max(0,a1-8),a1+9),slice(max(0,b1-8),b1+9); c0=craw[a1,b1]; m_=own[ww]&(np.abs(craw[ww]-c0).max(2)<16)&(tags[ww]==tags[a1,b1]); col=craw[ww][m_].mean(0) if m_.any() else c0; tag=int(tags[a1,b1])
            else: col=np.array({G:(45,65,14),A:(58,55,48),P:(99,94,84),C:(80,77,69),D:(94,65,33)}[i],float)
            if tag is None: ww=slice(max(0,i0-15),i1+15),slice(max(0,j0-15),j1+15); o=own[ww]; t_=np.bincount(tags[ww][o].astype(int),minlength=256); t_[116]=0; tag=int(t_.argmax()) if t_.sum() else tg
            if tag==255 and s not in PORT: tag=TAG[i]
            if sp is not None and dep==0:
                for u in pieces(np.array([shapely.intersection(w,sp.buffer(.05),grid_size=.001)],dtype=object)):
                    if u.area<.12 or u.buffer(-.14).is_empty: continue   # 가는 틈은 섞이는 띠가 덮어요
                    for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(u.simplify(.04))):
                        xy=np.array(tri.exterior.coords)[:3]; y=top[np.clip(((xy[:,1]-Z_)/S).astype(int),0,top.shape[0]-1),np.clip(((xy[:,0]-X)/S).astype(int),0,top.shape[1]-1)]
                        if (y<-1e8).any(): continue
                        nT.append(np.c_[xy[:,0],y+.012,xy[:,1]]); nC.append(np.r_[np.round(col/3)*3,tag]); nF.append(0); nk.append(i)
            tt=np.unique(who[max(0,i0-1):i1+1,max(0,j0-1):j1+1]); tt=tt[tt>=0]
            if not len(tt): continue
            q=shapely.intersection(g.poly[tt],w); ok=shapely.area(q)>1e-4; up_=lambda v:dq[np.clip(((v[:,1]-Z_)/S).astype(int),0,dq.shape[0]-1),np.clip(((v[:,0]-X)/S).astype(int),0,dq.shape[1]-1)]
            # 고른 땅이면 밑의 잔 세모를 따르지 않고 통째로 한 장(자료가 가벼워요)
            vis=np.unique(who[max(0,i0-1):i1+1,max(0,j0-1):j1+1][rf.geometry_mask([w],(min(i1+1,who.shape[0])-max(0,i0-1),min(j1+1,who.shape[1])-max(0,j0-1)),Affine(S,0,X+max(0,j0-1)*S,0,S,Z_+max(0,i0-1)*S),invert=True,all_touched=True)]); vis=vis[vis>=0]; vq=np.isin(tt,vis)&ok
            if vq.sum()>1:
                xy_=shapely.get_coordinates(q[vq],return_index=True); tv=tt[vq][xy_[1]]; V_=xy_[0]; hv=g.pa[tv]*V_[:,0]+g.pc[tv]*V_[:,1]+g.pb[tv]+(up_(V_)*(g.k[tv]==G) if dq is not None else 0); M_=np.c_[V_-[c.x,c.y],np.ones(len(V_))]; cf=np.linalg.lstsq(M_,hv,rcond=None)[0]; r_=np.abs(M_@cf-hv).max()
                if r_<(.016 if dep==0 else .034):
                    for u in pieces(np.array([w.simplify(.02)],dtype=object)):
                        if u.area<2e-3: continue
                        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(u)):
                            xy=np.array(tri.exterior.coords)[:3]; y=(xy-[c.x,c.y])@cf[:2]+cf[2]+.004+max(0,float((hv-M_@cf).max())-.010)   # 울퉁불퉁한 만큼은 살짝 띄워 밑바닥이 뚫고 나오지 않게
                            nT.append(np.c_[xy[:,0],y+.012,xy[:,1]]); nC.append(np.r_[np.round(col/3)*3,tag]); nF.append(0); nk.append(i)
                    continue
                if dep==0 and w.area>.5: cells+=[(q9,1) for q9 in cutgrid(w,1.1)]; continue
            def tz(x,y): a_,b_=int(np.clip((y-Z_)/S,0,who.shape[0]-1)),int(np.clip((x-X)/S,0,who.shape[1]-1)); return float(top[a_,b_])
            pl_=lambda t,x,y: float(g.pa[t]*x+g.pc[t]*y+g.pb[t])
            tq=[]
            for t,pp_ in zip(tt[ok],q[ok]):   # 위 바닥에 가려 보이지 않는 아래층 땅에는 깔지 않아요
                for u in pieces(np.array([pp_],dtype=object)):
                    if u.area<4e-4: continue
                    r_=u.representative_point()
                    if pl_(t,r_.x,r_.y)>tz(r_.x,r_.y)-.05: tq.append((t,u))
            rem=minus(w,shapely.unary_union([u for _,u in tq]).buffer(.0015)) if tq else w   # 둥근 귀퉁이의 실낱 같은 세모들은 모아서 한 조각으로
            for u in pieces(np.array([rem],dtype=object)):
                if u.area<3e-4: continue
                r_=u.representative_point(); z_=tz(r_.x,r_.y)
                if z_<-1e8: continue
                df=np.array([abs(pl_(t,r_.x,r_.y)-z_) for t in tt]); ds=shapely.distance(g.poly[tt],u); c_=np.where(df<.03,ds,1e9)
                if c_.min()<1e8: tq.append((tt[int(c_.argmin())],u.buffer(.004,join_style="mitre")))
            for t,pp_ in tq:
                for u in pieces(np.array([pp_],dtype=object)):
                    if u.area<4e-4: continue
                    for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(u)):
                        xy=np.array(tri.exterior.coords)[:3]; y=g.pa[t]*xy[:,0]+g.pc[t]*xy[:,1]+g.pb[t]
                        if dq is not None and g.k[t]==G: y=y+up_(xy)   # 풀밭 위에 새로 까는 만큼만 길 높이로 올려요
                        nT.append(np.c_[xy[:,0],y+.012,xy[:,1]]); nC.append(np.r_[np.round(col/3)*3,tag]); nF.append(g.F[t]); nk.append(i)
    return np.array(nT).reshape(-1,3,3),np.array(nC).reshape(-1,4),np.array(nF,np.uint8),np.array(nk,int)
def fillgaps(g):
    """바닥 그림에서 빠진 가는 틈(부스러기로 빠진 자리)을 이웃 바닥으로 채워, 경계줄이 틈을 따라 톱니처럼 꺾이지 않게 해요"""
    al=shapely.unary_union([shapely.unary_union(list(g.U[i])) for i in range(5) if len(g.U[i])]); gp=pieces(np.array([minus(al.buffer(.3,join_style="mitre",mitre_limit=2).buffer(-.3,join_style="mitre",mitre_limit=2),al)],dtype=object)); gp=gp[(shapely.area(gp)>.004)&(shapely.area(gp)<25)]
    if not len(gp): return
    tr={i:STRtree(g.U[i]) for i in range(5) if len(g.U[i])}; best=np.zeros(len(gp)); who=np.full(len(gp),-1); bf=shapely.buffer(gp,.03,join_style="mitre",mitre_limit=2)
    for i,t in tr.items():
        a,b=t.query(bf,predicate="intersects"); ar=np.bincount(a,shapely.area(shapely.intersection(bf[a],g.U[i][b])),minlength=len(gp))*(1.3 if i==G else 1.); m=ar>best; best[m]=ar[m]; who[m]=i
    rp=np.array([[p.x,p.y] for p in shapely.point_on_surface(gp)]); p,t,h=g.at(rp); ok=g.k[t]<5; f=first_by(p[ok],h[ok],len(gp)); m=f>=0; who[m]=g.k[t[ok][f[m]]]   # 실제로 맨 위에 보이는 바닥이 있으면 그 갈래로
    for i in range(5):
        q=gp[who==i]
        if len(q): g.U[i]=pieces(np.array([shapely.unary_union([*g.U[i],*shapely.buffer(q,.004,join_style="mitre")]).buffer(.006,join_style="mitre").buffer(-.006,join_style="mitre")],dtype=object))
    print("  채운 틈",len(gp),round(float(shapely.area(gp).sum()),1),"m²")
def apply(g,s,only=None):
    if not getattr(g,'_pre',False): fillgaps(g)
    g._oa=oball(s); g._hole=0
    g._lo,lo_=lone(g); print('  풀로 덮은 외딴 조각',lo_); g._ln,sn=links(g,s,np.array(treelist(s)).reshape(-1,2)); print('  이은 길',len(sn),[q[:3] for q in sn[:12]])
    Zs,NP,OUT,st=redo(g,s,only); print(s,"번진 칸",round(st[0]*S*S),"m² 편 칸",round(st[1]*S*S),"m² 구멍",round(g._hole,1),"m² 얽힌 조각",round(getattr(g,"_tan",0)),"m² 빈 자리",round(getattr(g,"_nc",0)),"m² 비친 자리",round(getattr(g,"_mis",0),1),"m² 길 위 흙",round(getattr(g,"_road",0)),"m² 조각",int(st[2]),flush=True)
    if not Zs: return
    T,Cc,F,k=(np.concatenate([o[e] for o in OUT]) for e in range(4)) if OUT else (np.zeros((0,3,3)),np.zeros((0,4)),np.zeros(0,np.uint8),np.zeros(0,int)); Z=shapely.unary_union(Zs).buffer(.003,join_style="mitre")
    for i in range(5):
        old=shapely.unary_union(list(g.U[i])) if len(g.U[i]) else shapely.Polygon(); new=shapely.unary_union([p.buffer(.003,join_style="mitre") for p in NP[i]]) if NP[i] else shapely.Polygon()
        u=shapely.unary_union([minus(old,Z),new]).buffer(.03,join_style="mitre",mitre_limit=2).buffer(-.06,join_style="mitre",mitre_limit=2).buffer(.03,join_style="mitre",mitre_limit=2); q=pieces(np.array([u],dtype=object)); g.U[i]=q[shapely.area(q)>.05]
    n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); m=np.abs(n[:,1])>1e-4; T,Cc,F,k=T[m],Cc[m],F[m],k[m]
    N=(T,Cc,k); g.patches=tuple(np.concatenate([x,y]) for x,y in zip(g.patches,N)) if len(g.patches) and len(g.patches[0]) else N
    g.set(np.concatenate([g.T,T]),np.concatenate([g.col,np.repeat(np.round(Cc)[:,None],3,1).astype(np.uint8)]),np.r_[g.F,F],np.r_[g.k,k]); print("  덮는 세모",len(T),flush=True)
# 풀밭에서 뚝 끝나는 길을 몇 걸음 앞의 다른 길까지 이어요
def links(g,s,trees,wmax=3.6,far=6.):
    out=[]; seen=[]; HT={j:STRtree(g.U[j]) if len(g.U[j]) else None for j in (A,P,C,D)}; ot=STRtree(shapely.points(g.XY[g.k==O].mean(1))) if (g.k==O).any() else None; oy=g.T[g.k==O][:,:,1].mean(1); TT=STRtree(shapely.points(trees)) if len(trees) else None; RT=STRtree(shapely.points(g.R[0][:,:2]))
    for i,a,b,nn in ends(g,(.9,wmax)):
        w=float(np.hypot(*(b-a))); m=(a+b)/2; q=HT[i].query(Point(*(m-nn*.2)),predicate="intersects")
        if not len(q): continue
        u=g.U[i][q[0]]
        if u.area<max(14,2.6*w*w): continue   # 상석처럼 놓인 판
        back=shapely.Polygon([a+nn*0-nn*.05,b-nn*.05,b-nn*w*1.6,a-nn*w*1.6])
        if shapely.intersection(u,back).area<.8*back.area: continue     # 뒤로 이어지는 길일 때만(짧은 토막·판은 빼요)
        wide=shapely.Polygon([a-(b-a)*.6-nn*.4,b+(b-a)*.6-nn*.4,b+(b-a)*.6-nn*w*1.4,a-(b-a)*.6-nn*w*1.4])
        if shapely.intersection(u,wide).area>.75*wide.area: continue    # 넓은 마당의 한 변
        if not len(RT.query(Point(*m),predicate="dwithin",distance=4.)): continue
        t=np.linspace(.12,.88,7); st=np.arange(.3,far,.15); P0=a+(b-a)*t[:,None]; X=(P0[:,None]+nn*st[None,:,None]).reshape(-1,2); k0,z0,_,_=touch(g,i,a,b,nn); zr=float(np.nanmean(z0)); p,tt,h=g.at(X); ok=(np.abs(h-zr)<.9)&(g.k[tt]<5); f=first_by(p[ok],h[ok],len(X)); kk=np.full(len(X),-1); zz=np.full(len(X),np.nan); mm=f>=0; kk[mm]=g.k[tt[ok][f[mm]]]; zz[mm]=h[ok][f[mm]]; kk=kk.reshape(7,-1); zz=zz.reshape(7,-1)
        hit=[next((c for c in range(kk.shape[1]) if kk[r,c]!=G),None) for r in range(7)]
        if sum(h_ is None or kk[r,h_]<0 for r,h_ in enumerate(hit))>1: continue
        hs=[h_ for r,h_ in enumerate(hit) if h_ is not None and kk[r,h_]>0]
        if not hs or max(hs)*.15+.3<.45: continue
        d=[st[h_] for h_ in hs]
        if max(d)-min(d)>2.6*w: continue
        if np.nanmax(np.abs(np.diff(zz[:,:max(hs)+1],axis=1)),initial=0)>.2: continue
        L=max(d)+.35; poly=shapely.Polygon([a-nn*.3,b-nn*.3,b+nn*L,a+nn*L]); core=poly.buffer(-.1)
        if TT is not None and len(TT.query(poly,predicate="dwithin",distance=.45)): continue
        if ot is not None:
            q=ot.query(core,predicate="intersects"); 
            if ((oy[q]>zr+.12)&(oy[q]<zr+2.3)).sum()>2: continue
        if any(poly.intersection(o).area>.4*poly.area for o,_ in out): continue
        out.append((poly,i)); seen.append((round(float(m[0]),1),round(float(m[1]),1),CLS[i][0],round(w,1),round(L,1)))
    return out,seen
def lone(g,amax=265.):
    """풀밭 한가운데 어느 길과도 이어지지 않고 놓인 것도 없는 포장 조각: 풀로 덮어요"""
    H=shapely.unary_union([shapely.buffer(p,.12) for i in (A,P,C,D) for p in g.U[i]]); L=pieces(np.array([H],dtype=object)); GU=shapely.unary_union(list(g.U[G])).buffer(.02); shapely.prepare(GU); o=g.k==O; OT=STRtree(shapely.points(g.XY[o].mean(1))) if o.any() else None; oy=g.T[o][:,:,1].mean(1); RT=STRtree(shapely.points(g.R[0][:,:2])); out=[]; info=[]
    for p in L:
        if not 2.5<p.area<amax or len(p.interiors) or not len(RT.query(p,predicate="dwithin",distance=9.)): continue
        ring=shapely.line_interpolate_point(p.exterior,np.linspace(0,1,80,endpoint=False),normalized=True)
        if shapely.intersects(shapely.buffer(ring,.35),GU).mean()<.97: continue
        rp=p.representative_point(); r=p.minimum_rotated_rectangle.area
        if p.area<9 and p.area/max(r,.1)>.8: continue   # 네모난 작은 받침·디딤판
        if p.area>60 and 4*np.pi*p.area/p.length**2>.82: continue          # 둥근 회전 교차로 가운데 섬 같은 것
        q0,t,h=g.at(np.array([[rp.x,rp.y]])); z=max([v for v,w in zip(h,t) if g.k[w]<5],default=0)
        if OT is not None:
            q=OT.query(p.buffer(.4),predicate="intersects")
            if ((oy[q]>z-.04)&(oy[q]<z+4)).any(): continue   # 주차 줄 하나라도 그어져 있으면 일부러 만든 자리
        pts=np.array(p.exterior.coords)[::3]; _,t,h=g.at(pts)
        if len(h) and np.median(h[g.k[t]==G])<z-.13 if (g.k[t]==G).any() else False: continue   # 단을 높여 놓은 판
        out.append(p); info.append((round(rp.x,1),round(rp.y,1),round(p.area,1)))
    return out,info
# 바닥을 다시 그리고 경계 자료를 새로 써요: python3 jbuild.py scene…   (벽 자리 w 는 지금 파일 것을 그대로)
W4,W5=.8,.55
def split_dirt(g):
    """흙이 아닌데 흙 갈래로 든 것(붉은 벽돌·노란 칠)은 시멘트 포장 갈래로 옮겨요: 진짜 흙길만 풀·포장과 섞여 번져요"""
    c=g.col[:,:,:3].astype(float).mean(1); r=np.maximum(c[:,0],1); d=(c[:,1]/r>.62)&(c[:,1]/r<.86)&(c[:,2]/r>.28)&(c[:,2]/r<.68)&(c[:,0]<150)&(c[:,0]>45); ol=(g.k==D)&~d&(c[:,1]>.80*c[:,0])&(c[:,2]<.62*c[:,1]); m=(g.k==D)&~d   # ol: 풀과 흙 사이의 누런 풀밭
    if not len(g.U[D]): g.k=np.where(m,C,g.k); return
    tr=STRtree(g.U[D]); t=np.flatnonzero(g.k==D); q=tr.query(shapely.points(g.XY[t].mean(1)),predicate="intersects"); a=g.ar[t[q[0]]]; good=np.bincount(q[1],a*d[t[q[0]]],minlength=len(g.U[D])); al=np.bincount(q[1],a,minlength=len(g.U[D])); thin=shapely.is_empty(shapely.buffer(g.U[D],-.3)); ok=((good>.5*np.maximum(al,1e-6))|(good>.45*shapely.area(g.U[D])))&~thin   # 뒤쪽: 길가 나무 기둥처럼 위에 겹친 갈색 물건 몫은 빼고 봐요
   
    bad=np.ones(len(g.k),bool); bad[t]=False; g.k[t[q[0]][~ok[q[1]]]]=C; g.k=np.where(m,C,g.k)
    mv=g.U[D][~ok]; print("  흙길",round(float(shapely.area(g.U[D][ok]).sum())),"m² · 흙이 아닌 것",round(float(shapely.area(mv).sum())),"m²")
    if len(mv): g.U[C]=pieces(np.array([shapely.unary_union([*g.U[C],*[p.buffer(.004,join_style="mitre") for p in mv]])],dtype=object))
    g.U[D]=g.U[D][ok]
    olt=np.flatnonzero(ol)
    if len(olt):
        pl=mk_(g.poly[olt]); g.k[olt]=G; g.U[G]=pieces(np.array([shapely.unary_union([*g.U[G],pl])],dtype=object)); q_=[minus(p,pl) if p.intersects(pl) else p for p in g.U[C]]; g.U[C]=pieces(np.array(q_,dtype=object)) if len(q_) else g.U[C]; g.U[C]=g.U[C][shapely.area(g.U[C])>.05] if len(g.U[C]) else g.U[C]; q_=[minus(p,pl) if p.intersects(pl) else p for p in g.U[D]]; g.U[D]=pieces(np.array(q_,dtype=object)) if len(q_) else g.U[D]; print("  누런 풀밭",round(float(pl.area)),"m²")
def white_floor(g):
    """옛 장면의 밝은 석재 바닥(번호 116)은 빛깔이 얼룩덜룩해서 일부만 '칠한 물건'으로 갈라져 있었어요: 넓은 판이면 보도로 되돌려요"""
    c=g.col[:,:,:3].astype(float).mean(1); mx=c.max(1); m=(g.k==O)&(g.col[:,0,3]==116)&((mx-c.min(1))/np.maximum(mx,1)<.24)&(mx>70)&(mx<200)
    if not m.any(): return
    t=np.flatnonzero(m); pv=np.flatnonzero((g.k==P)&(g.col[:,0,3]==116)); u=pieces(mk_(g.poly[np.r_[t,pv]])); u=u[[not p.buffer(-.55).is_empty and p.area>5 for p in u]]
    if not len(u): return
    q=STRtree(u).query(shapely.points(g.XY[t].mean(1)),predicate="intersects"); t=np.unique(t[q[0]]); g.k[t]=P; new=mk_(g.poly[t]).buffer(.012)
    for i in (G,A,C,D):
        if len(g.U[i]): q_=[minus(p,new) if p.intersects(new) else p for p in g.U[i]]; z=pieces(np.array(q_,dtype=object)); g.U[i]=z[shapely.area(z)>.05] if len(z) else z
    g.U[P]=pieces(np.array([shapely.unary_union([*g.U[P],new]).buffer(.02).buffer(-.02)],dtype=object)); print("  밝은 석재 바닥",round(float(new.area)),"m²")
def old_grass(g):
    """옛 장면의 짙은 풀밭(번호 없음, 붉은 기와 풀빛이 거의 같은 빛깔)이 흙이나 물건으로 갈라져 있던 것을 풀밭으로"""
    c=g.col[:,:,:3].astype(float).mean(1); m=((g.k==D)|(g.k==O))&(g.col[:,0,3]==255)&(c[:,1]>.93*c[:,0])&(c[:,2]<.5*c[:,1])&(c.max(1)<75)&(c.max(1)>18)
    if not m.any(): return
    t=np.flatnonzero(m); gt=np.flatnonzero((g.k==G)&(g.col[:,0,3]==255)); u=pieces(mk_(g.poly[np.r_[t,gt]])); u=u[[p.area>4 and not p.buffer(-.5).is_empty for p in u]]
    if not len(u): return
    q=STRtree(u).query(shapely.points(g.XY[t].mean(1)),predicate="intersects"); t=np.unique(t[q[0]])
    if not len(t): return
    g.k[t]=G; new=mk_(g.poly[t]).buffer(.006)
    for i in (A,P,C,D):
        if len(g.U[i]) and i==D: q_=[minus(p,new) if p.intersects(new) else p for p in g.U[i]]; z=pieces(np.array(q_,dtype=object)); g.U[i]=z[shapely.area(z)>.05] if len(z) else z
    al=shapely.unary_union([shapely.unary_union(list(g.U[i])) for i in (A,P,C,D) if len(g.U[i])]); g.U[G]=pieces(np.array([shapely.unary_union([*g.U[G],minus(new,al)]).buffer(.004).buffer(-.004)],dtype=object)); print("  짙은 옛 풀밭",round(float(new.area)),"m²")
def drop_wrong(g):
    """옛 풀밭을 흙·물건으로 잘못 본 탓에 풀밭 한가운데 돌빛 덮개가 깔린 자리(자유공원): 그 덮개를 걷어요"""
    if g.name not in CRAFTED or not len(g.patches): return
    T,c_,k_=g.patches; n=len(T); N=len(g.T)-n
    if not np.allclose(g.T[N:],T,atol=1e-3): print("  덮개 차례가 달라 건너뜀"); return
    pl=shapely.polygons(T[:,:,[0,2]]); hd=np.flatnonzero(np.isin(k_,(A,P,C))); u=pieces(mk_(pl[hd])); q=STRtree(u).query(shapely.point_on_surface(pl[hd]),predicate="intersects"); gone=np.zeros(n,bool); ot=np.arange(len(g.T))<N
    rp=[];ro=[]
    for e,p in enumerate(u):
        r=p.buffer(.3).exterior; m=max(8,int(r.length/.3)); xy=shapely.get_coordinates(shapely.line_interpolate_point(r,np.arange(m)/m,normalized=True)); rp.append(xy); ro+=[e]*m
    rp=np.concatenate(rp); ro=np.array(ro); zc=np.array([T[hd[i]][:,1].mean() for i in q[0]]); zu=np.zeros(len(u)); zu[q[1]]=zc; p,t,h=g.at(rp); ok=ot[t]&(np.abs(h-zu[ro[p]])<.5)&(g.k[t]<5); f=first_by(p[ok],h[ok],len(rp)); gr=np.zeros(len(rp),bool); m=f>=0; tt=t[ok][f[m]]; gr[m]=(g.k[tt]==G)&(g.col[tt,0,3]==255); fr=np.bincount(ro,gr,minlength=len(u))/np.bincount(ro,minlength=len(u)); bad=fr>.45
    gone[hd[q[0][bad[q[1]]]]]=True
    if not gone.any(): return
    bu=shapely.unary_union(list(u[bad])).buffer(.004); keep=np.r_[np.ones(N,bool),~gone]
    for i in (A,P,C): 
        if len(g.U[i]): q_=[minus(p,bu) if p.intersects(bu) else p for p in g.U[i]]; z=pieces(np.array(q_,dtype=object)); g.U[i]=z[shapely.area(z)>.05] if len(z) else z
    g.patches=tuple(x[~gone] for x in (T,np.asarray(c_),k_)); g.set(g.T[keep],g.col[keep],g.F[keep],g.k[keep]); g._bb=None; del g._bb; g._hz=None; del g._hz; print("  걷어 낸 덮개",int(gone.sum()),round(float(bu.area),1),"m²")
def repaint(g):
    """덮는 조각 밑에 묻힌 차선·글자는 조각 위로 다시 그려요"""
    if not len(g.patches): return
    T,c_,k_=(np.asarray(v) for v in g.patches); pl=shapely.polygons(T[:,:,[0,2]]); tr=STRtree(pl); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); n1=np.where(np.abs(n[:,1:2])<1e-9,1e-9,n[:,1:2]); pa=-n[:,0]/n1[:,0]; pc=-n[:,2]/n1[:,0]; pb=T[:,0,1]-pa*T[:,0,0]-pc*T[:,0,2]
    o=np.flatnonzero(g.k==O); v=g.T[o]; nn=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); o=o[(np.abs(nn[:,1])>.93*np.linalg.norm(nn,axis=1))&(np.abs(nn[:,1])>2e-4)]
    if not len(o): return
    V=np.concatenate([g.T[o],g.T[o].mean(1)[:,None]],1); q=V[:,:,[0,2]].reshape(-1,2); y=V[:,:,1].ravel(); p,t=tr.query(shapely.points(q),predicate="intersects"); h=pa[t]*q[p,0]+pc[t]*q[p,1]+pb[t]; ok=(np.abs(h-y[p])<.06); f=first_by(p[ok],h[ok],len(q)); py=np.full(len(q),np.nan); m=f>=0; py[m]=h[ok][f[m]]
    bur=(np.nan_to_num(py,nan=-1e9)>y-.004).reshape(-1,4).any(1)
    # 본디 보이던 칠만(바닥 밑에 숨어 있던 면은 빼요)
    c=g.T[o].mean(1); npt=len(T); N=len(g.T)-npt; p,t,h=g.at(c[:,[0,2]]); ok=(g.k[t]<5)&(t<N)&(np.abs(h-c[p,1])<.3); f=first_by(p[ok],h[ok],len(o)); gt=np.full(len(o),-1e9); m=f>=0; gt[m]=h[ok][f[m]]; bur&=c[:,1]>gt-.002
    ck=g.col[o].astype(float).mean(1); bur&=((ck[:,:3].min(1)>95)|(ck[:,0]>115)&(ck[:,1]>70)&(ck[:,2]<.75*ck[:,0]))&((ck[:,1]<=ck[:,0]*1.06)|(ck[:,:3].min(1)>95))   # 흰 줄·노란 줄만
    if not bur.any(): return
    py=py.reshape(-1,4)[:,:3]; W=g.T[o].copy(); W[:,:,1]=np.fmax(W[:,:,1],py+.008); W=W[bur]; col=g.col[o[bur]].astype(float).mean(1); g.patches=(np.concatenate([T,W]),np.concatenate([c_,col]),np.r_[k_,np.full(len(W),O)]); print("  다시 그린 칠",len(W))
def visible_col(g,q,z):
    """그 자리에서 맨 위에 보이는 면(물건·칠 포함)의 빛깔과 번호"""
    p,t,h=g.at(q); ok=(h<z[p]+.07)&(h>z[p]-.12); f=first_by(p[ok],h[ok],len(q)); r=np.full((len(q),4),-999.); m=f>=0; r[m]=g.col[t[ok][f[m]]].astype(float).mean(1); return r
def lines2(g):
    E=scan(g); L=[]; soft=STRtree(np.array(g.soft,dtype=object)) if getattr(g,"soft",None) else None
    # 눈에 보이는 빛깔이 양쪽 다 풀밭이거나 똑같은 바닥이면 경계가 아니에요(잔디 한가운데 덩그러니 놓이던 경계석)
    c_=g.col.astype(int).mean(1); vis=lambda t:(c_[t,3]==123)|((c_[t,3]==255)|(c_[t,3]==111))&(c_[t,1]>=.98*c_[t,0])&(c_[t,2]<.62*c_[t,1]); a_,b__=E["ti"],E["to"]; ok_=(a_>=0)&(b__>=0); same=ok_&((vis(a_)&vis(b__))|((c_[a_,3]==c_[b__,3])&(np.abs(c_[a_,:3]-c_[b__,:3]).max(1)<9)&(np.abs(E["zi"]-E["zo"])<.03)))&(E["i"]!=E["j"]); E["same"]=same
    d_=(E["b"]-E["a"])/np.maximum(E["L"],1e-6)[:,None]; nl=np.stack([d_[:,1],-d_[:,0]],1); mm=(E["a"]+E["b"])/2; zi_=np.where(np.isfinite(E["zi"]),E["zi"],0); zo_=np.where(np.isfinite(E["zo"]),E["zo"],zi_); v1,v2=visible_col(g,mm-nl*.3,zi_),visible_col(g,mm+nl*.3,zo_); dc=np.abs(v1[:,:3]-v2[:,:3]).max(1); both=(v1[:,3]>=0)&(v2[:,3]>=0); E["same"]=same=same|both&(v1[:,3]==v2[:,3])&(dc<np.where(v1[:,3]==116,20,9))&(np.abs(zi_-zo_)<.06)
    m=(E["a"]+E["b"])/2; insoft=np.zeros(len(m),bool)
    if soft is not None: q=soft.query(shapely.points(m),predicate="dwithin",distance=.12); insoft[q[0]]=True
    for idx,k,closed in e3.runs(E):
        i,j=k//10,k%10; kind=e3.KIND.get(frozenset((i,j)))
        if kind is None or E["ob"][idx].mean()>.6: continue
        if E["same"][idx].mean()>.6 and E["L"][idx].sum()<40: continue
        kd=np.where(insoft[idx]&((i==G)|(j==G)),4,kind) if kind in (0,1,2,3) else np.full(len(idx),kind)
        if D in (i,j): continue
        sm=E["same"][idx]
        if sm.any():   # 2 m 넘게 이어질 때만 빼요
            q=0; Lq=E["L"][idx]
            while q<len(sm):
                if not sm[q]: q+=1; continue
                e=q
                while e<len(sm) and sm[e]: e+=1
                if Lq[q:e].sum()>=2.: kd[q:e]=4
                q=e
        cut=np.r_[0,np.flatnonzero(kd[1:]!=kd[:-1])+1,len(idx)]
        for a_,b_ in zip(cut[:-1],cut[1:]):
            if kd[a_]==4: continue
            ix=idx[a_:b_]; kk=int(kd[a_]); cl=closed and b_-a_==len(idx)
            if E["L"][ix].sum()<(.35 if kk<4 else .8): continue
            zi,zo=E["zi"][ix],E["zo"][ix]; ok=np.isfinite(zi)&np.isfinite(zo)
            if not ok.any(): continue
            s=np.cumsum(E["L"][ix])-E["L"][ix]/2; zi=np.interp(s,s[ok],zi[ok]); zo=np.interp(s,s[ok],zo[ok]); nds=np.r_[0,np.cumsum(E["L"][ix])]
            def at(z):
                if len(s)<2: return np.interp(nds,s,z)
                y=np.interp(nds,s,z); y[0]=z[0]+(z[0]-z[1])*(s[0]-nds[0])/(s[1]-s[0]); y[-1]=z[-1]+(z[-1]-z[-2])*(nds[-1]-s[-1])/(s[-1]-s[-2]); return np.clip(y,z.min()-.1,z.max()+.1)
            P_=np.c_[np.r_[E["a"][ix],E["b"][ix][-1:]],at(zi),at(zo)]; P_=simp2(P_,.05 if kk>=4 else .02); extra=None; H=None
            if kk>=4:
                tc=lambda t:(lambda t:[*np.round(g.col[t][:,:,:3].reshape(-1,3).mean(0)).astype(int).tolist(),int(np.bincount(g.col[t][:,0,3]).argmax())] if len(t) else None)(t[t>=0])
                ca,cb=tc(E["ti"][ix]),tc(E["to"][ix])
                if ca is None or cb is None: continue
                for c_,q in ((ca,i),(cb,j)):
                    if c_[3]==255 and g.name not in PORT or c_[3]==116: c_[3]=TAG[q]
                extra=ca+cb; H=side(g,P_,W4 if kk==4 else W5,cl)
            L.append((kk,i,j,cl,P_,extra,H))
    return L,E
def blends(g):
    """섞이는 띠의 줄: 다시 그린 바닥 모양에서 바로 뽑아요(흙과 풀 · 흙과 포장 · 번져 있던 마당과 풀)"""
    out=[]; tr={i:STRtree(g.U[i]) if len(g.U[i]) else None for i in range(5)}; soft=shapely.unary_union(g.soft) if getattr(g,"soft",None) else None; R=g.R[0]; RT=STRtree(shapely.points(R[:,:2]))
    if soft is not None: shapely.prepare(soft)
    for i in (D,C):
        if i!=D and soft is None: continue
        for u in g.U[i]:
            if i!=D and not soft.intersects(u): continue
            u=shapely.orient_polygons(u)
            for r in (u.exterior,*u.interiors):
                n=max(4,int(round(r.length/.45)))
                if r.length<2: continue
                pt=shapely.line_interpolate_point(r,np.arange(n)/n,normalized=True); xy=shapely.get_coordinates(pt); lab=np.full(n,-1); best=np.full(n,9.)
                for j in range(5):
                    if j==i or tr[j] is None or (i!=D and j!=G) : continue
                    q,d=tr[j].query_nearest(pt,max_distance=.16,return_distance=True,all_matches=False); m=d<best[q[0]]; lab[q[0][m]]=j; best[q[0][m]]=d[m]
                near=np.zeros(n,bool); q=RT.query(pt,predicate="dwithin",distance=9.); near[q[0]]=True; lab[~near]=-1
                if i!=D: q=~shapely.intersects(soft,pt); lab[q]=-1
                for w in range(n):   # 한 점짜리 끊김은 이어요
                    a,b=lab[w-1],lab[(w+1)%n]
                    if a==b and a>=0: lab[w]=a
                if (lab<0).all(): continue
                if (lab==lab[0]).all(): rs=[(np.r_[np.arange(n),0],int(lab[0]),True)]
                else:
                    c=np.flatnonzero(lab!=np.roll(lab,1))[0]; ix=np.roll(np.arange(n),-c); l2=lab[ix]; b=np.r_[np.flatnonzero(np.r_[True,l2[1:]!=l2[:-1]]),n]; rs=[(ix[x:y],int(l2[x]),False) for x,y in zip(b[:-1],b[1:]) if l2[x]>=0]
                for ix,j,cl in rs:
                    if len(ix)<3: continue
                    q=xy[ix]; kk=4 if j==G or i==G else 5
                    zr=R[RT.nearest(shapely.points(q)),2]; d=np.zeros_like(q); e=q[1:]-q[:-1]; e=e/np.maximum(np.hypot(*e.T),1e-6)[:,None]; d[:-1]+=e; d[1:]+=e
                    if cl: d[0]=d[-1]=e[0]+e[-1]
                    d/=np.maximum(np.hypot(*d.T),1e-6)[:,None]; N=np.stack([-d[:,1],d[:,0]],1); W=W4 if kk==4 else W5; H=[]
                    def top(o,ref,cap):
                        p,t,h=g.at(q+N*o); ok=(g.k[t]<5)&(np.abs(h-ref[p])<cap); f=first_by(p[ok],h[ok],len(q)); r_=np.full(len(q),np.nan); m=f>=0; r_[m]=h[ok][f[m]]; tt=np.full(len(q),-1); tt[m]=t[ok][f[m]]; return r_,tt
                    yl,tl=top(.09,zr,1.2); yr_,trr=top(-.09,np.where(np.isfinite(yl),yl,zr),.4); ok=np.isfinite(yl)|np.isfinite(yr_)
                    if ok.sum()<3: continue
                    yl=np.where(np.isfinite(yl),yl,yr_); yr_=np.where(np.isfinite(yr_),yr_,yl); I_=np.arange(len(q)); yl=np.interp(I_,I_[ok],yl[ok]); yr_=np.interp(I_,I_[ok],yr_[ok])
                    for o,ref in ((W*.42,yl),(W,yl),(-W*.42,yr_),(-W,yr_)): h,_=top(o,ref,.4); H.append(np.where(np.isfinite(h),h-ref,0))
                    tc=lambda o,k_,z: (lambda p,t,h:(lambda m:[*np.round(g.col[t[m]][:,:,:3].reshape(-1,3).mean(0)).astype(int).tolist(),int(np.bincount(g.col[t[m]][:,0,3]).argmax())] if m.any() else None)((g.k[t]==k_)&(np.abs(h-z[p])<.3)))(*g.at(q+N*o))
                    ca=tc(.35,i,yl) or tc(.12,i,yl); cb=tc(-.35,j,yr_) or tc(-.12,j,yr_)
                    if ca is None or cb is None: continue
                    for c_,q_ in ((ca,i),(cb,j)):
                        if c_[3]==255 and g.name not in PORT or c_[3]==116: c_[3]=TAG[q_]
                    PP=np.c_[q,yl,yr_]; HH=np.stack(H,1); ds=np.hypot(*np.diff(q,axis=0).T)   # 축대를 타고 오르거나 층이 바뀌는 자리에서는 줄을 끊어요
                    bad=(np.abs(yl-yr_)>.26); st_=(np.maximum(np.abs(np.diff(yl)),np.abs(np.diff(yr_)))>.55*ds+.05)|bad[1:]|bad[:-1]; cut=np.r_[0,np.flatnonzero(st_)+1,len(q)]; sub=[(x,y) for x,y in zip(cut[:-1],cut[1:]) if y-x>=3]
                    for x,y in sub:
                        P2,H2=PP[x:y],HH[x:y]
                        if np.hypot(*np.diff(P2[:,:2],axis=0).T).sum()<.8: continue
                        kp=keepidx(np.c_[P2,H2],.05,.02); out.append((kk,i,j,cl and y-x==len(q),P2[kp],ca+cb,H2[kp]))
    return out
def keepidx(M,tx,ty):
    keep=np.zeros(len(M),bool); keep[[0,-1]]=True; st=[(0,len(M)-1)]
    while st:
        a,b=st.pop()
        if b-a<2: continue
        A_,B_=M[a],M[b]; d=B_[:2]-A_[:2]; L=np.hypot(*d); Q=M[a+1:b]; t=np.clip(((Q[:,:2]-A_[:2])@d)/max(L*L,1e-9),0,1); ds=np.hypot(*(Q[:,:2]-A_[:2]-t[:,None]*d).T); dh=np.abs(Q[:,2:]-(A_[2:]+t[:,None]*(B_[2:]-A_[2:]))).max(1); v=np.maximum(ds/tx,dh/ty); m=int(v.argmax())
        if v[m]>1: keep[a+1+m]=True; st+=[(a,a+1+m),(a+1+m,b)]
    return np.flatnonzero(keep)
def heading(P,e):
    q=P[:,:2] if e==0 else P[::-1,:2]; d=np.hypot(*(q-q[0]).T); k=np.flatnonzero(d>.6); v=q[k[0] if len(k) else -1]-q[0]; v=v/max(np.hypot(*v),1e-6); return v if e==0 else -v
def merge(L):
    """끝과 처음이 맞닿은 같은 갈래의 줄을 하나로 이어요(띠가 토막마다 사라지지 않게)"""
    L=list(L); 
    for kk in range(6):
        ch=True
        while ch:
            ch=False; ids=[n for n,l in enumerate(L) if l and l[0]==kk and not l[3]]
            if len(ids)<2: break
            st_=np.array([L[n][4][0,:2] for n in ids]); en=np.array([L[n][4][-1,:2] for n in ids]); tr=STRtree(shapely.points(st_)); q=tr.query(shapely.points(en),predicate="dwithin",distance=1.4 if kk<4 else .9); used=set(); q=(q[0][(o_:=np.argsort(np.hypot(*(st_[q[1]]-en[q[0]]).T),kind='stable'))],q[1][o_])
            for a,b in zip(*q):
                A_,B_=ids[a],ids[b]
                if a==b or A_ in used or B_ in used or L[A_][1:3]!=L[B_][1:3]: continue
                if abs(L[A_][4][-1,2:]-L[B_][4][0,2:]).max()>.3: continue
                gp=st_[b]-en[a]; gl=float(np.hypot(*gp))
                if kk<4 and gl>.16:   # 잠깐 끊긴 경계석: 곧게 이어지는 방향일 때만 이어요
                    da,db=heading(L[A_][4],-1),heading(L[B_][4],0); u=gp/gl
                    if da@u<.86 or db@u<.86 or abs(L[A_][4][-1,2:]-L[B_][4][0,2:]).max()>.12: continue
                P_=np.vstack([L[A_][4],L[B_][4][1:]]) if len(L[B_][4])>1 else L[A_][4]; H=np.vstack([L[A_][6],L[B_][6][1:]]) if L[A_][6] is not None else None; L[A_]=(kk,*L[A_][1:3],False,P_,L[A_][5],H); L[B_]=None; used|={A_,B_}; ch=True
            L=[l for l in L if l]
    return L
def unzig(L):
    """톱니처럼 꺾이는 경계석 줄: 왔다 갔다 하는 구간만 부드럽게 펴요(네모난 모서리와 굽은 길은 그대로)"""
    out=[]; n_=0; from scipy.ndimage import gaussian_filter1d as gf
    for l in L:
        kk,i,j,cl,P_,ex,H=l; d=np.hypot(*np.diff(P_[:,:2],axis=0).T); ln=d.sum()
        if kk>3 or ln<2.5 or len(P_)<5: out.append(l); continue
        s_=np.r_[0,np.cumsum(d)]; m=int(ln/.2)+1; q=np.linspace(0,ln,m); R=np.stack([np.interp(q,s_,P_[:,c]) for c in range(4)],1); v=np.diff(gf(R[:,:2],1,axis=0,mode="wrap" if cl else "nearest"),axis=0); a=np.arctan2(v[:,1],v[:,0]); t=(np.diff(a)+np.pi)%(2*np.pi)-np.pi; t=np.r_[0,t,0]; w=np.ones(13); A_=np.convolve(np.abs(t),w,"same"); B_=np.abs(np.convolve(t,w,"same")); z=(A_>1.9)&(B_<.45*A_)
        c4=np.convolve(t,np.ones(4),"same"); sg=np.where(c4>.45,1,np.where(c4<-.45,-1,0)); ev=[]   # 꺾임의 방향이 세 번 넘게 번갈아 바뀔 때만 톱니로 봐요(두 번 꺾인 네모 모서리는 그대로)
        for e,v in enumerate(sg):
            if v and (not ev or ev[-1][1]!=v): ev.append((e,v))
        ok=np.zeros(len(z),bool)
        for e in range(len(ev)-3):
            if (ev[e+3][0]-ev[e][0])*.2<4.5: ok[max(0,ev[e][0]-4):ev[e+3][0]+5]=True
        z&=ok
        if not z.any(): out.append(l); continue
        z=np.convolve(z.astype(float),np.ones(9),"same")>0; b=np.clip(gf(z.astype(float),3)*1.6,0,1)[:,None]; sm=gf(R,4.5,axis=0,mode="wrap" if cl else "nearest")
        if not cl: sm[0],sm[-1]=R[0],R[-1]
        R=R*(1-b)+sm*b; n_+=z.sum()*.2; kp=keepidx(R,.02,.012); out.append((kk,i,j,cl,R[kp],ex,H))
    print("  편 톱니 줄",round(n_),"m"); return out
def mouths(L,g):
    """길 어귀: 풀밭 사이로 난 길이 차도·마당과 만나는 짧은 줄은 낮춤 경계석(비스듬히 눕힌 화강석, 갈래 6)으로 곧게 마감해요"""
    out=[]; n=0
    for l in L:
        kk,i,j,cl,P_,ex,H=l; sg=np.hypot(*np.diff(P_[:,:2],axis=0).T); ln=sg.sum()
        if kk not in (0,2,3) or cl or not .8<ln<16: out.append(l); continue
        d=(P_[-1,:2]-P_[0,:2])/max(np.hypot(*(P_[-1,:2]-P_[0,:2])),1e-6); o=(.45,.8,1.2); u_=np.array([-d[1],d[0]]); q=np.array([P_[0,:2]-d*v+u_*y for v in o for y in (-.35,0,.35)]+[P_[-1,:2]+d*v+u_*y for v in o for y in (-.35,0,.35)]); zr=np.r_[np.full(9,P_[0,2:].max()),np.full(9,P_[-1,2:].max())]; p,t,h=g.at(q); ok=(np.abs(h-zr[p])<.4)&(g.k[t]<5); f=first_by(p[ok],h[ok],18); gr=np.array([f[e]>=0 and g.k[t[ok][f[e]]] in (G,D) for e in range(18)])
        if not (gr[:9].any() and gr[9:].any()): out.append(l); continue
        ar=[max([u.area for u in g.U[c][STRtree(g.U[c]).query(LineString(P_[:,:2]),predicate="dwithin",distance=.12)]],default=0) if len(P_)>1 and len(g.U[c]) else 0 for c in (i,j)]
        if min(ar)<18: out.append(l); continue   # 평상·깔개처럼 작은 판은 길이 아니에요
        hi=1 if (P_[:,2]-P_[:,3]).mean()>=0 else -1; mp=shapely.get_coordinates(shapely.line_interpolate_point(LineString(P_[:,:2]),np.linspace(.12,.88,7),normalized=True)); dp=np.array([-d[1],d[0]])*hi; q=np.concatenate([mp+dp*v for v in (.5,1.1)]); zr=np.interp(np.tile(np.linspace(.12,.88,7),2)*ln,np.r_[0,np.cumsum(sg)],P_[:,2:].max(1)); p,t,h=g.at(q); ok=(np.abs(h-zr[p])<.4)&(g.k[t]<5); f=first_by(p[ok],h[ok],14); dn=np.array([f[e]>=0 and g.k[t[ok][f[e]]] in (A,P,C) for e in range(14)])
        if dn.mean()<.72: out.append(l); continue   # 풀밭을 두른 가는 돌줄은 어귀가 아니에요
        for e in (0,-1):   # 끝이 못 미친 자리: 양옆 바닥이 그대로인 데까지 늘려요
            u=d*(-1 if e==0 else 1); st=np.arange(.1,1.45,.1); q=np.concatenate([P_[e,:2]+u*st[:,None]+dp*v for v in (.14,-.14)]); p,t,h=g.at(q); ok=(np.abs(h-P_[e,2:].max())<.3)&(g.k[t]<5); f=first_by(p[ok],h[ok],2*len(st)); c_=np.array([g.k[t[ok][f[v]]] if f[v]>=0 else -1 for v in range(2*len(st))]).reshape(2,-1); w1,w2=(i,j) if hi>0 else (j,i); gd=(c_[0]==w1)&(c_[1]==w2); m=len(st) if gd.all() else int(np.argmin(gd))
            if 0<m<len(st): N_=np.r_[P_[e,:2]+u*st[m-1],P_[e,2:]]; P_=np.vstack([N_,P_]) if e==0 else np.vstack([P_,N_])
        sg=np.hypot(*np.diff(P_[:,:2],axis=0).T); ln=sg.sum()
        n+=1; m_=np.interp(np.linspace(0,1,max(2,int(ln/1.)+1)),np.r_[0,np.cumsum(sg)]/ln,np.arange(len(P_))); P_=np.stack([np.interp(m_,np.arange(len(P_)),v) for v in P_.T],1)
        for _ in range(2):
            if len(P_)>2: Q_=P_.copy(); Q_[1:-1]=(P_[:-2]+2*P_[1:-1]+P_[2:])/4; P_=Q_
        s_=np.diff(P_[:,:2],axis=0); s_/=np.maximum(np.hypot(*s_.T),1e-6)[:,None]; V_=np.array([s_[max(0,v-1)]+s_[min(v,len(s_)-1)] for v in range(len(P_))]); V_=np.c_[V_[:,1],-V_[:,0]]*hi; V_/=np.maximum(np.hypot(*V_.T),1e-6)[:,None]   # 낮은 쪽을 보는 방향
        def lev(o,ref):   # 줄에서 o 만큼 떨어진 자리의 실제 바닥 높이
            p,t,h=g.at(P_[:,:2]+V_*o); ok=(g.k[t]<5)&(np.abs(h-ref[p])<.2); f=first_by(p[ok],h[ok],len(P_)); r=ref.copy(); m=f>=0; r[m]=h[ok][f[m]]; return r
        yh,yl=P_[:,2:].max(1),P_[:,2:].min(1); yh=np.maximum(yh,np.maximum(lev(-.12,yh),lev(-.3,yh))); w=float(np.clip(.24+np.median(yh-yl)*2.2,.26,.6)); yl=np.maximum(lev(w,yl),lev(w*.6,yl)-np.maximum(yh-yl,0)*.35); yl=np.minimum(yl,yh); Y=np.c_[yh,yl] if hi>0 else np.c_[yl,yh]
        out.append((6,i,j,False,np.c_[P_[:,:2],Y],[int(round(w*100)),hi],None))
    return out,[],n
def simp2(P,t): return e3.simp(P,t,.012 if t<.03 else .02)
def side(g,P,w,closed):
    """줄에서 양옆으로 w 떨어진 땅이 줄보다 얼마나 높은지"""
    q=P[:,:2]; d=np.zeros_like(q); s=q[1:]-q[:-1]; s=s/np.maximum(np.hypot(*s.T),1e-6)[:,None]; d[:-1]+=s; d[1:]+=s
    if closed: v=s[0]+s[-1]; d[0]=d[-1]=v
    d/=np.maximum(np.hypot(*d.T),1e-6)[:,None]; N=np.stack([-d[:,1],d[:,0]],1); out=[]   # +N: 왼쪽(안쪽 바닥 a)
    for sg,z,w in ((1,P[:,2],w*.42),(1,P[:,2],w),(-1,P[:,3],w*.42),(-1,P[:,3],w)):
        p,t,h=g.at(q+N*w*sg); ok=(np.abs(h-z[p])<.45)&(g.k[t]<5); f=first_by(p[ok],h[ok],len(q)); r=np.zeros(len(q)); m=f>=0; r[m]=(h[ok][f[m]]-z[m]); out.append(r)
    return np.stack(out,1)
def export(s,L,g,S_,out):
    old=json.load(open(out)) if os.path.exists(out) else {}; d=dict(v=2,k=[],n=[],p=[],b=[],q=[]); q=np.array([.01,.01,.002,.002])
    for kind,i,j,cl,P_,ex,H in L:
        I=np.round(P_/q).astype(int); d["k"].append([kind,i,j,int(cl)]+(ex or [])); d["n"].append(len(I)); d["p"]+=np.vstack([I[:1],np.diff(I,axis=0)]).ravel().tolist()
        if H is not None: d["b"]+=np.round(H/.002).astype(int).ravel().tolist()
    F_=[(np.array(t),c) for t,c in zip(*g.patches[:2])] if len(g.patches) and len(g.patches[0]) else []
    for q_,c,k in S_: q_=np.array(q_); c=np.r_[np.round(c[:3]/2)*2,TAG[k] if c[3]==255 and s not in PORT else c[3]]; F_+=[(q_[[0,1,2]],c),(q_[[0,2,3]],c)]
    by={}
    for t,c in F_:
        i=np.round(t/[.01,.002,.01]).astype(int)
        if abs((i[1,0]-i[0,0])*(i[2,2]-i[0,2])-(i[2,0]-i[0,0])*(i[1,2]-i[0,2]))<3: continue
        by.setdefault(tuple(np.round(c).astype(int).tolist()),[]).append(i.ravel())
    for c,t in by.items(): t=np.array(t); f=t.reshape(-1,3); d["q"].append([*c,*f[0].tolist(),*np.diff(f,axis=0).ravel().tolist()])
    if "w" in old: d["w"]=old["w"]
    json.dump(d,open(out,"w"),separators=(",",":"))
# 겉모습이 밑바닥과 이미 같은 덮개 조각과 눈에 안 보이게 작은 조각은 빼요(자료 가볍게)
def slim(s,write=True):
    T,col,F,n,ar,k=ground(s); tree=STRtree(shapely.polygons(T[:,:,[0,2]])); pa=-n[:,0]/n[:,1]; pc=-n[:,2]/n[:,1]; pb=T[:,0,1]-pa*T[:,0,0]-pc*T[:,0,2]; f=f"{ROOT}/assets/walk/edges/{s}.json"; d=json.load(open(f)); P_=[];C_=[]
    for q in d["q"]: t=np.array(q[4:]).reshape(-1,3).cumsum(0).reshape(-1,3,3); P_.append(t); C_+=[tuple(q[:4])]*len(t)
    if not P_: return
    I=np.concatenate(P_); W=I*np.array([.01,.002,.01]); K=np.array(C_); a=np.abs((W[:,1,0]-W[:,0,0])*(W[:,2,2]-W[:,0,2])-(W[:,2,0]-W[:,0,0])*(W[:,1,2]-W[:,0,2]))/2; same=np.ones(len(I),bool)
    for w in ((1/3,1/3,1/3),(.8,.1,.1),(.1,.8,.1),(.1,.1,.8)):   # 가운데와 세 모서리 모두에서 밑바닥이 같을 때만
        c=(W*np.array(w)[None,:,None]).sum(1); p,t=tree.query(shapely.points(c[:,[0,2]]),predicate="intersects"); h=pa[t]*c[p,0]+pc[t]*c[p,2]+pb[t]; ok=(h<c[p,1]+.02)&(h>c[p,1]-.4); o=np.lexsort((h[ok],p[ok])); pp,tt=p[ok][o],t[ok][o]; last=np.r_[pp[1:]!=pp[:-1],True] if len(pp) else np.array([],bool); top=np.full(len(I),-1); top[pp[last]]=tt[last]; m=top>=0; cc=col[top].astype(float).mean(1)
        same&=m&(k[top]<5)&(cc[:,3]==K[:,3])&(np.abs(cc[:,:3]-K[:,:3]).max(1)<8)&(np.abs(c[:,1]-(pa[top]*c[:,0]+pc[top]*c[:,2]+pb[top]))<.035)
    # 네 점은 같아도 가장자리에 다른 바닥(풀 귀퉁이)이 실낱만큼 걸친 조각은 남겨요
    j=np.flatnonzero(same); pj=shapely.polygons(W[j][:,:,[0,2]]); p,t=tree.query(pj,predicate="intersects"); m=(k[t]<5)&(k[t]!=k[top[j[p]]]); p,t=p[m],t[m]
    if len(p):
        q=shapely.intersection(shapely.make_valid(pj[p]),shapely.polygons(T[t][:,:,[0,2]])); ok=shapely.area(q)>2e-4; p,t,q=p[ok],t[ok],q[ok]; c=shapely.get_coordinates(shapely.point_on_surface(q)); hh=pa[t]*c[:,0]+pc[t]*c[:,1]+pb[t]; z=np.abs(hh-W[j[p]][:,:,1].mean(1))<.05; same[j[p[z]]]=False
    kp=~same&(a>.0003); by={}
    for t,c,ok in zip(I,C_,kp):
        if ok: by.setdefault(c,[]).append(t.ravel())
    d["q"]=[]
    for c,t in by.items(): t=np.array(t); t=t[np.lexsort((np.round(t[:,2]/400),np.round(t[:,0]/400)))]; v=t.reshape(-1,3); d["q"].append([*map(int,c),*v[0].tolist(),*np.diff(v,axis=0).ravel().tolist()])
    b0=os.path.getsize(f)
    if write: json.dump(d,open(f,"w"),separators=(",",":"))
    print(s,"세모",len(I),"→",int(kp.sum()),"KB",b0//1024,"→",os.path.getsize(f)//1024,"gz",len(gzip.compress(open(f,"rb").read()))//1024,flush=True)
def edge_lines(s):
    J=json.load(open(f"{ROOT}/assets/walk/edges/{s}.json")); q=0; out=[]; P=J["p"]
    for k,n in zip(J["k"],J["n"]): out.append((k,np.array(P[q:q+4*n]).reshape(-1,4).cumsum(0)*[.01,.01,.002,.002],P[q:q+4*n])); q+=4*n
    return J,out
def edge_save(s,J,L): J["k"]=[l[0] for l in L]; J["n"]=[len(l[2])//4 for l in L]; J["p"]=[v for l in L for v in l[2]]; json.dump(J,open(f"{ROOT}/assets/walk/edges/{s}.json","w"),separators=(",",":"))
def wavy(s,U,wr=True):
    """포장과 포장 사이 띠돌·측구가 이리저리 구불거리는 토막만 걷어요(U: 다시 그리기 전의 바닥 그림)"""
    tr=STRtree(U); J,L=edge_lines(s); keep=[]; dl=0; ex=[]
    for l in L:
        k,a,raw=l
        if k[0] not in (2,3): keep.append(l); continue
        P=a[:,:2]; d=np.diff(P,axis=0); ln=np.hypot(*d.T); cs=np.r_[0,np.cumsum(ln)]; T=cs[-1]
        if T<1.: keep.append(l); continue
        h=.4; m=max(4,int(T/h)+1); q=np.linspace(0,T,m); R=np.stack([np.interp(q,cs,a[:,c]) for c in range(4)],1); v=np.diff(R[:,:2],axis=0); u=v/np.maximum(np.hypot(*v.T),1e-9)[:,None]; N=np.c_[-u[:,1],u[:,0]]; mid=(R[1:,:2]+R[:-1,:2])/2; nc=np.zeros(m-1,bool)
        for o in (.25,-.25): z=np.zeros(m-1,bool); z[tr.query(shapely.points(mid+N*o),predicate="intersects")[0]]=True; nc|=~z
        an=np.arctan2(v[:,1],v[:,0]); t=(np.diff(an)+np.pi)%(2*np.pi)-np.pi; t2=np.convolve(t,np.ones(2),"same") if len(t)>2 else t; ev=[]   # 꺾임 방향이 6 m 안에서 네 번 넘게 번갈아 바뀌면 구불구불한 줄
        for e,x in enumerate(t2):
            if abs(x)>.24:
                sg=1 if x>0 else -1
                if not ev or ev[-1][1]!=sg: ev.append((e+1,sg))
        bad=np.zeros(m,bool)
        for e in range(len(ev)-3):
            x,y=ev[e][0],ev[e+3][0]
            if (y-x)*h<6 and (k[0]==3 or nc[max(0,x-1):y+1].mean()>.25): bad[max(0,x-3):y+4]=True
        if not bad.any(): keep.append(l); continue
        dl+=bad.sum()*h; ex.append((round(float(bad.sum()*h),1),k[0],R[int(np.flatnonzero(bad)[0])][:2].round(1).tolist())); e=0
        while e<m:
            if bad[e]: e+=1; continue
            f=e
            while f<m and not bad[f]: f+=1
            if (f-e)*h>=2.4:
                r=R[e:f]; kp=keepidx(r,.02,.012); Q=np.round(r[kp]/[.01,.01,.002,.002]).astype(int)
                if len(Q)>1: D=np.vstack([Q[:1],np.diff(Q,axis=0)]); keep.append(([*k[:3],0,*k[4:]],Q*[.01,.01,.002,.002],D.reshape(-1).tolist()))
            e=f
    if wr and dl: edge_save(s,J,keep)
    ex.sort(reverse=True); print(s,"걷은 줄",round(dl),"m",len(L)-len(keep),ex[:6],flush=True)
def tidy(a,cl):
    P=a.copy(); ch=True
    while ch and len(P)>3:
        ch=False; d=np.hypot(*np.diff(P[:,:2],axis=0).T); i=int(d.argmin())
        if d[i]<.16:
            if i==0 and not cl: P=np.delete(P,1,0)
            elif i==len(d)-1 and not cl: P=np.delete(P,len(P)-2,0)
            elif cl and i in (0,len(d)-1): 
                m=(P[i]+P[i+1])/2; P=np.delete(P,i+1 if i==0 else i,0); P[0]=P[-1]=m
            else: P[i]=(P[i]+P[i+1])/2; P=np.delete(P,i+1,0)
            ch=True
    if not cl:
        for e in (0,1):
            if len(P)>2:
                Q=P if e==0 else P[::-1]; u=Q[2,:2]-Q[0,:2]; L=np.hypot(*u)
                if np.hypot(*(Q[1,:2]-Q[0,:2]))<.32 and L>1e-6 and abs(u[0]*(Q[1,1]-Q[0,1])-u[1]*(Q[1,0]-Q[0,0]))/L<.08: P=np.delete(P,1 if e==0 else len(P)-2,0)
    return P
def shortseg(s):
    J,L=edge_lines(s); out=[]; n=0
    for k,a,raw in L:
        if k[0] in (4,5) or len(a)<4 and k[0]!=1 or len(a)<3: out.append((k,a,raw)); continue
        P=tidy(a,bool(k[3]))
        if len(P)==len(a): out.append((k,a,raw)); continue
        n+=len(a)-len(P); I=np.round(P/[.01,.01,.002,.002]).astype(int); out.append((k,P,np.vstack([I[:1],np.diff(I,axis=0)]).reshape(-1).tolist()))
    if n: edge_save(s,J,out)
    print(s,"줄인 꼭짓점",n,"/",sum(len(a) for _,a,_ in L))
def seal(s):
    f=f"{ROOT}/assets/walk/edges/{s}.json"; d=json.load(open(f)); P_=[];C_=[]
    for q in d["q"]: t=np.array(q[4:]).reshape(-1,3).cumsum(0).reshape(-1,3,3); P_.append(t); C_+=[tuple(q[:4])]*len(t)
    if not P_: return
    # 다시 그린 차선(흰 줄·노란 줄)은 빼요: 두 줄 사이가 메워지면 안 돼요
    C0=np.array(C_); paint=(C0[:,:3].min(1)>150)|((C0[:,0]>115)&(C0[:,1]>70)&(C0[:,2]<.45*C0[:,0])&(C0[:,1]>.55*C0[:,0])&(C0[:,3]!=111)); P_=[np.concatenate(P_)[~paint]]; C_=[c for c,p in zip(C_,paint) if not p]
    if not C_: return
    W=np.concatenate(P_)*np.array([.01,.002,.01]); pj=shapely.make_valid(shapely.polygons(W[:,:,[0,2]])); tr=STRtree(pj); n=np.cross(W[:,1]-W[:,0],W[:,2]-W[:,0]); ok=np.abs(n[:,1])>1e-5; n1=np.where(ok,n[:,1],1.); qa=-n[:,0]/n1; qc=-n[:,2]/n1; qb=W[:,0,1]-qa*W[:,0,0]-qc*W[:,0,2]; ar=np.abs(n[:,1])/2
    T,col,F,_n,_ar,k=ground(s); tree=STRtree(shapely.polygons(T[:,:,[0,2]])); m=np.where(np.abs(_n[:,1])<1e-9,1e-9,_n[:,1]); pa=-_n[:,0]/m; pc=-_n[:,2]/m; pb=T[:,0,1]-pa*T[:,0,0]-pc*T[:,0,2]
    u=shapely.unary_union(pj); H=[]
    for p in shapely.get_parts(u): H+=[h for h in shapely.get_parts(minus(p.buffer(.03,join_style="mitre").buffer(-.03,join_style="mitre"),p)) if h.geom_type=="Polygon"] if p.area>.05 else []
    H=np.array(H,dtype=object); H=H[(shapely.area(H)>1e-4)&(shapely.area(H)<.06)&(shapely.length(H)<5)] if len(H) else H; add={}; m_=0; tot=0.
    for h in H:
        c=h.representative_point(); i=tr.query(h.buffer(.02),predicate="intersects"); i=i[ok[i]&(ar[i]>4e-4)]
        if not len(i): continue
        z=qa[i]*c.x+qc[i]*c.y+qb[i]; j=i[int(np.argmax(np.where(z>z.max()-.03,ar[i],0)))]; zj=qa[j]*c.x+qc[j]*c.y+qb[j]
        t=tree.query(c,predicate="intersects"); y=pa[t]*c.x+pc[t]*c.y+pb[t]; w=(y<zj+.03)&(y>zj-.2)
        if not w.any(): continue
        t0=t[w][int(np.argmax(y[w]))]; g0=col[t0].astype(float).mean(0)
        if g0[3]==C_[j][3] and np.abs(g0[:3]-np.array(C_[j][:3])).max()<9: continue
        b=h.buffer(.02,join_style="mitre").simplify(.008); m_+=1; tot+=h.area
        for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(b)):
            xy=np.array(tri.exterior.coords)[:3]; yy=qa[j]*xy[:,0]+qc[j]*xy[:,1]+qb[j]; I=np.round(np.c_[xy[:,0],yy,xy[:,1]]/[.01,.002,.01]).astype(int)
            if abs((I[1,0]-I[0,0])*(I[2,2]-I[0,2])-(I[2,0]-I[0,0])*(I[1,2]-I[0,2]))<1: continue
            add.setdefault(C_[j],[]).append(I.ravel())
    # 포장으로 메운 자리 가장자리에 실낱처럼 남은 풀(둥근 귀퉁이의 얇은 세모): 옆 조각 빛깔로 덮어요
    C4=np.array(C_); hp=np.flatnonzero((C4[:,3]!=123)&ok&(ar>2e-4)&~((C4[:,1]>C4[:,0]*1.06)&(C4[:,1]>C4[:,2]*1.22))); gt=np.flatnonzero((k==0)&(np.abs(_n[:,1])>1e-6)); gp=shapely.polygons(T[gt][:,:,[0,2]]); m2=0; t2=0.
    if len(hp) and len(gt):
        a1,b1=STRtree(gp).query(pj[hp],predicate="dwithin",distance=.03); c=W[hp[a1]].mean(1)[:,[0,2]]; yg=pa[gt[b1]]*c[:,0]+pc[gt[b1]]*c[:,1]+pb[gt[b1]]; yh=qa[hp[a1]]*c[:,0]+qc[hp[a1]]*c[:,1]+qb[hp[a1]]; nz=(yh>yg-.01)&(yh<yg+.05); near=np.unique(b1[nz]); low=np.zeros(len(pj),bool); low[hp[a1[yh<yg-.03]]]=True; hi_=~low; uh=shapely.unary_union(pj[hi_]); Fg=F[gt[near]]; L_=np.concatenate([pieces(np.array([minus(mk_(gp[near[Fg==v]]).buffer(.0005),uh.buffer(.0005))],dtype=object)) for v in np.unique(Fg)]) if len(near) else []
        for h in L_:
            if h.area<1.5e-4 or h.area>.08 or h.length>6 or not h.buffer(-.03).is_empty: continue
            c=h.representative_point(); i=tr.query(h.buffer(.02),predicate="intersects"); i=i[np.isin(i,hp)&~low[i]]
            if not len(i): continue
            j=i[int(ar[i].argmax())]; t=gt[near][np.flatnonzero(shapely.intersects(gp[near],c.buffer(.01)))]
            if not len(t): continue
            t0=t[0]; y0=pa[t0]*c.x+pc[t0]*c.y+pb[t0]; zj=qa[j]*c.x+qc[j]*c.y+qb[j]
            if not -.03<zj-y0<.2: continue
            m2+=1; t2+=h.area; e_=max(zj-y0,.012)
            for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(h.buffer(.012,join_style="mitre").simplify(.006))):
                xy=np.array(tri.exterior.coords)[:3]; yy=pa[t0]*xy[:,0]+pc[t0]*xy[:,1]+pb[t0]+e_; I=np.round(np.c_[xy[:,0],yy,xy[:,1]]/[.01,.002,.01]).astype(int)
                if abs((I[1,0]-I[0,0])*(I[2,2]-I[0,2])-(I[2,0]-I[0,0])*(I[1,2]-I[0,2]))<1: continue
                add.setdefault(C_[j],[]).append(I.ravel())
    print("  남은 풀 실낱",m2,round(t2,2),"m²")
    for c,t in add.items(): v=np.array(t).reshape(-1,3); d["q"].append([*map(int,c),*v[0].tolist(),*np.diff(v,axis=0).ravel().tolist()])
    if add: json.dump(d,open(f,"w"),separators=(",",":"))
    print(s,"메운 틈",m_,round(tot,2),"m² 세모",sum(len(t) for t in add.values()),"KB",os.path.getsize(f)//1024,flush=True)
if __name__=="__main__":
    for s in sys.argv[1:]:
        t0=time.time(); g=load_(s); g.name=s; split_dirt(g); white_floor(g); old_grass(g); drop_wrong(g); U0=np.concatenate([g.U[i] for i in range(5) if len(g.U[i])]); apply(g,s); g._oa=None
        L,E=lines2(g); L=unzig(merge(L)); L,rp,nm=mouths(L,g); L=[l for l in L if l[0]>1 or l[3] or np.hypot(*np.diff(l[4][:,:2],axis=0).T).sum()>1.5]; L+=blends(g); S_,gap=e3.seams(E,g); S_=list(S_)+rp; out=f"{ROOT}/assets/walk/edges/{s}.json"; repaint(g); export(s,L,g,S_,out); n=[0]*7; m=[0]*7
        for l in L: n[l[0]]+=len(l[4])-1; m[l[0]]+=np.hypot(*np.diff(l[4][:,:2],axis=0).T).sum()
        print(s,"어귀",nm,"줄",len(L),"길이",[round(x) for x in m],"KB",os.path.getsize(out)//1024,"gz",len(gzip.compress(open(out,"rb").read()))//1024,round(time.time()-t0),"초",flush=True); slim(s); wavy(s,U0); shortseg(s); seal(s)
