from edge_file import *
# 벽·기단을 타고 오르던 경계석 토막: 짧은 거리에서 높이가 확 바뀌는 자리에서 줄을 끊어요
def clean(s,write=False):
    J,L=lines(s); out=[]; cut=0; ln=0; ex=[]
    for k,a,raw in L:
        d=np.diff(a,axis=0); h=np.hypot(d[:,0],d[:,1]); dy=np.maximum(np.abs(d[:,2]),np.abs(d[:,3])); bad=(dy>.10)&(dy>.50*h)
        if k[0]==4 or not bad.any(): out.append((k,a,raw)); continue
        ex+= [a[i][:2].round(1).tolist() for i in np.flatnonzero(bad)[:3]]; cut+=int(bad.sum()); i0=0; n=len(a); cuts=[-1]+np.flatnonzero(bad).tolist()+[n-1]
        for u,v in zip(cuts[:-1],cuts[1:]):
            q=a[u+1:v+1]
            if len(q)<2 or np.hypot(*np.diff(q[:,:2],axis=0).T).sum()<.8: ln+=1; continue
            I=np.round(q/[.01,.01,.002,.002]).astype(int); D=np.vstack([I[:1],np.diff(I,axis=0)]); out.append(([k[0],k[1],k[2],0,*k[4:]],q,D.reshape(-1).tolist()))
    if write and cut: save(s,J,out)
    print(s,"끊은 토막",cut,"버린 부스러기",ln,"예",ex[:6]); return ex
if __name__=="__main__":
    for s in sys.argv[2:]: clean(s,sys.argv[1]=="w")
