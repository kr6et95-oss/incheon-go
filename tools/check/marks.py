import sys; from feet import *
# 길바닥 표시(노란 줄·흰 줄)가 바닥 밑에 묻혀 끊겨 보이는 자리
def marks(s,out=None):
    g=Ob(s); J=g.J; W,H,C=J["W"],J["H"],J["cell"]; c=g.C.astype(int); r,gg,b,t=c.T; sz=g.hi-g.lo; big=np.maximum(sz[:,0],sz[:,2])[g.comp]; ny=np.abs(g.N[:,1]); yel=(r>140)&(gg>75)&(gg<.85*r)&(b<.35*gg); wh=(np.minimum(np.minimum(r,gg),b)>185); flat=ny>.86
    lw=2*g.a/np.maximum(np.linalg.norm(g.T-np.roll(g.T,1,1),axis=2).max(1),1e-3); M=flat&(yel|wh)&(lw<.75)&(sz[g.comp,1]<4)&(np.minimum(sz[:,0],sz[:,2])[g.comp]>.05); rng=np.random.default_rng(3); ix=np.flatnonzero(M); n=np.minimum(40,np.maximum(3,(g.a[ix]*18).astype(int))); I=np.repeat(ix,n); u=rng.random((len(I),2)); f=u.sum(1)>1; u[f]=1-u[f]; P=g.T[I,0]+(g.T[I,1]-g.T[I,0])*u[:,:1]+(g.T[I,2]-g.T[I,0])*u[:,1:]
    i=np.floor((P[:,0]-J["x0"])/C).astype(int); j=np.floor((P[:,2]-J["z0"])/C).astype(int); ok=(i>=0)&(j>=0)&(i<W)&(j<H); I,P,i,j=I[ok],P[ok],i[ok],j[ok]; k=j*W+i; o=np.argsort(k,kind="stable"); I,P,k=I[o],P[o],k[o]; S=np.ascontiguousarray(P[:,[0,2,1]],np.float32); st=np.searchsorted(k,np.arange(W*H+1)).astype(np.int32)
    top=np.full(len(S),-1e9,np.float32); who=np.full(len(S),-1,np.int32); trans=np.array([n_[2] for n_ in g.names])[g.M]; skip=(M|(trans>0)|(ny<.8)|(big<1.2)).astype(np.uint8)
    LF.feet(g.n,p(g.P),p(skip),W,H,ctypes.c_float(J["x0"]),ctypes.c_float(J["z0"]),ctypes.c_float(C),p(st),len(S),p(S),ctypes.c_float(.16),ctypes.c_float(.3),p(top),p(who)); d=top-S[:,2]; hid=(who>=0)&(d>.0005); base=(who>=0)&(d>-.06)
    d0,_=g.kd.query(S[:,:2]); near=d0<12; ht=np.bincount(I[hid&near],minlength=g.n); al=np.bincount(I[base&near],minlength=g.n); bad=np.flatnonzero(ht>0); K=Counter(); ex={}
    for q in bad: key=(g.names[g.M[q]][0][:22],"노랑" if yel[q] else "흰"); K[key]+=float(g.a[q]*ht[q]/max(al[q],1)); ex.setdefault(key,g.T[q].mean(0).round(1).tolist())
    print(s,"표시 세모",len(ix),"묻힌 넓이",round(sum(K.values()),1),"m²",[(k_,round(v,1),ex[k_]) for k_,v in K.most_common(5)]); return g,I,S,d,hid&near,who
if __name__=="__main__":
    for s in sys.argv[1:]: marks(s)
