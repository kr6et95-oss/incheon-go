"""항구(차이나타운) 좌표 ↔ 답동 장면 좌표"""
import math,json,base64,numpy as np
ax,az,r,ay=-1080.9217,-364.3913,.1158,-24.73; c_,s_=math.cos(r),math.sin(r)
def T(x,z): return (ax+x*c_+z*s_, az-x*s_+z*c_)
def I(X,Z): X-=ax; Z-=az; return (X*c_-Z*s_, X*s_+Z*c_)
