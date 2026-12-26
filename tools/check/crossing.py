import sys; from objects import *
LX=lib("cross")
def cross(g,lo=.33,hi=1.3,mo=6000000):
    J=g.J; out=np.zeros((mo,7),np.float32); n=LX.cross(g.n,p(g.P),J["W"],J["H"],3,ctypes.c_float(J["x0"]),ctypes.c_float(J["z0"]),ctypes.c_float(J["cell"]),p(g.lay),ctypes.c_float(lo),ctypes.c_float(hi),mo,p(out)); o=out[:n].copy(); return o
if __name__=="__main__":
    s=sys.argv[1]; g=Ob(s); o=cross(g); t=o[:,0].astype(int); c=g.comp[t]; e=o[:,1].astype(np.int64)*100000+o[:,2].astype(np.int64)*2+o[:,3].astype(np.int64)*1; key=c.astype(np.int64)*(10**11)+e; _,ix=np.unique(key,return_index=True); o=o[ix];t=t[ix];c=c[ix]; np.save(f"{D_}/{s}.x.npy",np.c_[o,c]); n=np.bincount(c,minlength=g.nc); r=[]
    for k in np.flatnonzero(n):
        q=o[c==k]; i=int(q[0,0]); r.append(dict(n=int(n[k]),at=[round(float(v),1) for v in np.median(q[:,[4,5,6]],axis=0)],size=[round(float(v),2) for v in g.hi[k]-g.lo[k]],low=round(float(q[:,5].min()),2),high=round(float(q[:,5].max()),2),name=g.name(k),col=g.C[i].tolist(),comp=int(k)))
    r.sort(key=lambda q:-q["n"]); print(s,"모두",len(r),"자리",len(o)); json.dump(r,open(f"{D_}/{s}.cross","w"))
    if len(sys.argv)>2:
     for q in r[:400]: print(q["n"],q["at"],"크기",q["size"],"높이",q["low"],q["high"],q["name"],q["col"])
