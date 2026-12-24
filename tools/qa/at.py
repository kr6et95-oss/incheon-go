import sys,numpy as np
sys.path.insert(0,'/home/claude/incheon-go/tools')
from glbread import read_triangles
from shapely.geometry import Polygon,Point
x,z=float(sys.argv[1]),float(sys.argv[2])
for f in sys.argv[3:]:
    R=read_triangles('/home/claude/incheon-go/assets/walk/'+f); T=R[0]; s=(T[:,:,0].min(1)<=x)&(T[:,:,0].max(1)>=x)&(T[:,:,2].min(1)<=z)&(T[:,:,2].max(1)>=z)
    for t,c,n in zip(T[s],R[1][s],np.asarray(R[3])[s]):
        P=Polygon(t[:,[0,2]])
        if P.area>1e-6 and P.contains(Point(x,z)):
            a,b,q=t; d=(b[0]-a[0])*(q[2]-a[2])-(q[0]-a[0])*(b[2]-a[2]); u=((x-a[0])*(q[2]-a[2])-(q[0]-a[0])*(z-a[2]))/d; v=((b[0]-a[0])*(z-a[2])-(x-a[0])*(b[2]-a[2]))/d
            print(f,R[4][n],'y',round(float(a[1]+u*(b[1]-a[1])+v*(q[1]-a[1])),2),c[0].tolist(),'area',round(P.area,2))
