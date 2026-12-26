#include <math.h>
#include <stdint.h>
// 표본 점 m 개 (x,z,h) 를 칸 색인(시작·목록)으로 두고, 세모마다 덮는 점의 가장 높은 표면(h+up 아래, h-dn 위)을 찾아요
void feet(int n,const float*P,const uint8_t*skip,int W,int H,float x0,float z0,float C,const int32_t*st,int m,const float*S,float up,float dn,float*top,int32_t*who){
  for(int t=0;t<n;t++){ if(skip[t])continue; const float*q=P+t*9; double ax=q[0],az=q[2],bx=q[3]-ax,bz=q[5]-az,cx=q[6]-ax,cz=q[8]-az,D=bx*cz-bz*cx; if(fabs(D)<1e-7)continue;
    float mx=fminf(q[0],fminf(q[3],q[6])),Mx=fmaxf(q[0],fmaxf(q[3],q[6])),mz=fminf(q[2],fminf(q[5],q[8])),Mz=fmaxf(q[2],fmaxf(q[5],q[8]));
    int i0=(int)floor((mx-x0)/C),i1=(int)floor((Mx-x0)/C),j0=(int)floor((mz-z0)/C),j1=(int)floor((Mz-z0)/C); if(i0<0)i0=0;if(j0<0)j0=0;if(i1>W-1)i1=W-1;if(j1>H-1)j1=H-1;
    for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){ long c=(long)j*W+i; for(int k=st[c];k<st[c+1];k++){ const float*s=S+k*3; double px=s[0]-ax,pz=s[1]-az,u=(px*cz-pz*cx)/D,v=(bx*pz-bz*px)/D; if(u<-1e-5||v<-1e-5||u+v>1.00001)continue; float y=q[1]+u*(q[4]-q[1])+v*(q[7]-q[1]); if(y>s[2]+up||y<s[2]-dn)continue; if(y>top[k]){top[k]=y;who[k]=t;} } } } }
