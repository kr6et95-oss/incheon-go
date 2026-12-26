# 몸이 뚫고 지나가던 자리 → 막을 칸 → 이어진 줄(센티미터 정수)로
import sys; from objects import *
G_TAG={96,97,98,99,100,101,102,103,104,105,106,107,108,109,123,121}
def walls(s,g=None,info=False):
    g=g or Ob(s); J=g.J; q=np.load(f"{D_}/{s}.x.npy"); t=q[:,0].astype(int); c=q[:,7].astype(int); C=g.C[t].astype(int); r_,g_,b_,tag=C.T; big=np.maximum(g.hi[c,0]-g.lo[c,0],g.hi[c,2]-g.lo[c,2])
    plant=((tag==123)&(big<8))|((tag==255)&(g_>=.92*r_)&(b_<.62*g_)&(g_>12)&~((big>.9)&((g.hi[c,1]-g.lo[c,1])>.45)&(big<30)))
    land=np.isin(tag,list(G_TAG))&(big>2.2)|(big>60); ny=np.abs(g.N[t,1]); y=q[:,5]
    soft=np.array([bool(__import__("re").search("central-park-detail",n[0])) for n in g.names])[g.M[t]]   # 컴퓨터에서만 불러오는 덤불·바위: 폰에서 안 보이는 벽이 되지 않게 막지 않아요
    ok=~plant&~soft&(~land|((y>.55)&(ny<.8)))
    q=q[ok]; t=t[ok]; c=c[ok]; i=np.floor((q[:,4]-J["x0"])/J["cell"]).astype(int); j=np.floor((q[:,6]-J["z0"])/J["cell"]).astype(int)
    # 그 칸에서 걷는 높이
    a=q[:,1].astype(int); b=q[:,2].astype(int); L=g.lay[b*J["W"]+a]/100.; A=np.full(len(q),np.nan)
    d=q[:,3]; tri=g.T[t]; ym=tri[:,:,1].mean(1)-q[:,5]; L=np.where(L<-300,np.nan,L); k=np.nanargmin(np.abs(L-ym[:,None]),1); A=L[np.arange(len(q)),k]
    up=((L>A[:,None]+.02)&(L<=A[:,None]+.45)).any(1); keep=~up; i,j,A=i[keep],j[keep],A[keep]   # 바로 위에 디딜 층이 또 있으면(다리 널 밑의 바닥판) 그 위로 걸으니 셈하지 않아요
    cells={}
    for I,Jj,h in zip(i.tolist(),j.tolist(),A.tolist()): v=cells.setdefault((I,Jj),[h,h]); v[0]=min(v[0],h); v[1]=max(v[1],h)
    left=set(cells); out=[]
    def run(I,Jj,di,dj):
        n=0; h=cells[I,Jj]
        while (I+di*(n+1),Jj+dj*(n+1)) in left and abs(cells[I+di*(n+1),Jj+dj*(n+1)][0]-h[0])<.5 and abs(cells[I+di*(n+1),Jj+dj*(n+1)][1]-h[1])<.5: n+=1
        return n
    for I,Jj in sorted(cells):
        if (I,Jj) not in left: continue
        a,b=run(I,Jj,1,0),run(I,Jj,0,1); di,dj,n=(1,0,a) if a>=b else (0,1,b); hh=[cells[I+di*k,Jj+dj*k] for k in range(n+1)]; [left.discard((I+di*k,Jj+dj*k)) for k in range(n+1)]
        cx=lambda u:round((J["x0"]+(u+.5)*J["cell"])*100); cz=lambda v:round((J["z0"]+(v+.5)*J["cell"])*100); out.append([cx(I),cz(Jj),cx(I+di*n),cz(Jj+dj*n),round(min(v[0] for v in hh)*100)-30,round(max(v[1] for v in hh)*100)+170])
    return out,len(cells),(int(plant.sum()),int((land&~ok).sum()))
if __name__=="__main__":
    for s in sys.argv[1:]: o,n,p_=walls(s); json.dump(o,open(f"{D_}/{s}.walls","w"),separators=(",",":")); print(s,"칸",n,"줄",len(o),"뺀 식물·땅",p_,os.path.getsize(f"{D_}/{s}.walls")//1024 ,"KB")
