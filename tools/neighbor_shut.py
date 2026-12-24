"""둘레 랜드마크 모형(G타워·포스코타워·도시역사관)이 실제로 서는 자리를 모형을 눈높이(1.7 m)에서 잘라 재요 → data/songdo_shut.json. 사용: python3 neighbor_shut.py"""
import sys,json; sys.path.insert(0,'/home/claude/incheon-go/tools')
import numpy as np
from glbread import read_triangles
from shapely.geometry import LineString,Polygon,MultiPoint
from shapely.ops import unary_union,polygonize
import math
OUT=[]
C0=(126.63046,37.39391)
for f,c in (("assets/g-tower/g-tower.glb",(126.63426666985607,37.396030353726694)),("assets/posco-tower/posco-tower.glb",(126.64423,37.38939)),("assets/city-museum/city-museum.glb",(126.63595,37.39281))):
    T0=read_triangles('/home/claude/incheon-go/'+f)[0]
    ox=(c[0]-C0[0])*111320*math.cos(math.radians(C0[1])); oz=-(c[1]-C0[1])*110950
    S=[]; mn=1e9
    T=np.asarray(T0); mn=T[:,:,1].min(); y=1.7; d=T[:,:,1]-y; w=(d.max(1)>0)&(d.min(1)<0)
    for t,e in zip(T[w],d[w]):
        p=[t[i]+(t[(i+1)%3]-t[i])*(e[i]/(e[i]-e[(i+1)%3])) for i in range(3) if e[i]*e[(i+1)%3]<0]
        if len(p)==2: S.append(LineString([(p[0][0],p[0][2]),(p[1][0],p[1][2])]).buffer(.25))
    if "city-museum" in f:                                                      # 유리벽 앞 얕은 연못도 막아요
        q=T[(abs(T[:,:,1]-.32).max(1)<.012)]; pd_=[Polygon(t[:,[0,2]]) for t in q]; pd_=unary_union([g.buffer(.02) for g in pd_ if g.area>4]); print("pond",round(pd_.area),[round(v,1) for v in pd_.bounds]); S.append(pd_.buffer(.6,join_style=2).boundary.buffer(.25))
    if S:
        u=unary_union(S); u=unary_union([Polygon(g.exterior) for g in getattr(u,'geoms',[u])]); big=[g for g in getattr(u,'geoms',[u]) if g.area>60]
        OUT.append([f.split('/')[1],[[round(x+ox,2),round(z+oz,2)] for x,z in max(big,key=lambda g:g.area).buffer(-.2,join_style=2).simplify(.3).exterior.coords]])
        print(f,round(ox,1),round(oz,1),'min',round(mn,2),[(round(g.area),[round(v) for v in g.bounds],len(g.simplify(.4).exterior.coords)) for g in big])

json.dump(OUT,open('/home/claude/incheon-go/tools/data/songdo_shut.json','w'),separators=(',',':'))
