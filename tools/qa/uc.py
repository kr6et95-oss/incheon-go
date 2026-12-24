"""uc.py 장소 … : under.mjs 가 모은 칸 가운데 '땅 겉면 바로 밑'(밑면이 없는 얇은 면 아래)을 걷는 자리를 뭉치로"""
import sys,json,numpy as np; sys.path.insert(0,'/home/claude/incheon-go/tools')
from glbread import read_triangles
from scipy.spatial import cKDTree
import shapely
from shapely import STRtree
for s in sys.argv[1:]:
    D=json.load(open(f'/home/claude/qa/{s}.under.json')); P=np.array(D['P'],float)
    if not len(P): print(s,'none'); continue
    TT=[]; NN=[]; AL=[]
    for f in sorted(set(D['urls'])):
        if 'movers' in f or 'far' in f: continue
        R=read_triangles('/home/claude/incheon-go/assets/walk/'+f); T=R[0]; nm=np.array([f[:6]+':'+str(q) for q in R[4]])[np.asarray(R[3])]; al=np.asarray(R[1])[:,0,3]; b=(T[:,:,0].max(1)>P[:,0].min()-1)&(T[:,:,0].min(1)<P[:,0].max()+1)&(T[:,:,2].max(1)>P[:,1].min()-1)&(T[:,:,2].min(1)<P[:,1].max()+1); TT.append(T[b]); NN.append(nm[b]); AL.append(al[b])
    T=np.concatenate(TT); NM=np.concatenate(NN); ALP=np.concatenate(AL); n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); a=np.linalg.norm(n,axis=1); ok=np.abs(n[:,1])>.05*a+1e-9; T=T[ok]; NM=NM[ok]; ALP=ALP[ok]; n=(n/a[:,None])[ok]; tr=STRtree(shapely.polygons(T[:,:,[0,2]]))
    pi,ti=tr.query(shapely.points(P[:,0],P[:,1]),predicate='intersects'); t=T[ti]; A=t[:,0]; nn=n[ti]; y=A[:,1]-(nn[:,0]*(P[pi,0]-A[:,0])+nn[:,2]*(P[pi,1]-A[:,2]))/nn[:,1]
    up=y>P[pi,2]+.55; best=np.full(len(P),np.inf); wh=np.full(len(P),-1); dirn=np.zeros(len(P)); 
    o=np.argsort(-y[up]); 
    for k in o: best[pi[up][k]]=y[up][k]; dirn[pi[up][k]]=nn[up][k,1]; wh[pi[up][k]]=ti[up][k]
    # 같은 높이(2 cm)에 뒷면도 있으면 두 겹(괜찮음)
    dn=np.zeros(len(P),bool); m=(nn[:,1]<-.05)&(y<best[pi]+.45)&(y>P[pi,2]+.55); dn[pi[m]]=True
    solid=np.array([('solid' in NM[k] and ALP[k]!=123) if k>=0 else True for k in wh]); bad=(dirn>.05)&~dn&(best-P[:,2]<40)&~solid; W_=wh[bad]; Q=P[bad]; g=best[bad]-Q[:,2]
    print(s,'under',len(P),'bad',len(Q)); 
    if not len(Q): continue
    from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
    pr=cKDTree(Q).query_pairs(1.0,output_type='ndarray'); C=connected_components(coo_matrix((np.ones(len(pr)),(pr[:,0],pr[:,1])),shape=(len(Q),)*2))[1]
    u,c=np.unique(C,return_counts=True)
    for k in u[np.argsort(-c)][:14]: q=Q[C==k]; w=g[C==k]; i=len(q)//2; print('  n',len(q),'at',q[i].round(1).tolist(),'x',q[:,0].min().round(),q[:,0].max().round(),'z',q[:,1].min().round(),q[:,1].max().round(),'gap',w.min().round(1),w.max().round(1),*[f'{a_}x{c_}' for a_,c_ in zip(*(lambda u_,c_:(u_[np.argsort(-c_)][:2],np.sort(c_)[::-1][:2]))(*np.unique([NM[e][:34]+'/'+str(ALP[e]) for e in W_[C==k]],return_counts=True)))])
