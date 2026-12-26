// 이웃한 두 걷는 칸 사이를 곧장 지날 때 몸(발에서 lo~hi 높이)이 세모를 가로지르는 자리를 찾아요
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
static int seg(const float*t,int ax,double c,double*u0,double*v0,double*u1,double*v1){ // 평면 ax=c 로 자른 선분 (u=다른 가로축, v=y)
  int o=ax==0?2:0,n=0; double U[3],V[3];
  for(int e=0;e<3;e++){const float*a=t+e*3,*b=t+((e+1)%3)*3; double da=a[ax]-c,db=b[ax]-c; if((da<0)==(db<0))continue; double k=da/(da-db); U[n]=a[o]+(b[o]-a[o])*k;V[n]=a[1]+(b[1]-a[1])*k;n++;}
  if(n<2)return 0;*u0=U[0];*v0=V[0];*u1=U[1];*v1=V[1];return 1;}
static int clip(double u0,double v0,double u1,double v1,double a,double b,double lo,double hi,double*mu,double*mv){ double t0=0,t1=1,du=u1-u0,dv=v1-v0; double p[4]={-du,du,-dv,dv},q[4]={u0-a,b-u0,v0-lo,hi-v0};
  for(int i=0;i<4;i++){ if(fabs(p[i])<1e-12){if(q[i]<0)return 0;} else {double r=q[i]/p[i]; if(p[i]<0){if(r>t1)return 0;if(r>t0)t0=r;}else{if(r<t0)return 0;if(r<t1)t1=r;}}} double m=(t0+t1)/2;*mu=u0+du*m;*mv=v0+dv*m;return 1;}
// lay: W*H*L (cm, -32768 빈). out: 세모, 칸 i, j, 방향, x, y(발에서), z
int cross(int n,const float*P,int W,int H,int L,float x0,float z0,float C,const int16_t*lay,float lo,float hi,int mo,float*out){ int k=0; const int NOV=-32768;
  for(int t=0;t<n;t++){ const float*q=P+t*9; float ax=fminf(q[0],fminf(q[3],q[6])),bx=fmaxf(q[0],fmaxf(q[3],q[6])),az=fminf(q[2],fminf(q[5],q[8])),bz=fmaxf(q[2],fmaxf(q[5],q[8])),ay=fminf(q[1],fminf(q[4],q[7])),by=fmaxf(q[1],fmaxf(q[4],q[7]));
    int i0=(int)floor((ax-x0)/C-.5),i1=(int)floor((bx-x0)/C-.5),j0=(int)floor((az-z0)/C-.5),j1=(int)floor((bz-z0)/C-.5); if(i0<0)i0=0;if(j0<0)j0=0;if(i1>W-2)i1=W-2;if(j1>H-2)j1=H-2;
    for(int j=j0;j<=j1+1&&j<H;j++)for(int i=i0;i<=i1+1&&i<W;i++){ const int16_t*a=lay+((long)j*W+i)*L; if(a[0]==NOV&&a[1]==NOV&&a[2]==NOV)continue; double xc=x0+(i+.5)*C,zc=z0+(j+.5)*C;
      for(int d=0;d<2;d++){ int ni=i+(d==0),nj=j+(d==1); if(ni>=W||nj>=H)continue; double u0,v0,u1,v1; int got=-1; const int16_t*b=lay+((long)nj*W+ni)*L;
        for(int m=0;m<L;m++){ if(a[m]==NOV)continue; double y=a[m]/100.; if(by<y+lo-.4||ay>y+hi+.4)continue; int best=NOV,bd=45; for(int e=0;e<L;e++)if(b[e]!=NOV&&abs(b[e]-a[m])<bd){bd=abs(b[e]-a[m]);best=b[e];} if(best==NOV)continue; double ym=(y+best/100.)/2;
          if(got<0)got=d==0?seg(q,2,zc,&u0,&v0,&u1,&v1):seg(q,0,xc,&u0,&v0,&u1,&v1); if(!got)break; double c=d==0?xc:zc,mu,mv; if(!clip(u0,v0,u1,v1,c,c+C,ym+lo,ym+hi,&mu,&mv))continue; if(k<mo){float*o=out+k*7;o[0]=t;o[1]=i;o[2]=j;o[3]=d;o[4]=d==0?mu:xc;o[5]=mv-ym;o[6]=d==0?zc:mu;} k++; } } } }
  return k<mo?k:mo; }
