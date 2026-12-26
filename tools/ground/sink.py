"""옛 장면 바닥과 새 동네 바닥이 거의 같은 높이로 겹친 자리: 장면 울타리(keep) 안에서는 동네 쪽을, 밖에서는 옛 장면 쪽을 내려앉혀요 → ../sink_ground.mjs"""
import sys; from ground import *; from shapely.geometry import Polygon
sys.path.insert(0,os.path.join(ROOT,"tools")); import glbread
from shapely.geometry import Polygon,Point
TOWN=dict(zip("dapdong goryeogung incheon-dohobu camp-market sorae-port central-park jeondeungsa gwangseongbo munhaksan ara-waterway incheon-lock wolmi-observatory wolmi-theme-park wolmi-sea-train paeru".split(),"dapdong ganghwa dohobu camp sorae songdo jeondeung gwangseong munhak ara wolmi wolmi wolmi wolmi paeru".split()))
def extras(s):
    js,_=glbread.read_glb(f"{ROOT}/assets/walk/{TOWN[s]}-town.glb"); return js["scenes"][js.get("scene",0)].get("extras",{})
def side(T,k,n,lose,win,zone,near=.07,deep=.09,over=9.):
    """lose 세모의 꼭짓점 가운데 zone 안에서 win 바닥과 near 안으로 겹친 것 → win 보다 deep 아래로"""
    w=win&(k!=O); poly=shapely.polygons(T[w][:,:,[0,2]]); u=mk(poly); V=np.unique(np.round(T[lose].reshape(-1,3),4),axis=0)
    core=pieces(shapely.buffer(shapely.intersection(shapely.make_valid(u),zone,grid_size=.001) if zone is not None else u,-.1)); 
    if not len(core): return []
    inn=np.unique(STRtree(core).query(shapely.points(V[:,[0,2]]),predicate="intersects")[0]); V=V[inn]; p,t=STRtree(poly).query(shapely.points(V[:,[0,2]]),predicate="intersects"); i=np.flatnonzero(w)[t]
    N=n[i]; h=T[i][:,0,1]-(N[:,0]*(V[p,0]-T[i][:,0,0])+N[:,2]*(V[p,2]-T[i][:,0,2]))/N[:,1]; ok=(np.abs(V[p,1]-h)<near)&(V[p,1]-h<over); new={}
    for a,b in zip(p[ok],h[ok]): new[a]=min(new.get(a,1e9),b-deep)
    return [[*map(float,V[a]),float(y)] for a,y in new.items() if y<V[a,1]]
def sinks(s):
    T,col,F,n,ar,k=ground(s); X=extras(s); K=shapely.unary_union([Polygon(q).buffer(0) for q in X.get("keep",[])]) if X.get("keep") else None
    R=shapely.box(-5000,-5000,5000,5000); out=R.difference(K) if K else R
    return side(T,k,n,F==0,F==1,out),(side(T,k,n,(F==1)&np.isin(k,(G,D) if X.get('keepTris') else range(6)),F==0,K,over=.012) if K else [])   # 울타리 안으로 이어 놓은 동네 산책로(옛 땅보다 조금 위)는 그대로 둬요
if __name__=="__main__":
    for s in sys.argv[1:]: a,b=sinks(s); json.dump(a,open(f"{GD}/{s}.sink0","w")); json.dump(b,open(f"{GD}/{s}.sink1","w")); print(s,"옛",len(a),"동네",len(b),flush=True)
