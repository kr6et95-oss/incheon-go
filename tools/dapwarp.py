"""답동 옛 바탕의 북동쪽(50번길 북쪽·경동)은 실제보다 3~7 m 높게 지어져 있었어요 → 거리사진에서 잰 높이에 맞춰 부드럽게 내려요. d(x,z): 내릴 높이. 격자를 /tmp/dapwarp.json 으로"""
import numpy as np, json, sys
from scipy.interpolate import RBFInterpolator
P=[(-34,-82,0),(-22,-82,-2.2),(-10,-82,-4.1),(0,-82,-4.7),(12,-82,-5.9),(20,-84,-7.1),(30,-84,-6.0),(40,-82,-4.4),(50,-70,-3.1),(48,-60,-3.6),(62,-66,-2.8),(74,-50,-2.3),(84,-34,-1.3),(100,-18,-.45),(114,-8,0),
   (20,-110,-7.0),(0,-110,-5.0),(-22,-110,-2.0),(45,-110,-5.0),(70,-95,-3.4),(90,-70,-2.0),(110,-50,-.9),(130,-30,0),(126,-80,-.6),(100,-120,-2.2),(20,-140,-5.4),(-15,-140,-2.4),(60,-145,-3.6),(20,-175,-2.6),(60,-180,-1.6),
   (20,-60,-4.2),(30,-52,-5.0),(0,-62,-2.4),(-20,-64,-.8)]+[(-46,z,0) for z in range(-240,-40,14)]+[(x,-215,0) for x in range(-46,150,18)]+[(146,z,0) for z in range(-215,0,18)]
P=np.array(P,float); F=RBFInterpolator(P[:,:2],P[:,2],kernel='linear',smoothing=.3)
X0,Z0,X1,Z1,G=-48.,-218.,150.,4.,2.
ss=lambda t: np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
xs,zs=np.arange(X0,X1+.1,G),np.arange(Z0,Z1+.1,G); X,Z=np.meshgrid(xs,zs); D=np.minimum(F(np.c_[X.ravel(),Z.ravel()]).reshape(X.shape),0)
D*=ss((X+46)/14)*ss((Z+216)/20)*ss((148-X)/20)
# 언덕 위(성당·교구청)는 그대로: 유치원 북쪽 벽 ~ 교구청 북쪽 벽 줄의 남쪽
L=np.array([(-60,-45.6),(-12.3,-45.6),(-12.3,-55),(27,-52.5),(40,-46),(47,-37),(104,-5),(150,-2)]); zl=np.interp(xs,L[:,0],L[:,1]); D=np.where(Z>zl[None,:],0,D)
def d(x,z):
    x,z=np.asarray(x,float),np.asarray(z,float); u,v=np.clip((x-X0)/G,0,len(xs)-1.001),np.clip((z-Z0)/G,0,len(zs)-1.001); i,j=u.astype(int),v.astype(int); u,v=u-i,v-j; r=D[j,i]*(1-u)*(1-v)+D[j,i+1]*u*(1-v)+D[j+1,i]*(1-u)*v+D[j+1,i+1]*u*v; return np.where((x>X0)&(x<X1)&(z>Z0)&(z<Z1),r,0)
if __name__=='__main__':
    json.dump(dict(x0=X0,z0=Z0,g=G,nx=len(xs),nz=len(zs),d=[round(float(v),3) for v in D.ravel()]),open('/tmp/dapwarp.json','w'))
    for z in (-210,-190,-170,-150,-130,-110,-95,-82,-70,-60,-50,-30,-10): print(z,[round(float(d(x,z)),1) for x in range(-50,151,12)])
