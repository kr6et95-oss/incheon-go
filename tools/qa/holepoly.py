import sys,numpy as np
sys.path.insert(0,'/home/claude/incheon-go/tools')
from glbread import read_triangles
import shapely
from shapely.geometry import box
from shapely.ops import unary_union
x,z,r=map(float,sys.argv[1:4]); B=box(x-r,z-r,x+r,z+r); P=[]
for f in sys.argv[4:]:
    R=read_triangles('/home/claude/incheon-go/assets/walk/'+f); T=R[0]; s=(T[:,:,0].min(1)<=x+r)&(T[:,:,0].max(1)>=x-r)&(T[:,:,2].min(1)<=z+r)&(T[:,:,2].max(1)>=z-r); T=T[s]; n=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); T=T[np.abs(n[:,1])>1e-5]; P+=list(shapely.polygons(T[:,:,[0,2]]))
h=B.difference(unary_union([p.buffer(.01) for p in P])); 
for g in sorted(getattr(h,'geoms',[h]),key=lambda g:-g.area)[:6]: print(round(g.area,2),[(round(a,1),round(b,1)) for a,b in g.simplify(.1).exterior.coords][:14])
