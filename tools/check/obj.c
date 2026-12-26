// 떠 있는 조각·뚫리는 물건 찾기. obj_run(...) : 조각 번호(정점 붙이기) → 묶음(8 cm 안 닿음) → 땅에 이어졌는지
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdio.h>
typedef float F; static int*uf; static int fnd(int*u,int a){while(u[a]!=a){u[a]=u[u[a]];a=u[a];}return a;} static void uni(int*u,int a,int b){a=fnd(u,a);b=fnd(u,b);if(a!=b){if(a<b)u[b]=a;else u[a]=b;}}
static uint64_t hk(int x,int y,int z){return (((uint64_t)(uint32_t)x*73856093u)^((uint64_t)(uint32_t)y*19349663u<<1)^((uint64_t)(uint32_t)z*83492791u<<2));}
// 1) 세모 → 조각 번호
int comps(int n,const F*P,float eps,int*comp){ int nv=n*3; uint64_t cap=1; while(cap<(uint64_t)nv*2)cap<<=1; int*tab=malloc(cap*4); memset(tab,-1,cap*4); int*u=malloc(nv*4),*q=malloc((size_t)nv*12); for(int i=0;i<nv;i++){u[i]=i;for(int k=0;k<3;k++)q[i*3+k]=(int)lrintf(P[i*3+k]/eps);}
 for(int i=0;i<nv;i++){ uint64_t h=hk(q[i*3],q[i*3+1],q[i*3+2]);h^=h>>29;h&=cap-1; while(tab[h]>=0){int j=tab[h]; if(q[j*3]==q[i*3]&&q[j*3+1]==q[i*3+1]&&q[j*3+2]==q[i*3+2]){uni(u,i,j);break;}h=(h+1)&(cap-1);} if(tab[h]<0)tab[h]=i; }
 for(int t=0;t<n;t++){uni(u,t*3,t*3+1);uni(u,t*3,t*3+2);} int c=0; int*id=malloc(nv*4); memset(id,-1,nv*4); for(int t=0;t<n;t++){int r=fnd(u,t*3); if(id[r]<0)id[r]=c++; comp[t]=id[r];} free(tab);free(u);free(q);free(id); return c; }
static float d2pt(const F*a,const F*b,const F*c,const float*p){ // 점-세모 거리 제곱 (Ericson)
 float ab[3],ac[3],ap[3];for(int k=0;k<3;k++){ab[k]=b[k]-a[k];ac[k]=c[k]-a[k];ap[k]=p[k]-a[k];}
#define DOT(u,v) (u[0]*v[0]+u[1]*v[1]+u[2]*v[2])
 float d1=DOT(ab,ap),d2=DOT(ac,ap),q[3]; if(d1<=0&&d2<=0){return DOT(ap,ap);} float bp[3];for(int k=0;k<3;k++)bp[k]=p[k]-b[k]; float d3=DOT(ab,bp),d4=DOT(ac,bp); if(d3>=0&&d4<=d3)return DOT(bp,bp);
 float vc=d1*d4-d3*d2; if(vc<=0&&d1>=0&&d3<=0){float v=d1/(d1-d3);for(int k=0;k<3;k++)q[k]=ap[k]-v*ab[k];return DOT(q,q);} float cp[3];for(int k=0;k<3;k++)cp[k]=p[k]-c[k]; float d5=DOT(ab,cp),d6=DOT(ac,cp); if(d6>=0&&d5<=d6)return DOT(cp,cp);
 float vb=d5*d2-d1*d6; if(vb<=0&&d2>=0&&d6<=0){float w=d2/(d2-d6);for(int k=0;k<3;k++)q[k]=ap[k]-w*ac[k];return DOT(q,q);} float va=d3*d6-d5*d4; if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){float w=(d4-d3)/((d4-d3)+(d5-d6));for(int k=0;k<3;k++)q[k]=p[k]-(b[k]+w*(c[k]-b[k]));return DOT(q,q);}
 float dn=1/(va+vb+vc),v=vb*dn,w=vc*dn;for(int k=0;k<3;k++)q[k]=ap[k]-ab[k]*v-ac[k]*w;return DOT(q,q);}
// 2) 닿은 조각끼리 묶기. small[c]=1 인 조각에서만 점을 뽑아요. grp: 조각 → 묶음 대표
#define G .5f
typedef struct{int64_t k;int s,n;}Cell;
int touch(int n,const F*P,const int*comp,int nc,const uint8_t*small,float tol,int*grp){
 // 세모를 칸에 담기: (칸 열쇠, 세모) 짝을 해시 사슬로
 uint64_t cap=1<<22; int*head=malloc(cap*4); memset(head,-1,cap*4); size_t m=0,M=(size_t)n*4+1000000; int*nx=malloc(M*4),*tr=malloc(M*4); int*kx=malloc(M*12);
 for(int t=0;t<n;t++){const F*a=P+t*9; float lo[3],hi[3];for(int k=0;k<3;k++){lo[k]=fminf(a[k],fminf(a[3+k],a[6+k]))-tol;hi[k]=fmaxf(a[k],fmaxf(a[3+k],a[6+k]))+tol;} float u[3],v[3],N[3];for(int k=0;k<3;k++){u[k]=a[3+k]-a[k];v[k]=a[6+k]-a[k];} N[0]=u[1]*v[2]-u[2]*v[1];N[1]=u[2]*v[0]-u[0]*v[2];N[2]=u[0]*v[1]-u[1]*v[0]; float l=sqrtf(DOT(N,N)); if(l<1e-9)continue; for(int k=0;k<3;k++)N[k]/=l; float D=DOT(N,a),r=G*.5f*(fabsf(N[0])+fabsf(N[1])+fabsf(N[2]))+tol;
  int A[3],B[3];for(int k=0;k<3;k++){A[k]=(int)floorf(lo[k]/G);B[k]=(int)floorf(hi[k]/G);} if((int64_t)(B[0]-A[0]+1)*(B[1]-A[1]+1)*(B[2]-A[2]+1)>4000000)continue;
  for(int x=A[0];x<=B[0];x++)for(int z=A[2];z<=B[2];z++)for(int y=A[1];y<=B[1];y++){float c[3]={(x+.5f)*G,(y+.5f)*G,(z+.5f)*G}; if(fabsf(DOT(N,c)-D)>r)continue; if(m>=M){M=M*3/2;nx=realloc(nx,M*4);tr=realloc(tr,M*4);kx=realloc(kx,M*12);} uint64_t h=hk(x,y,z);h^=h>>23;h&=cap-1; kx[m*3]=x;kx[m*3+1]=y;kx[m*3+2]=z;tr[m]=t;nx[m]=head[h];head[h]=(int)m;m++;}}
 for(int c=0;c<nc;c++)grp[c]=c; float t2=tol*tol; long np=0;
 for(int t=0;t<n;t++){ if(!small[comp[t]])continue; const F*a=P+t*9; float e=0;for(int k=0;k<3;k++){int k2=(k+1)%3;float d=0;for(int q=0;q<3;q++){float s=a[k2*3+q]-a[k*3+q];d+=s*s;}if(d>e)e=d;} int s=(int)ceilf(sqrtf(e)/.14f);if(s<1)s=1;if(s>120)s=120;
  for(int i=0;i<=s;i++)for(int j=0;j<=s-i;j++){float U=(float)i/s,V=(float)j/s,p[3];for(int k=0;k<3;k++)p[k]=a[k]+U*(a[3+k]-a[k])+V*(a[6+k]-a[k]); int x=(int)floorf(p[0]/G),y=(int)floorf(p[1]/G),z=(int)floorf(p[2]/G); uint64_t h=hk(x,y,z);h^=h>>23;h&=cap-1; np++;
   for(int q=head[h];q>=0;q=nx[q]){int o=tr[q],co=comp[o];if(co==comp[t]||kx[q*3]!=x||kx[q*3+1]!=y||kx[q*3+2]!=z)continue; if(fnd(grp,co)==fnd(grp,comp[t]))continue; const F*b=P+o*9; if(d2pt(b,b+3,b+6,p)<t2)uni(grp,co,comp[t]);}}}
 for(int c=0;c<nc;c++)grp[c]=fnd(grp,c); fprintf(stderr,"칸 %zu 점 %ld\n",m,np); free(head);free(nx);free(tr);free(kx); return 0;}
// 3) 뚫고 지나가는 물건: 걷는 칸(가운데 r 안)의 몸통 높이(lo~hi)를 지나는 세모. hit[t]=걸린 칸 수
int thru(int n,const F*P,int W,int H,int L,float x0,float z0,float cell,const int16_t*lay,float r,float lo,float hi,int*hit,int maxo,float*out){ int no=0;
 for(int t=0;t<n;t++){hit[t]=0;const F*a=P+t*9;float ax=fminf(a[0],fminf(a[3],a[6])),bx=fmaxf(a[0],fmaxf(a[3],a[6])),az=fminf(a[2],fminf(a[5],a[8])),bz=fmaxf(a[2],fmaxf(a[5],a[8])),ay=fminf(a[1],fminf(a[4],a[7])),by=fmaxf(a[1],fmaxf(a[4],a[7]));int i0=floorf((ax-x0)/cell),i1=floorf((bx-x0)/cell),j0=floorf((az-z0)/cell),j1=floorf((bz-z0)/cell);if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=W)i1=W-1;if(j1>=H)j1=H-1;int any=0;
  for(int j=j0;j<=j1&&!any;j++)for(int i=i0;i<=i1&&!any;i++)for(int k=0;k<L;k++){int16_t v=lay[((size_t)j*W+i)*L+k];if(v!=-32768&&v*.01f+hi>ay&&v*.01f+lo<by){any=1;break;}} if(!any)continue;
  float e=0;for(int k=0;k<3;k++){int k2=(k+1)%3;float d=0;for(int q=0;q<3;q++){float s=a[k2*3+q]-a[k*3+q];d+=s*s;}if(d>e)e=d;}int s=(int)ceilf(sqrtf(e)/(r*.8f));if(s<1)s=1;if(s>400)s=400;int last=-1;
  for(int i=0;i<=s;i++)for(int j=0;j<=s-i;j++){float U=(float)i/s,V=(float)j/s,p[3];for(int k=0;k<3;k++)p[k]=a[k]+U*(a[3+k]-a[k])+V*(a[6+k]-a[k]);int c=floorf((p[0]-x0)/cell),d=floorf((p[2]-z0)/cell);if(c<0||d<0||c>=W||d>=H)continue;float ox=p[0]-(x0+(c+.5f)*cell),oz=p[2]-(z0+(d+.5f)*cell);if(ox*ox+oz*oz>r*r)continue;for(int k=0;k<L;k++){int16_t v=lay[((size_t)d*W+c)*L+k];if(v==-32768)continue;float y=p[1]-v*.01f;if(y>lo&&y<hi){int id=d*W+c;if(id!=last){hit[t]++;last=id;if(no<maxo){out[no*4]=t;out[no*4+1]=p[0];out[no*4+2]=p[1];out[no*4+3]=p[2];no++;}}break;}}}}
 return no;}
