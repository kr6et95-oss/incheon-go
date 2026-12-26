"""걸어보기 장면 검사(물건 편): 뜬 것 · 몸이 뚫고 지나가는 것 · 발이 묻히거나 뜨는 자리 · 잘못 놓인 경계석 · 묻힌 길바닥 표시 · 뜬 나무 (2026-12-26)
쓰는 차례 (OB=자료를 둘 곳, 기본 /tmp/ob):
  1) node dump_all.mjs <장면> $OB               게임을 띄워 걷는 자리 45 m 안의 세모와 걷는 칸을 꺼내요
  2) python3 floating.py <장면> 40              공중에 뜬 물건
     python3 crossing.py <장면> list            몸이 뚫고 지나가는 물건 → python3 walls.py <장면> 이 막을 줄로 바꾸고 put_walls.py 가 assets/walk/edges/<장면>.json 의 w 에 적어요
     python3 feet.py <장면>                     발이 묻히거나 뜨는 비율
     python3 lines_check.py t|w <장면>          양쪽 바닥과 맞지 않는 경계 줄(w: 고쳐 써요) · kerb_clean.py t|w 벽을 타고 오르는 토막
     python3 marks.py <장면> · trees.py <장면>   바닥에 묻힌 줄 · 밑동이 뜬 나무(→ ../mend_glb.mjs 의 lift · treeset)
  3) 고칠 것을 적어 node ../mend_glb.mjs 모형.glb 고칠것.json
"""
import sys,json,base64,ctypes,numpy as np,time; from collections import Counter
import os,subprocess,tempfile
HERE=os.path.dirname(os.path.abspath(__file__)); TOOLS=os.path.dirname(HERE); EDGES=os.path.join(os.path.dirname(TOOLS),'assets/walk/edges/')
def lib(n):
    so=os.path.join(tempfile.gettempdir(),f'incheon-check-{n}.so'); c=os.path.join(HERE,n+'.c')
    if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime(c): subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC',c,'-o',so,'-lm'],check=True)
    return ctypes.CDLL(so)
L=lib("obj"); p=lambda a:a.ctypes.data_as(ctypes.c_void_p); D_=os.environ.get("OB","/tmp/ob")
class Ob:
    def __init__(g,s):
        g.s=s; J=g.J=json.load(open(f"{D_}/{s}.json")); g.P=np.fromfile(f"{D_}/{s}.pos",np.float32); g.n=len(g.P)//9; g.T=g.P.reshape(-1,3,3); g.C=np.fromfile(f"{D_}/{s}.col",np.uint8).reshape(-1,4); g.M=np.fromfile(f"{D_}/{s}.mid",np.uint16); g.names=J["names"]
        R=np.frombuffer(base64.b64decode(J["reach"]),np.int16).reshape(-1,3); g.R=np.c_[J["x0"]+(R[:,0]+.5)*J["cell"],R[:,2]/100,J["z0"]+(R[:,1]+.5)*J["cell"]]
        g.lay=np.full((J["W"]*J["H"],3),-32768,np.int16); q=R[:,1].astype(np.int64)*J["W"]+R[:,0]; 
        for k in range(3): m=g.lay[q,k]==-32768; u,i=np.unique(q[m],return_index=True); sel=np.flatnonzero(m)[i]; g.lay[u,k]=R[sel,2]; keep=np.ones(len(q),bool); keep[sel]=False; q=q[keep]; R=R[keep]
        g.comp=np.zeros(g.n,np.int32); g.nc=L.comps(g.n,p(g.P),ctypes.c_float(.002),p(g.comp))
        lo=g.T.min(1);hi=g.T.max(1); g.lo=np.full((g.nc,3),1e9,np.float32);g.hi=np.full((g.nc,3),-1e9,np.float32); np.minimum.at(g.lo,g.comp,lo);np.maximum.at(g.hi,g.comp,hi)
        n=np.cross(g.T[:,1]-g.T[:,0],g.T[:,2]-g.T[:,0]); g.a=np.linalg.norm(n,axis=1)/2; g.N=n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None]; g.area=np.bincount(g.comp,g.a,g.nc)
        from scipy.spatial import cKDTree; g.kd=cKDTree(g.R[:,[0,2]])
    def ground(g,x,z,y=None):
        """가장 가까운 걷는 칸의 높이와 거리(높이가 여럿이면 y 에 가까운 쪽)"""
        d,i=g.kd.query(np.c_[x,z],k=6); h=g.R[i,1]; 
        if y is not None: w=np.where(d<d[:,:1]+.8,np.abs(h-np.asarray(y)[:,None]),1e9); j=w.argmin(1)
        else: j=np.zeros(len(d),int)
        r=np.arange(len(d)); return h[r,j],d[r,0]
    def name(g,c): i=np.flatnonzero(g.comp==c)[:1]; return g.names[g.M[i[0]]][0][:34]
def floating(g,tol=.08):
    dia=np.linalg.norm(g.hi-g.lo,axis=1); small=((dia<45)&(g.area<400)).astype(np.uint8); grp=np.zeros(g.nc,np.int32); L.touch(g.n,p(g.P),p(g.comp),g.nc,p(small),ctypes.c_float(tol),p(grp)); g.grp=grp
    # 뚜껑·바닥 면을 뺀 상자 속에 들어간 기둥처럼, 작은 것끼리 테두리 상자가 겹치면 붙은 것으로
    par=np.arange(g.nc); par[:]=grp
    def f_(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    sm=np.flatnonzero(dia<4.5); ct=(g.lo[sm]+g.hi[sm])/2; hf=(g.hi[sm]-g.lo[sm])/2+.012
    from scipy.spatial import cKDTree
    fl0=~np.isin(grp,np.unique(grp[small==0])); fs=np.flatnonzero(fl0[sm]); kd=cKDTree(ct[:,[0,2]]); 
    for i,nb in zip(fs,kd.query_ball_point(ct[fs][:,[0,2]],4.6)):
        nb=np.asarray(nb); k=nb[(np.abs(ct[nb]-ct[i])<hf[nb]+hf[i]).all(1)]
        for j in k:
            x,y=f_(sm[i]),f_(sm[j])
            if x!=y: par[max(x,y)]=min(x,y)
    grp=np.array([f_(c) for c in range(g.nc)],np.int32); g.grp=grp
    anch=np.zeros(g.nc,bool); np.logical_or.at(anch,grp,small==0); fl=~anch[grp]; u,inv=np.unique(grp[fl],return_inverse=True); idx=np.flatnonzero(fl); out=[]
    lo=np.full((len(u),3),1e9);hi=-lo; np.minimum.at(lo,inv,g.lo[idx]); np.maximum.at(hi,inv,g.hi[idx]); ar=np.bincount(inv,g.area[idx],len(u)); c=(lo+hi)/2; gy,d=g.ground(c[:,0],c[:,2],lo[:,1])
    for k in range(len(u)): out.append(dict(at=c[k].round(1).tolist(),low=round(float(lo[k,1]-gy[k]),2),size=(hi[k]-lo[k]).round(2).tolist(),area=round(float(ar[k]),2),d=round(float(d[k]),1),comp=int(idx[inv==k][0]),n=int((inv==k).sum())))
    return out
def through(g,lo=.4,hi=1.35,r=.16):
    hit=np.zeros(g.n,np.int32); mo=3000000; out=np.zeros((mo,4),np.float32); J=g.J; n=L.thru(g.n,p(g.P),J["W"],J["H"],3,ctypes.c_float(J["x0"]),ctypes.c_float(J["z0"]),ctypes.c_float(J["cell"]),p(g.lay),ctypes.c_float(r),ctypes.c_float(lo),ctypes.c_float(hi),p(hit),mo,p(out)); return hit,out[:n]
if __name__=="__main__":
    for s in sys.argv[1:]:
        t=time.time(); g=Ob(s); print(s,"세모",g.n,"조각",g.nc,round(time.time()-t,1)); f=floating(g); print("  뜬 묶음",len(f),round(time.time()-t,1)); f=[q for q in f if q["d"]<30 and max(q["size"])>.12 and q["low"]>-3]
        K=Counter((g.name(q["comp"]),tuple(np.round(q["size"],1).tolist())) for q in f); print("  가까운 것",len(f)); print("   ",*[f"{v}×{k}" for k,v in K.most_common(14)],sep="\n    ")
        hit,o=through(g); cc=np.bincount(g.comp,hit,g.nc); b=np.flatnonzero(cc>0); print("  뚫리는 조각",len(b),"칸",int(cc.sum()),round(time.time()-t,1))
        K=Counter((g.name(c),tuple((g.hi[c]-g.lo[c]).round(1).tolist())) for c in b); print("   ",*[f"{v}×{k}" for k,v in K.most_common(14)],sep="\n    ")
