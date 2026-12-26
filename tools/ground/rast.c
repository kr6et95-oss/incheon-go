// 칸마다 맨 위 바닥(kept 0..4)과 그 바로 밑 다른 바닥을 찾아요
#include <math.h>
#include <stdlib.h>
void rast(int n,const double*T,const int*k,int W,int H,double x0,double z0,double s,float*top,int*who,float*sec,int*swho){
 for(int t=0;t<n;t++){const double*a=T+t*9; if(k[t]>4)continue; double ax=(a[0]-x0)/s,az=(a[2]-z0)/s,bx=(a[3]-x0)/s,bz=(a[5]-z0)/s,cx=(a[6]-x0)/s,cz=(a[8]-z0)/s,D=(bx-ax)*(cz-az)-(cx-ax)*(bz-az); if(fabs(D)<1e-9)continue;
  int i0=floor(fmin(ax,fmin(bx,cx))),i1=ceil(fmax(ax,fmax(bx,cx))),j0=floor(fmin(az,fmin(bz,cz))),j1=ceil(fmax(az,fmax(bz,cz))); if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=W)i1=W-1;if(j1>=H)j1=H-1;
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){double px=i+.5,pz=j+.5,u=((px-ax)*(cz-az)-(cx-ax)*(pz-az))/D,v=((bx-ax)*(pz-az)-(px-ax)*(bz-az))/D;if(u<-1e-6||v<-1e-6||u+v>1+1e-6)continue;float y=a[1]+u*(a[4]-a[1])+v*(a[7]-a[1]);int o=j*W+i;
   if(who[o]<0||y>top[o]){if(who[o]>=0){sec[o]=top[o];swho[o]=who[o];}top[o]=y;who[o]=t;}else if(swho[o]<0||y>sec[o]){sec[o]=y;swho[o]=t;}}}}
