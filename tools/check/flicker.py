# 겹친 면: 거의 같은 높이의 두 면이 엎치락뒤치락해서 가까이서 톱니처럼 뚫고 나오거나 번쩍이는 곳을 찾고, 얇은 칠을 들어 올려 고쳐요
#   python3 flicker.py <장면> 30           찾기(큰 순서로 30 곳)
#   python3 flicker.py <장면> 30 fix       $OB/<장면>.lift.json 에 들어 올릴 꼭짓점을 적어요 → node ../mend_glb.mjs 모형.glb 그파일
#   ⚠ 2027-01-01: 들어 올린 칠이 그 위의 차선·속도 표시를 덮은 곳이 있었어요. fix 를 쓴 뒤에는 꼭 tools/map/topmap.mjs 로 앞뒤 그림을 견줘 보고, 줄·글씨가 사라졌으면 쓰지 않아요.
import sys; from objects import *; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from collections import Counter,defaultdict
LK=lib("flick")
def flick(s,dens=11,far=9,g=None,seed=2,near=.03):
    g=g or Ob(s); J=g.J; C=.5; rng=np.random.default_rng(seed); trans=np.array([n[2] or bool(__import__("re").search("inside|under",n[0])) for n in g.names])[g.M]; up=(g.N[:,1]>.8)&(trans==0); ix=np.flatnonzero(up&(g.a>1e-4)); ce=g.T[ix].mean(1); d,_=g.kd.query(ce[:,[0,2]],distance_upper_bound=far+6); r=np.sqrt(((g.T[ix]-ce[:,None])**2).sum(2).max(1)); ix=ix[d<far+np.minimum(r,6)]
    m=g.a[ix]*dens; n=np.floor(m).astype(int)+(rng.random(len(ix))<m%1); I=np.repeat(ix,n); u=rng.random((len(I),2)); f=u.sum(1)>1; u[f]=1-u[f]; T=g.T[I]; P=T[:,0]+u[:,:1]*(T[:,1]-T[:,0])+u[:,1:]*(T[:,2]-T[:,0]); k=g.kd.query(P[:,[0,2]],distance_upper_bound=far)[0]<far; P=P[k]
    x0,z0=P[:,0].min()-1,P[:,2].min()-1; W=int((P[:,0].max()-x0)/C)+2; H=int((P[:,2].max()-z0)/C)+2; c=((P[:,2]-z0)/C).astype(np.int64)*W+((P[:,0]-x0)/C).astype(np.int64); o=np.argsort(c,kind="stable"); S=np.ascontiguousarray(P[o][:,[0,2,1]],np.float32); st=np.searchsorted(c[o],np.arange(W*H+1)).astype(np.int32)
    y1,y2=np.full(len(S),-1e9,np.float32),np.full(len(S),-1e9,np.float32); w1,w2=np.full(len(S),-1,np.int32),np.full(len(S),-1,np.int32); LK.two(g.n,p(g.P),p((~up).astype(np.uint8)),W,H,ctypes.c_float(x0),ctypes.c_float(z0),ctypes.c_float(C),p(st),len(S),p(S),ctypes.c_float(near),ctypes.c_float(near),p(y1),p(w1),p(y2),p(w2))
    ok=(w1>=0)&(w2>=0)&(y1-y2<near); A,B=g.C[w1].astype(int),g.C[w2].astype(int); dd=np.abs(A[:,:3]-B[:,:3]).max(1)+40*(A[:,3]!=B[:,3]); j=np.flatnonzero(ok&(dd>22)&~((A[:,3]==123)&(B[:,3]==123)&(dd<34))&(g.comp[w1]!=g.comp[w2])); a,b=g.comp[w1][j],g.comp[w2][j]; gap=(y1-y2)[j]; flip=np.zeros(len(j),bool)
    if len(j): pr=cKDTree(S[j][:,:2]).query_pairs(.5,output_type="ndarray"); m=(a[pr[:,0]]==b[pr[:,1]])&(b[pr[:,0]]==a[pr[:,1]])&(np.abs(S[j][pr[:,0],2]-S[j][pr[:,1],2])<.3); flip[pr[m].ravel()]=True
    e=flip|(gap<.0012); return g,S[j][e],w1[j][e],w2[j][e],gap[e],flip[e],len(S)
def fix(g,S,w1,w2,gap,flip,lim=.035):
    """두 면 가운데 얇은 칠(작은 조각)을 아래 면보다 1.2 cm 위로. 벽이 이어진 덩어리(기단·연석)는 들지 않아요"""
    flat=np.ones(g.nc,bool); np.logical_and.at(flat,g.comp,g.N[:,1]>.8); lum=g.C[:,:3].astype(int).max(1); cl=np.bincount(g.comp,lum*g.a,g.nc)/np.maximum(g.area,1e-6); up=defaultdict(float); cnt=np.bincount(g.comp,minlength=g.nc); L=Counter(); a,b=g.comp[w1],g.comp[w2]
    for x,y,d,f in zip(a.tolist(),b.tolist(),gap.tolist(),flip.tolist()):
        if not flat[x] and not flat[y]: L["둘 다 덩어리"]+=1; continue
        t=x if not flat[y] else y if not flat[x] else x if g.area[x]<g.area[y] else y          # 더 작은 칠이 위(줄 > 횡단보도 > 색 포장 > 길)
        if g.area[t]>200 or cnt[t]>400: L["넓어서 둔 것"]+=1; continue                                 # 넓은 바닥을 통째로 들면 가장자리에 턱이 생겨요
        L["든 것"]+=1; need=(d if t==y else -d)+.012 if f else .012-(d if t==x else -d); up[t]=max(up[t],min(lim,need))
    out=[]
    for t,h in up.items():
        i=np.flatnonzero(g.comp==t); v=g.T[i].reshape(-1,3); c=np.repeat(g.C[i],3,axis=0); q=np.unique(np.c_[v.round(4),c[:,:3]],axis=0); out+=[[*map(float,r[:3]),round(h,4),*map(int,r[3:6])] for r in q]
    return out,L,len(up)
if __name__=="__main__":
    s=sys.argv[1]; g,S,w1,w2,gap,fl,n=flick(s); print(s,"표본",n,"겹친 자리",len(S),"엎치락",int(fl.sum())); 
    if len(S):
        pr=cKDTree(S[:,:2]).query_pairs(1.1,output_type="ndarray"); m=len(S); k,l=connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),(m,m))); u,c=np.unique(l,return_counts=True); o=np.argsort(-c)
        for q in o[:int(sys.argv[2])]: j=l==u[q]; a=Counter((g.names[g.M[x]][0][:24],*map(int,g.C[x]),g.names[g.M[y]][0][:24],*map(int,g.C[y])) for x,y in zip(w1[j],w2[j])).most_common(1)[0][0]; print(int(c[q]),[round(float(v),1) for v in S[j][:,[0,2,1]].mean(0)],"폭",[round(float(v),1) for v in np.ptp(S[j][:,:2],axis=0)],*a)
    if "fix" in sys.argv: L,c,k=fix(g,S,w1,w2,gap,fl); json.dump(dict(lift=L),open(f"{D_}/{s}.lift.json","w")); print("올릴 칠",k,"꼭짓점",len(L),dict(c))
