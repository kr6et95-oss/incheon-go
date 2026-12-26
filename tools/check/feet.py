import sys; from objects import *
LF=lib("feet")
def feet(s,K=2,seed=1,g=None):
    g=g or Ob(s); J=g.J; W,H,C=J["W"],J["H"],J["cell"]; R=np.frombuffer(base64.b64decode(J["reach"]),np.int16).reshape(-1,3).astype(np.int64); L_=g.lay[R[:,1]*W+R[:,0]].astype(int); R=R[~((L_>R[:,2:3])&(L_<=R[:,2:3]+44)).any(1)]; rng=np.random.default_rng(seed); idx=np.repeat(np.arange(len(R)),K); off=rng.random((len(idx),2)); off[::K]=.5
    c=R[idx,1]*W+R[idx,0]; o=np.argsort(c,kind="stable"); idx=idx[o]; off=off[o]; c=c[o]; S=np.c_[J["x0"]+(R[idx,0]+off[:,0])*C,J["z0"]+(R[idx,1]+off[:,1])*C,R[idx,2]/100].astype(np.float32); st=np.searchsorted(c,np.arange(W*H+1)).astype(np.int32)
    col=g.C.astype(int); r_,g_,b_,tag=col.T; big=np.maximum(g.hi[g.comp,0]-g.lo[g.comp,0],g.hi[g.comp,2]-g.lo[g.comp,2]); trans=np.array([n[2] for n in g.names])[g.M]; skip=(((tag==255)&(g_>=.92*r_)&(b_<.62*g_)&(g_>12)&(big<8))|((tag==123)&(big<3))|(trans>0)|(big<.5)).astype(np.uint8)
    top=np.full(len(S),-1e9,np.float32); who=np.full(len(S),-1,np.int32); LF.feet(g.n,p(g.P),p(skip),W,H,ctypes.c_float(J["x0"]),ctypes.c_float(J["z0"]),ctypes.c_float(C),p(st),len(S),p(S),ctypes.c_float(.5),ctypes.c_float(1.2),p(top),p(who))
    # 이웃 칸 높이를 섞은 값
    lay=g.lay.reshape(H,W,3)/100.; lay=np.where(lay<-300,np.nan,lay); u=(S[:,0]-J["x0"])/C-.5; v=(S[:,1]-J["z0"])/C-.5; i=np.floor(u).astype(int); j=np.floor(v).astype(int); fu=u-i; fv=v-j; h=S[:,2]; acc=np.zeros(len(S)); wt=np.zeros(len(S))
    for a in (0,1):
        for b in (0,1):
            I=np.clip(i+a,0,W-1); Jj=np.clip(j+b,0,H-1); L=lay[Jj,I]; d=np.abs(L-h[:,None]); d=np.where(np.isnan(d),9,d); k=d.argmin(1); y=L[np.arange(len(S)),k]; ok=d.min(1)<=.45; w=(fu if a else 1-fu)*(fv if b else 1-fv); acc+=np.where(ok,np.nan_to_num(y)*w,0); wt+=np.where(ok,w,0)
    bil=np.where(wt>.2,acc/np.maximum(wt,1e-6),h); return g,S,top,who,bil,off
if __name__=="__main__":
    for s in sys.argv[1:]:
        g,S,top,who,bil,off=feet(s); m=who>=0; e0=(top-S[:,2])[m]; e1=(top-bil)[m]; f=lambda e:[round(float(np.mean(e>v)*100),1) for v in (.06,.12,.25)]+[round(float(np.mean(e<-v)*100),1) for v in (.06,.12,.25)]
        print(s,"표본",len(S),"표면 없음 %.1f%%"%(100-100*m.mean()),"지금: 파묻힘>6·12·25cm / 뜸",f(e0),"섞으면",f(e1),"가운데점만",f((top-S[:,2])[m&(off[:,0]==.5)]))
