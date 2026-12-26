"""걸어보기 장면의 바닥 읽기: dump_ground.mjs 가 게임 안에서 꺼낸 '걷는 바닥 둘레의 세모'를 풀밭·아스팔트·보도블록·시멘트·흙으로 나누고,
눈에 보이는 바닥끼리의 그림(겹친 것은 위쪽만), 사이에 낀 자투리 덮개, 맞닿은 줄을 셈해요. (2026-12-26)
쓰는 차례: dump_ground.mjs → make_edges.py(검사 결과를 찍고 assets/walk/edges/<장면>.json 을 써요). 장면 모형을 새로 지었으면
sink.py → ../sink_ground.mjs(겹친 바닥 내리기) → ../lattice_glb.mjs(칸 사이 실금 없애기)를 먼저 다시 해요."""
import json,base64,os,sys,time,numpy as np,shapely
GD=os.environ.get("GROUND_DIR","/tmp/gd"); ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"../.."))
from shapely import STRtree
def reach(s):
    d=json.load(open(f"{GD}/{s}.json")); R=np.frombuffer(base64.b64decode(d["reach"]),np.int16).reshape(-1,3).astype(float); return np.c_[d["x0"]+(R[:,0]+.5)*d["cell"],d["z0"]+(R[:,1]+.5)*d["cell"],R[:,2]/100],d["cell"]
CLS=["GRASS","ASPH","PAVE","CONC","DIRT","OTHER"]; G,A,P,C,D,O=range(6)
def load(s):
    d=json.load(open(f"{GD}/{s}.json")); return np.frombuffer(base64.b64decode(d["p"]),np.float32).reshape(-1,3,3).astype(float),np.frombuffer(base64.b64decode(d["c"]),np.uint8).reshape(-1,3,4),np.frombuffer(base64.b64decode(d["f"]),np.uint8)
def classify(col):
    c=col[:,:,:3].mean(1)/255; t=col[:,0,3]; r,g,b=c.T; mx=c.max(1); s=(mx-c.min(1))/np.maximum(mx,.001)
    k=np.full(len(c),O)
    dirt=(r>g)&(g>b); k[dirt]=D; k[s<.36]=P; k[((s<.09)&(mx<.30))|((s<.26)&(b>=r)&(mx<.38))]=A; k[(g>r*1.06)&(g>b*1.22)]=G
    k[~dirt&(s>=.36)&~((g>r*1.06)&(g>b*1.22))]=O
    k[t==123]=G; k[np.isin(t,(98,99))]=A; k[np.isin(t,(101,104,105,106,107,108,109,125))]=P; k[t==111]=C; k[(t==111)&(b<r*.66)]=D; k[np.isin(t,(96,97,102,103,110,112,113,114,115,117,118,119,120,121,122,124,126,127))]=O
    return k
from shapely import STRtree
def ground(s):
    T,col,F=load(s); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); ar=np.abs(n[:,1])/2; c_=col[:,:,:3].mean(1); m=(ar>2e-4)&~((np.ptp(T[:,:,1],axis=1)<1e-3)&(col[:,0,3]==116)&(F==1)&(np.ptp(c_,axis=1)<4)&(c_[:,0]>24)&(c_[:,0]<48));   # 건물 밑판(벽 안쪽)은 빼요
    T,col,F,n,ar=T[m],col[m],F[m],n[m],ar[m]
    k=classify(col); c=col[:,:,:3].mean(1)/255; mx=c.max(1); s_=(mx-c.min(1))/np.maximum(mx,.001); t=col[:,0,3]
    k[(t==116)&((s_>.45)|(mx>.55)|(mx<.12))]=O   # 칠한 선·검은 물건
    return T,col,F,n,ar,k
# 눈으로 보고 고친 자리: 장면 → [(둘레, 덮일 바닥, 덮을 바닥, 빛깔과 재질 번호)]
MANUAL={"dapdong":[([(60.4,-75),(64.3,-75),(64.3,-37),(60.4,-36.6)],G,A,(63,60,52,99)),([(61,-29.5),(66.3,-29.3),(66.3,-26.6),(61,-28)],G,C,(104,99,88,111))],"goryeogung":[([(36,104.5),(62,108.5),(62,115.6),(36,113)],C,P,(99,94,84,109))]}   # 길가 보도가 중간에서 시멘트로 바뀌던 토막
COVER={"dapdong","jeondeungsa"}   # 옛 장면 풀밭이 새 동네의 길·마당 위로 삐져나온 장면: 동네 바닥으로 덮어요
PORT={"paeru","goryeogung","incheon-dohobu","jeondeungsa","gwangseongbo","dapdong"}   # 번호 없는 색도 항만 결로 그리는 장면
TAG={G:123,A:98,P:109,C:111,D:111}
def mk(tri): return shapely.unary_union(shapely.make_valid(shapely.set_precision(tri,.002))).buffer(.012,join_style="mitre").buffer(-.012,join_style="mitre")
def minus(a,b,grid=.001):
    for f in (lambda:shapely.difference(a,b,grid_size=grid),lambda:shapely.difference(shapely.make_valid(a.buffer(0)),shapely.make_valid(b.buffer(0))),lambda:shapely.difference(a.buffer(.0007),b.buffer(.0007),grid_size=.002)):
        try: return f()
        except shapely.errors.GEOSException: pass
    return a
def only(a): return np.array([p if p.geom_type in ('Polygon','MultiPolygon') else shapely.MultiPolygon([q for q in shapely.get_parts(shapely.get_parts(p)) if q.geom_type=='Polygon']) for p in np.atleast_1d(a)],dtype=object)
def pieces(u): return np.array([p for p in shapely.get_parts(shapely.get_parts(u)) if p.geom_type=="Polygon"],dtype=object)
class Ground:
    def __init__(g,s,patch=True):
        g.name=s
        T,col,F,n,ar,k=ground(s); g.set(T,col,F,k); g.U={}; g.patches=[]; tiny={}
        for i in range(5):
            idx=np.flatnonzero(g.k==i); parts=pieces(mk(g.poly[idx])) if len(idx) else np.array([],object)
            if not len(parts): g.U[i]=parts; continue
            a=shapely.area(parts); t=(a<.8)|shapely.is_empty(shapely.buffer(parts,-.13))|(a/shapely.length(parts)<.1); tr=STRtree(parts[t]) if t.any() else None
            if tr is not None:
                q=tr.query(shapely.points(g.XY[idx].mean(1)),predicate="intersects"); g.k[idx[q[0]]]=O; g.k0[idx[q[0]]]=i
            tiny[i]=parts[t]; big_=parts[~t]; op=shapely.buffer(shapely.buffer(big_,-.13),.142,join_style="mitre",mitre_limit=2); hot=shapely.area(big_)-shapely.area(op)>2.   # 줄눈·선이 그물처럼 이어진 조각: 넓은 데만 바닥으로 남기고 선은 물건으로
            if hot.any():
                nets=[p for a_,b_ in zip(big_[hot],op[hot]) for p in pieces(minus(a_,b_)) if p.length>30 and p.area/p.length<.1]
                if nets:
                    nt=np.array(nets,dtype=object); q=STRtree(nt).query(shapely.points(g.XY[idx].mean(1)),predicate="intersects"); g.k[idx[q[0]]]=O; un=shapely.unary_union(nt).buffer(.013,join_style="mitre"); big_=np.array([*big_[~hot],*[p for a_ in big_[hot] for p in pieces(minus(a_,un)) if p.area>=.8]],dtype=object)
            g.U[i]=big_
        g.tiny=tiny
        if patch: g.mend(tiny)
    def set(g,T,col,F,k):
        g.T,g.col,g.F,g.k=T,col,F,k; g.k0=k.copy(); g.XY=T[:,:,[0,2]]; g.poly=shapely.polygons(g.XY); g.tree=STRtree(g.poly); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); g.ar=np.abs(n[:,1])/2
        g.pa=-n[:,0]/n[:,1]; g.pc=-n[:,2]/n[:,1]; g.pb=T[:,0,1]-g.pa*T[:,0,0]-g.pc*T[:,0,2]
    def visible(g):
        """겹친 바닥에서 아래에 깔려 안 보이는 부분을 빼서, 눈에 보이는 바닥끼리 딱 맞닿은 그림으로 만들어요"""
        idx=np.flatnonzero(g.k<5); T_=g.poly[idx]; tr=STRtree(T_); a,b=tr.query(T_,predicate="overlaps"); m=a<b; a,b=a[m],b[m]; a2,b2=tr.query(T_,predicate="contains_properly"); a,b=idx[np.r_[a,a2]],idx[np.r_[b,b2]]; m=(g.k[a]!=g.k[b]); a,b=a[m],b[m]
        q=shapely.intersection(g.poly[a],g.poly[b]); m=shapely.area(q)>4e-4; a,b,q=a[m],b[m],q[m]; c=shapely.get_coordinates(shapely.centroid(q)); h=lambda t:g.pa[t]*c[:,0]+g.pc[t]*c[:,1]+g.pb[t]; d=h(a)-h(b); m=np.abs(d)<.35; lo=np.where(d>0,b,a)[m]; q=q[m]; g.cut=set()
        nz=getattr(g,"nz",0); 
        for i in range(5):
            u=[*g.U[i]]; 
            if nz: u+=[p.buffer(.004,join_style="mitre") for p in g.poly[-nz:][g.k[-nz:]==i]]
            if not u: continue
            u=shapely.unary_union(shapely.make_valid(shapely.set_precision(shapely.make_valid(shapely.buffer(np.array(u,dtype=object),0)),.001))); L=q[g.k[lo]==i]
            if len(L): u=minus(u,shapely.unary_union(shapely.make_valid(shapely.set_precision(L,.001))).buffer(.006,join_style="mitre"))
            u=u.buffer(-.012,join_style="mitre").buffer(.024,join_style="mitre").buffer(-.012,join_style="mitre"); p=pieces(u); g.U[i]=p[shapely.area(p)>.02]
    def mend(g,tiny,big=5.,thin=.17):
        """이웃 바닥 사이에 낀 외톨이 조각과 실낱같이 좁은 끝: 둘레에서 가장 길게 맞닿은 바닥으로 덮어요"""
        Q=[]; g.why=[]; g.obj=set()
        for i in range(5):
            P_=g.U[i]
            for p in tiny.get(i,[]):
                if p.area>.02: Q.append((i,p)); g.obj.add(id(p))
            if not len(P_): continue
            a=shapely.area(P_); small=a<big
            if i!=P or True: Q+=[(i,p) for p in P_[small]]
            op=shapely.buffer(shapely.buffer(P_[~small],-thin,join_style="mitre",mitre_limit=2),thin+.012,join_style="mitre",mitre_limit=2)
            for w,o_ in zip(P_[~small],op):   # 가는 목으로만 이어진 작은 덩이
                if o_.geom_type=='MultiPolygon': Q+=[(i,p) for p in pieces(o_) if .05<p.area<big]
            for p in pieces(shapely.difference(only(shapely.make_valid(P_[~small])),only(shapely.make_valid(op)),grid_size=.001)):
                if .03<p.area<60 and p.length>.5 and p.area/p.length<thin*1.3 and len(p.interiors)<3: Q.append((i,p))
        # 옛 장면과 새 동네가 만나는 들쭉날쭉한 톱니: 단단한 바닥 쪽으로 메워 반듯하게
        seam=set()
        for i in (G,D):
            if not len(g.U[i]): continue
            soft=STRtree(g.U[i])
            for j in (A,P,C):
                if not len(g.U[j]): continue
                big_=g.U[j][shapely.area(g.U[j])>6]
                if not len(big_): continue
                cl=shapely.buffer(shapely.buffer(big_,1.2,quad_segs=3),-1.2,quad_segs=3); n_=pieces(np.array([minus(a,b) for a,b in zip(cl,big_)],dtype=object)); n_=n_[(shapely.area(n_)>.03)&(shapely.area(n_)<9)]
                x,y=soft.query(n_,predicate="intersects")
                for a,b in zip(x,y):
                    for p in pieces(shapely.intersection(n_[a],g.U[i][b],grid_size=.001)):
                        if p.area>.03: Q.append((i,p)); seam.add(id(p))
        force={}
        if g.name in COVER:
            from sink import extras; from shapely.geometry import Polygon
            K=shapely.unary_union([Polygon(q_).buffer(.2) for q_ in extras(g.name).get("keep",[])]) if extras(g.name).get("keep") else shapely.Polygon()
            for j in (A,P,C):
                m=(g.F==1)&(g.k==j)&(g.col[:,0,3]!=116)
                if not m.any() or not len(g.U[G]): continue
                ht=pieces(mk(g.poly[m])); x,y=STRtree(g.U[G]).query(ht,predicate="intersects"); tr_=STRtree(g.poly[m]); im=np.flatnonzero(m)
                for a,b in zip(x,y):
                    for p in pieces(minus(shapely.intersection(ht[a],g.U[G][b],grid_size=.001),K)):
                        if p.area<.03 or p.area>80: continue
                        r=p.representative_point(); q_=tr_.query(r,predicate="intersects")
                        if not len(q_): continue
                        t=im[q_[0]]; h1=g.pa[t]*r.x+g.pc[t]*r.y+g.pb[t]; pp,tt_,hh=g.at(np.array([[r.x,r.y]])); up=[h for q1,h in zip(tt_,hh) if g.k[q1]==G and g.F[q1]==0]
                        if not up or not -.05<max(up)-h1<.4: continue
                        Q.append((G,p)); force[id(p)]=(j,(*g.col[t][:,:3].mean(0),int(g.col[t][0,3])),0)
        for poly,i,j,cl_ in MANUAL.get(getattr(g,"name",""),[]):
            for u in g.U[i]:
                for p in pieces(shapely.intersection(u,shapely.Polygon(poly),grid_size=.001)):
                    if p.area>.03: Q.append((i,p)); force[id(p)]=(j,cl_,.034)
        if not Q: return
        q=np.array([p for _,p in Q],dtype=object); qi=np.array([i for i,_ in Q]); tr={j:STRtree(g.U[j]) if len(g.U[j]) else None for j in range(5)}; nT=[];nC=[];nF=[];nk=[]; done=0; ground_=[]
        ct=g.tree.query(q,predicate="intersects"); by={}
        for a_,b_ in zip(*ct): by.setdefault(a_,[]).append(b_)
        for n_,(i,p) in enumerate(Q):
            tt=[t for t in by.get(n_,[]) if (g.k[t]==i or g.k0[t]==i) and shapely.intersection(g.poly[t],p,grid_size=.0005).area>1e-4]
            if not tt: g.why.append(("notri",i,p)); continue
            if g.F[tt].mean()<.5 and i==P: continue   # 옛 장면의 좁은 돌띠(이미 있는 경계석)는 그대로
            ring=shapely.segmentize(p.boundary,.15); pts=shapely.get_coordinates(ring); c=np.asarray(p.centroid.coords[0]); 
            nb=shapely.buffer(p,.06).boundary; m=max(8,int(nb.length/.15)); pts=shapely.get_coordinates(shapely.line_interpolate_point(nb if nb.geom_type=="LineString" else shapely.get_parts(nb)[0],np.linspace(0,1,m,endpoint=False),normalized=True))
            z0=np.mean([g.T[t][:,1].mean() for t in tt]); pi,t,h=g.at(pts); ok=(g.k[t]!=O)&(np.abs(h-z0)<.45)&(g.k[t]!=i); f=first_by(pi[ok],h[ok],m); hit=f>=0
            if hit.mean()<.3 and id(p) not in force: g.why.append(("wall",i,p)); continue
            tj=t[ok][f[hit]]
            if id(p) in seam and abs(g.F[tt].mean()-g.F[tj].mean())<.5: continue
            ks=np.bincount(g.k[tj],minlength=5); j=int(ks.argmax()); tj=tj[g.k[tj]==j]
            u=np.unique(tj); inside=shapely.area(shapely.intersection(shapely.unary_union(g.poly[[x for x in by.get(n_,[]) if g.k[x]==j]] if any(g.k[x]==j for x in by.get(n_,[])) else shapely.box(0,0,0,0)),p))
            if inside>.5*p.area and (id(p) in g.obj or p.area<.8 and p.length<4.5): g.why.append(("over",i,p)); continue   # 바닥 위에 얹힌 물건(깔개·뚜껑)
            tc=u[np.argmax(np.bincount(np.searchsorted(u,tj)))]; colr=g.col[tj].reshape(-1,4)[:,:3].mean(0); tag=int(g.col[tc][0,3]); tag=TAG[j] if tag==255 and g.name not in PORT else tag
            up_=force[id(p)][2] if id(p) in force else 0
            if id(p) in force: j,c4,_u=force[id(p)]; colr=np.array(c4[:3],float); tag=c4[3]
            W=np.unique(np.round(np.concatenate([g.T[t] for t in tt]),3),axis=0); M_=np.c_[W[:,0]-c[0],W[:,2]-c[1],np.ones(len(W))]; cf=np.linalg.lstsq(M_,W[:,1],rcond=None)[0]; r_=np.abs(M_@cf-W[:,1]).max()
            if r_<.008 and len(tt)>2:   # 고른 땅이면 밑의 잔 세모를 따르지 않고 통째로 한 장
                for w in pieces(p.simplify(.015)):
                    if w.area<1e-3: continue
                    for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(w)): xy=np.array(tri.exterior.coords)[:3]; nT.append(np.c_[xy[:,0],(xy-c)@cf[:2]+cf[2]+.009+up_,xy[:,1]]); nC.append(np.r_[colr,tag]); nF.append(g.F[tc]); nk.append(j)
                ground_.append((i,j,p,round(p.area,2),len(nT))); continue
            for t in tt:
                for w in pieces(shapely.intersection(g.poly[t],p,grid_size=.0005)):
                    if w.area<1e-4: continue
                    for tri in shapely.get_parts(shapely.constrained_delaunay_triangles(w)):
                        xy=np.array(tri.exterior.coords)[:3]; y=g.pa[t]*xy[:,0]+g.pc[t]*xy[:,1]+g.pb[t]+.007+up_; nT.append(np.c_[xy[:,0],y,xy[:,1]]); nC.append(np.r_[colr,tag]); nF.append(g.F[tc]); nk.append(j)
            ground_.append((i,j,p,round(p.area,2),len(nT)))
        g.mended=ground_
        if not nT: return
        N=(np.array(nT).reshape(-1,3,3),np.array(nC).reshape(-1,4),np.array(nk,int)); g.patches=tuple(np.concatenate([x,y]) for x,y in zip(g.patches,N)) if len(g.patches) and len(g.patches[0]) else N
        C4=np.repeat(np.round(N[1])[:,None],3,1).astype(np.uint8); g.set(np.concatenate([g.T,N[0]]),np.concatenate([g.col,C4]),np.r_[g.F,np.array(nF,np.uint8)],np.r_[g.k,N[2]])
        for i in range(5):
            out=[p.buffer(.004,join_style="mitre") for a_,_,p,*_ in ground_ if a_==i]; add=[p for _,b_,p,*_ in ground_ if b_==i]
            if not out and not add: continue
            u=shapely.unary_union(list(g.U[i])) if len(g.U[i]) else shapely.Polygon()
            if out: u=minus(u,shapely.unary_union(out))
            if add: u=shapely.unary_union([u]+add).buffer(.012,join_style="mitre").buffer(-.012,join_style="mitre")
            q=pieces(u); g.U[i]=q[shapely.area(q)>.05]
    def at(g,pts):
        """점마다 겹친 세모: (점 번호, 세모 번호, 높이)"""
        q=g.tree.query(shapely.points(pts),predicate="intersects"); p,t=q; return p,t,g.pa[t]*pts[p,0]+g.pc[t]*pts[p,1]+g.pb[t]
def chunks(parts,step=.8):
    parts=shapely.orient_polygons(shapely.simplify(parts,.012)); R=shapely.get_rings(parts); xy,ri=shapely.get_coordinates(R,return_index=True)
    a,b=xy[:-1],xy[1:]; ok=ri[:-1]==ri[1:]; a,b,r=a[ok],b[ok],ri[:-1][ok]; L=np.hypot(*(b-a).T); ok=L>1e-3; a,b,r,L=a[ok],b[ok],r[ok],L[ok]
    n=np.ceil(L/step).astype(int); i=np.repeat(np.arange(len(a)),n); j=np.arange(len(i))-np.repeat(np.cumsum(n)-n,n); f0=j/n[i]; f1=(j+1)/n[i]
    return a[i]+(b[i]-a[i])*f0[:,None],a[i]+(b[i]-a[i])*f1[:,None],r[i]
def first_by(p,score,n):
    """점마다 score 가 가장 큰 줄 번호(-1 없음)"""
    o=np.lexsort((score,p)); q=p[o]; last=np.flatnonzero(np.r_[q[1:]!=q[:-1],True]) if len(q) else np.array([],int); out=np.full(n,-1); out[q[last]]=o[last]; return out
def scan(g,W=.25,off=.07):
    if g.name=="paeru": W=.33   # 옛 차이나타운: 찻길 판이 보도보다 한 뼘 높은 곳이 있어요
    E=[]; g.bnd={i:STRtree(shapely.get_rings(g.U[i])) if len(g.U[i]) else None for i in range(5)}; stat={}
    for i in range(5):
        if not len(g.U[i]): continue
        a,b,r=chunks(g.U[i]); m=(a+b)/2; d=b-a; L=np.hypot(*d.T); d/=L[:,None]; nl=np.stack([d[:,1],-d[:,0]],1); left=np.stack([-d[:,1],d[:,0]],1)   # shapely: 반시계 = 왼쪽이 안
        pin=m+left*off; pout=m-left*off; N=len(m)
        p,t,h=g.at(pin); ok=g.k[t]==i; f=first_by(p[ok],h[ok],N); has=f>=0; zi=np.full(N,np.nan); zi[has]=h[ok][f[has]]; ti=np.full(N,-1); ti[has]=t[ok][f[has]]
        cov=np.zeros(N,bool); c=(g.k[t]!=i)&(g.k[t]!=O)&(h>zi[p]+.004)&(h<zi[p]+.35); cov[p[c]]=True
        p,t,h=g.at(pout); near=np.abs(h-zi[p])<W; ok=near&(g.k[t]!=O); f=first_by(p[ok],h[ok],N); hs=f>=0; zo=np.full(N,np.nan); zo[hs]=h[ok][f[hs]]; to=np.full(N,-1); to[hs]=t[ok][f[hs]]; j=np.full(N,-1); j[hs]=g.k[to[hs]]
        ob=np.zeros(N,bool); c=near&(g.k[t]==O)&((h>=zo[p]-.002)|~hs[p]); ob[p[c]]=True; hi=np.zeros(N,bool); hi[p[(h>=zi[p]+W)&(h<zi[p]+3)]]=True; lo=np.zeros(N,bool); lo[p[(h<=zi[p]-W)&(h>zi[p]-6)]]=True
        E.append(dict(i=np.full(N,i),j=j,a=a,b=b,r=r,L=L,zi=zi,zo=zo,ti=ti,to=to,cov=cov|~has,ob=ob,hi=hi,lo=lo))
    E={k:np.concatenate([e[k] if k!="r" else e[k]+10000000*n for n,e in enumerate(E)]) for k in E[0]}
    # 두 바닥이 맞닿은 줄(둘 다 자기 가장자리)은 한 번만
    m=(E["a"]+E["b"])/2; dup=np.zeros(len(m),bool)
    for j in range(5):
        s=np.flatnonzero((E["j"]==j)&(E["i"]>j))
        if len(s) and g.bnd[j] is not None:
            q=g.bnd[j].query(shapely.points(m[s]),predicate="dwithin",distance=.05); dup[s[q[0]]]=True
    E["dup"]=dup; return E
