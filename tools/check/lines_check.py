import sys; from feet import *; from edge_file import *
# 줄 양쪽이 정말 그 바닥인지: 잔디 줄(1·4)인데 양쪽 다 잔디가 아니면 그 토막을 빼요. 아스팔트 줄(0)인데 양쪽 다 아스팔트이거나 양쪽 다 아니면 빼요
def cls(g,who):
    c=g.C[np.maximum(who,0)].astype(int); r,gg,b,t=c.T; o=np.full(len(who),9); gr=(t==123)|((t==255)&(gg>=.98*r)&(b<.62*gg)&(gg>12)); mx=np.maximum(np.maximum(r,gg),b); mn=np.minimum(np.minimum(r,gg),b); asp=(t==98)|(t==99)|((t==255)&(mx<75)&(mx-mn<.30*mx)); o[gr]=0; o[asp&~gr]=1; o[who<0]=-1; return o
def check(s,g=None,write=False,step=.5,off=.24):
    g=g or Ob(s); J=g.J; W,H,C=J["W"],J["H"],J["cell"]; JJ,L=lines(s); P=[]; I=[]
    for i,(k,a,_) in enumerate(L):
        if k[0] not in (0,1): continue   # 4·5 는 섞여 번지는 띠(높이 자료 b 와 짝이 맞아야 해서 건드리지 않아요)
        for e in range(len(a)-1):
            u,v=a[e],a[e+1]; d=v[:2]-u[:2]; l=np.hypot(*d)
            if l<1e-3: continue
            n=max(1,int(l/step)); q=(np.arange(n)+.5)/n; nn=np.array([-d[1],d[0]])/l
            for z in q: m=u+(v-u)*z; P+= [[m[0]+nn[0]*off,m[1]+nn[1]*off,max(m[2],m[3])],[m[0]-nn[0]*off,m[1]-nn[1]*off,max(m[2],m[3])]]; I.append((i,e,z))
    P=np.array(P,np.float32); I=np.array(I); i=np.floor((P[:,0]-J["x0"])/C).astype(int); j=np.floor((P[:,1]-J["z0"])/C).astype(int); i=np.clip(i,0,W-1); j=np.clip(j,0,H-1); c=j*W+i; o=np.argsort(c,kind="stable"); S=np.ascontiguousarray(P[o],np.float32); st=np.searchsorted(c[o],np.arange(W*H+1)).astype(np.int32); big=np.maximum(g.hi[:,0]-g.lo[:,0],g.hi[:,2]-g.lo[:,2])[g.comp]; tr=np.array([n[2] for n in g.names])[g.M]; skip=((big<1.0)|(np.abs(g.N[:,1])<.35)|(tr>0)|(np.isin(g.C[:,3],[116]))).astype(np.uint8)
    top=np.full(len(S),-1e9,np.float32); who=np.full(len(S),-1,np.int32); LF.feet(g.n,p(g.P),p(skip),W,H,ctypes.c_float(J["x0"]),ctypes.c_float(J["z0"]),ctypes.c_float(C),p(st),len(S),p(S),ctypes.c_float(.3),ctypes.c_float(.5),p(top),p(who)); w=np.empty(len(S),np.int32); w[o]=who; hh=np.empty(len(S),np.float32); hh[o]=top; hh=hh.reshape(-1,2); k=cls(g,w).reshape(-1,2); cc=g.C[np.maximum(w,0)].astype(int).reshape(-1,2,4); same=(cc[:,0,3]==cc[:,1,3])&(np.abs(cc[:,0,:3]-cc[:,1,:3]).max(1)<14)&(np.abs(hh[:,0]-hh[:,1])<.05)
    kd_,_=g.kd.query(P[::2,:2]); kind=np.array([L[int(q)][0][0] for q in I[:,0]]); bad=np.zeros(len(I),bool); known=(k>=0).all(1); gs=(k==0); m=np.isin(kind,(1,4)); bad[m&known&~gs.any(1)&same]=1; # 서로 다른 두 바닥(보도와 차도 등)의 경계면 맞는 줄
    bad[(kind==4)&known&gs.all(1)]=1
    # 2 m 넘게 이어질 때만 잘못으로 봐요(풀포기나 돌 하나가 끼어든 한두 점에 멀쩡한 줄이 토막 나지 않게)
    q=0
    while q<len(bad):
        if not bad[q]: q+=1; continue
        e=q
        while e+1<len(bad) and I[e+1,0]==I[q,0] and (bad[e+1] or (e+2<len(bad) and bad[e+2] and I[e+2,0]==I[q,0])): e+=1
        if (e-q+1)*step<2.: bad[q:e+1]=0
        else: bad[q:e+1]=1
        q=e+1
    print(s,"표본",len(I),"잘못 놓인 잔디 줄(1)",round(float((bad&(kind==1)).sum()*step)),"m · 풀 가장자리(4)",round(float((bad&(kind==4)).sum()*step)),"m, 걷는 자리 6 m 안",round(float((bad&(kd_<6)).sum()*step)),"m"); ex=P[::2][bad&(kd_<4)][:,:2]; print("   예",ex[::max(1,len(ex)//5)][:5].round(1).tolist())
    if not write: return
    by={}
    for (i_,e,z),b in zip(I.tolist(),bad.tolist()): by.setdefault((int(i_),int(e)),[]).append((z,b))
    out=[]
    for i,(kk,a,raw) in enumerate(L):
        if not any(b for e in range(len(a)-1) for _,b in by.get((i,e),[])): out.append((kk,a,raw)); continue
        runs=[]; cur=[a[0]]
        for e in range(len(a)-1):
            Q=by.get((i,e),[]); n=len(Q); u,v=a[e],a[e+1]
            for q,(z,b) in enumerate(Q):
                z0,z1=q/n,(q+1)/n
                if b:
                    if len(cur)>=1: cur.append(u+(v-u)*z0); runs.append(cur); cur=[]
                    cur=[u+(v-u)*z1]
            cur.append(v)
        runs.append(cur)
        for r in runs:
            r=np.array(r); keep=[0]+[q for q in range(1,len(r)) if np.hypot(*(r[q,:2]-r[q-1,:2]))>1e-3]; r=r[keep]
            if len(r)<2 or np.hypot(*np.diff(r[:,:2],axis=0).T).sum()<1.0: continue
            I_=np.round(r/[.01,.01,.002,.002]).astype(int); D=np.vstack([I_[:1],np.diff(I_,axis=0)]); out.append(([kk[0],kk[1],kk[2],0,*kk[4:]],r,D.reshape(-1).tolist()))
    save(s,JJ,out)
if __name__=="__main__":
    for s in sys.argv[2:]: check(s,write=sys.argv[1]=="w")
