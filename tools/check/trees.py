import sys; from lines_check import *; from signs import ext,S as SC,W as TW
def run(s):
    g=Ob(s); J=g.J; T=[]
    for f in (SC[s]+"-movers",SC[s],(TW[s]+"-town") if s in TW else None):
        if not f: continue
        F=(ext(f).get("foliage") or {}).get("trees") or []; T+=[(q[0],q[1],q[2],f) for q in F]
    E=ext(TW[s]+"-town") if s in TW else {}; from shapely.geometry import Polygon,Point; import shapely,shapely.prepared
    pg=lambda P:shapely.prepared.prep(Polygon(P).buffer(0))
    if E.get("hide"):
        dr=pg(E.get("drop") or E["cut"]); kp=[pg(k) for k in E.get("keep") or []]; to=[pg(k) for k in E.get("treeOff") or []]; it=lambda x,z:dr.contains(Point(x,z)) and not any(k.contains(Point(x,z)) for k in kp)
        T=[q for q in T if q[3].endswith("-town") or not (it(q[0],q[2]) or any(k.contains(Point(q[0],q[2])) for k in to))]
    if not T: print(s,"나무 없음"); return
    X=np.array([[a,c,b] for a,b,c,_ in T],float); d,_=g.kd.query(X[:,:2]); ix=np.flatnonzero(d<15); W,H,C=J["W"],J["H"],J["cell"]; off=[(0,0)]+[(1.1*np.cos(a),1.1*np.sin(a)) for a in np.linspace(0,2*np.pi,8,endpoint=False)]; P=np.array([[X[i,0]+u,X[i,1]+v,X[i,2]] for i in ix for u,v in off],np.float32)
    i=np.clip(((P[:,0]-J["x0"])/C).astype(int),0,W-1); j=np.clip(((P[:,1]-J["z0"])/C).astype(int),0,H-1); c=j*W+i; o=np.argsort(c,kind="stable"); Sx=np.ascontiguousarray(P[o],np.float32); st=np.searchsorted(c[o],np.arange(W*H+1)).astype(np.int32); big=np.maximum(g.hi[:,0]-g.lo[:,0],g.hi[:,2]-g.lo[:,2])[g.comp]; skip=((big<1.4)|(np.abs(g.N[:,1])<.5)).astype(np.uint8); top=np.full(len(Sx),-1e9,np.float32); who=np.full(len(Sx),-1,np.int32); LF.feet(g.n,p(g.P),p(skip),W,H,ctypes.c_float(J["x0"]),ctypes.c_float(J["z0"]),ctypes.c_float(C),p(st),len(Sx),p(Sx),ctypes.c_float(.6),ctypes.c_float(1.5),p(top),p(who)); w=np.empty(len(Sx),np.int32); w[o]=who; t_=np.empty(len(Sx)); t_[o]=top; k=cls(g,w).reshape(-1,9); y=t_.reshape(-1,9)
    asp=((k==1).sum(1)>=8); base=X[ix,2]; dy=base-y[:,0]; fl=np.flatnonzero((dy>.25)&(y[:,0]>-1e8)); print(s,"나무",len(ix),"찻길 위",int(asp.sum()),[X[ix[q]].round(1).tolist() for q in np.flatnonzero(asp)[:5]],"밑동이 뜬 것",len(fl),[(X[ix[q]].round(1).tolist(),round(float(dy[q]),2)) for q in fl[:4]])
    from collections import defaultdict
    R=defaultdict(dict)
    for q in np.flatnonzero(asp): x,z,_=X[ix[q]]; R[T[ix[q]][3]][(x,z)]=None
    for q in np.flatnonzero((dy>-.3)&(y[:,0]>-1e8)&~asp):
        lo=y[q][y[q]>-1e8]; x,z,b=X[ix[q]]; ny_=float(min(y[q,0],np.median(lo))) ; 
        if b-ny_>.07 and b-ny_<1.6: R[T[ix[q]][3]][(x,z)]=round(ny_-.04,3)
    return R
if __name__=="__main__":
    from collections import defaultdict
    A=defaultdict(dict)
    for s in sys.argv[1:]:
        for f,v in (run(s) or {}).items(): A[f].update(v)
    for f,v in A.items(): json.dump({"treeset":[[x,z,y] for (x,z),y in v.items()]},open(f"{D_}/{f}.tree.json","w")); print(f,len(v),"없앨",sum(y is None for y in v.values()))
