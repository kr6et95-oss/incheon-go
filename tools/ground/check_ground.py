"""바닥 검사: 같은 높이로 겹쳐 깜박이는 자리(Z)와 이웃 바닥 사이에 낀 외톨이 조각(S)을 찾아요. rast.c 를 gcc -O3 -shared -fPIC -o rast.so rast.c 로 먼저 지어요."""
import sys,ctypes,numpy as np,json
from ground import *; from collections import Counter; from scipy import ndimage as nd
lib=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),"rast.so")); S=.1; TW=1000
def cells(g):
    P=g.T.reshape(-1,3); lo,hi=P.min(0),P.max(0); bb=np.c_[g.XY.min(1),g.XY.max(1)]
    for x0 in np.arange(np.floor(lo[0]),hi[0],TW*S-4):
        for z0 in np.arange(np.floor(lo[2]),hi[2],TW*S-4):
            m=(bb[:,0]<x0+TW*S)&(bb[:,2]>x0)&(bb[:,1]<z0+TW*S)&(bb[:,3]>z0)&(g.k<5); idx=np.flatnonzero(m)
            if len(idx)<2: continue
            top=np.full(TW*TW,-1e9,np.float32); who=np.full(TW*TW,-1,np.int32); sec=top.copy(); sw=who.copy(); T=np.ascontiguousarray(g.T[idx]); k=np.ascontiguousarray(g.k[idx].astype(np.int32)); p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
            lib.rast(len(idx),p(T),p(k),TW,TW,ctypes.c_double(x0),ctypes.c_double(z0),ctypes.c_double(S),p(top),p(who),p(sec),p(sw))
            f=lambda w:np.where(w>=0,idx[np.maximum(w,0)],-1).reshape(TW,TW); yield x0,z0,top.reshape(TW,TW),f(who),sec.reshape(TW,TW),f(sw)
def reachmap(g,x0,z0,top):
    R,cell=g.R; m=(R[:,0]>x0-1)&(R[:,0]<x0+TW*S+1)&(R[:,1]>z0-1)&(R[:,1]<z0+TW*S+1); r=R[m]; c=.5; n=int(TW*S/c)+4; H=np.full((n,n),np.nan); i=((r[:,1]-z0)/c).astype(int)+2; j=((r[:,0]-x0)/c).astype(int)+2; ok=np.zeros((TW,TW),bool)
    if not len(r): return ok
    # 칸 둘레 두 칸 안에 걸을 수 있는 자리가 비슷한 높이로 있으면 '걷는 바닥'
    hi=np.full((n,n),-1e9); lo=np.full((n,n),1e9); np.maximum.at(hi,(np.clip(i,0,n-1),np.clip(j,0,n-1)),r[:,2]); np.minimum.at(lo,(np.clip(i,0,n-1),np.clip(j,0,n-1)),r[:,2]); q=int(cell/c)+1; hi=nd.maximum_filter(hi,2*q+1); lo=nd.minimum_filter(lo,2*q+1); k=int(c/S); up=lambda a:np.kron(a[2:-2,2:-2],np.ones((k,k)))[:TW,:TW]; hi,lo=up(hi),up(lo); return (top<hi+.3)&(top>lo-.3)
def zdif(g,c,x0,z0,top,w,sec,sw,rm,e=.006):
    both=rm&(w>=0)&(sw>=0)&(top-sec<e); return both&((np.abs(c[w]-c[sw]).max(2)>.03)|(g.k[w]!=g.k[sw])|(g.col[w,0,3]!=g.col[sw,0,3]))
def zfix(g,s):
    """아직 같은 높이로 겹쳐 깜박이는 자리: 이길 바닥의 조각을 살짝 위에 덮어요(장면 울타리 안은 옛 장면, 밖은 동네)"""
    from sink import extras,TOWN; from shapely.geometry import Polygon
    c=g.col[:,:,:3].mean(1)/255; pr=set()
    for x0,z0,top,w,sec,sw in cells(g):
        rm=reachmap(g,x0,z0,top); d=zdif(g,c,x0,z0,top,w,sec,sw,rm,.012)
        L,n=nd.label(d,np.ones((3,3))); 
        if not n: continue
        a=nd.sum_labels(d,L,range(1,n+1))*S*S; d=np.isin(L,np.flatnonzero(a>=.06)+1)
        if d.any(): pr|=set(map(tuple,np.unique(np.c_[w[d],sw[d]],axis=0).tolist()))
    if not pr: return 0
    K=[Polygon(q).buffer(0) for q in extras(s).get("keep",[])] if s in TOWN else []; K=shapely.unary_union(K) if K else None; nT=[];nC=[];nF=[];nk=[]
    by={}
    for a,b in pr:
        p=shapely.intersection(g.poly[a],g.poly[b],grid_size=.0005)
        if p.geom_type!="Polygon" or p.area<.004: continue
        if g.F[a]!=g.F[b]: old=K is not None and K.contains(p.representative_point()); win=a if (g.F[a]==0)==old else b
        else: q0=p.centroid; win=a if g.pa[a]*q0.x+g.pc[a]*q0.y+g.pb[a]>=g.pa[b]*q0.x+g.pc[b]*q0.y+g.pb[b] else b
        lo=b if win==a else a; q=np.asarray(p.exterior.coords)[:-1]; d=(g.pa[lo]-g.pa[win])*q[:,0]+(g.pc[lo]-g.pc[win])*q[:,1]+g.pb[lo]-g.pb[win]
        if np.abs(d).max()>.4: continue
        by.setdefault(win,[]).append((p,min(.03,max(0,d.max()))))
    for win,L in by.items():
        q=shapely.unary_union([shapely.buffer(p,.03,join_style="mitre",mitre_limit=1.5) for p,_ in L]).intersection(shapely.buffer(g.poly[win],.02,join_style="mitre",mitre_limit=1.5)).simplify(.012); up=.009+max(d for _,d in L)
        for w in pieces(q):
            if w.area<.004: continue
            for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(w)):
                xy=np.array(tri.exterior.coords)[:3]; nT.append(np.c_[xy[:,0],g.pa[win]*xy[:,0]+g.pc[win]*xy[:,1]+g.pb[win]+up,xy[:,1]]); nC.append(np.r_[g.col[win][:,:3].mean(0),TAG[g.k[win]] if g.col[win][0,3]==255 and g.name not in PORT else g.col[win][0,3]]); nF.append(g.F[win]); nk.append(g.k[win])
    if not nT: return 0
    N=(np.array(nT).reshape(-1,3,3),np.array(nC).reshape(-1,4),np.array(nk,int)); n=np.cross(N[0][:,1]-N[0][:,0],N[0][:,2]-N[0][:,0]); m=np.abs(n[:,1])>2e-3; N=tuple(q[m] for q in N); nF=np.array(nF,np.uint8)[m]
    g.set(np.concatenate([g.T,N[0]]),np.concatenate([g.col,np.repeat(np.round(N[1])[:,None],3,1).astype(np.uint8)]),np.r_[g.F,nF],np.r_[g.k,N[2]])
    g.patches=tuple(np.concatenate([x,y]) for x,y in zip(g.patches,N)) if len(g.patches) and len(g.patches[0]) else N; return m.sum()
def full(s):
    g=Ground(s,False); g.R=reach(s); n0=len(g.T); g.zn=zfix(g,s); 
    for _ in range(3):
        z_=zfix(g,s) if g.zn else 0; g.zn+=z_
        if z_<30: break
    g.nz=len(g.T)-n0; g.visible(); g.mend(g.tiny); return g
def check(g):
    c=g.col[:,:,:3].mean(1)/255; Z=[];SL=[]
    for x0,z0,top,w,sec,sw in cells(g):
        k=np.where(w>=0,g.k[w],-1); rm=reachmap(g,x0,z0,top); dif=zdif(g,c,x0,z0,top,w,sec,sw,rm)
        L,n=nd.label(dif,np.ones((3,3)))
        if n:
            a=nd.sum_labels(np.ones_like(L),L,range(1,n+1))*S*S; cm=nd.center_of_mass(L>0,L,range(1,n+1))
            for q in np.flatnonzero(a>=.12):
                o=np.argwhere(L==q+1); i,j=o[len(o)//2]
                if max(shapely.intersection(g.poly[w[u,v]],g.poly[sw[u,v]]).area for u,v in o[::max(1,len(o)//5)])<.004: continue   # 맞닿은 변이 재는 점에 딱 걸린 것
                Z.append((round(a[q],2),round(x0+j*S,1),round(z0+i*S,1),round(float(top[i,j]),2),CLS[k[i,j]],CLS[g.k[sw[i,j]]],int(g.F[w[i,j]]),int(g.F[sw[i,j]])))
        for y in range(5):
            M=k==y; 
            if not M.any(): continue
            L,n=nd.label(M); a=nd.sum_labels(M,L,range(1,n+1))*S*S; ob=nd.find_objects(L)
            for q in np.flatnonzero(a<4):
                if not rm[ob[q]][L[ob[q]]==q+1].any(): continue
                s=ob[q]; 
                if s[0].start<3 or s[1].start<3 or s[0].stop>TW-3 or s[1].stop>TW-3 or a[q]<.05: continue
                e=(slice(s[0].start-2,s[0].stop+2),slice(s[1].start-2,s[1].stop+2)); m=L[e]==q+1; ring=nd.binary_dilation(m,iterations=1)&~m; rk=k[e][ring]; hh=np.abs(top[e][ring]-top[e][m].mean())<.3; near=(rk>=0)&hh
                if near.mean()<.35: continue
                nb=np.bincount(rk[near]).argmax(); sk=np.where(sw[e]>=0,g.k[sw[e]],-1)
                if (sk[m]==nb).mean()>.5: continue   # 바닥 위에 얹힌 물건
                o=np.argwhere(m); i,j=o[len(o)//2]; SL.append((round(a[q],2),round(x0+(s[1].start-2+j)*S,1),round(z0+(s[0].start-2+i)*S,1),round(float(top[e][i,j]),2),CLS[y],CLS[np.bincount(rk[near]).argmax()],int(g.F[w[e][i,j]])))
    dd=lambda L:list({(round(q[1]*2),round(q[2]*2),q[4]):q for q in L}.values()); return dd(Z),dd(SL)
def report(g,s,N=6):
    Z,SL=check(g); print(s,"덧댐",g.zn,"깜박임",len(Z),round(sum(z[0] for z in Z),1),"m² · 외톨이",len(SL),round(sum(z[0] for z in SL),1)); print("   겹침",Counter((q[4],q[5],q[6],q[7]) for q in Z).most_common(5),"외톨이",Counter((q[4],q[5],q[6]) for q in SL).most_common(5)); json.dump([Z,SL],open(f"{GD}/{s}.chk","w"),default=float)
    for z in sorted(Z,reverse=True)[:N]: print("  Z",*z)
    for z in sorted(SL,reverse=True)[:N]: print("  S",*z,flush=True)
if __name__=="__main__":
    for s in sys.argv[1:]: report(full(s),s,14)
