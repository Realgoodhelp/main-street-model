#include <math.h>
// joint bilateral on log light guided by position+normal; then dilate into empty texels
void filt(const float*L,const float*N,const float*Q,const unsigned char*M,float*O,int r,int R,float sp,float sn,float sl){
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<r;y++)for(int x=0;x<r;x++){int i=y*r+x;if(!M[i]){O[i*3]=O[i*3+1]=O[i*3+2]=0;continue;}
  float w=0,a[3]={0,0,0};
  for(int dy=-R;dy<=R;dy++)for(int dx=-R;dx<=R;dx++){int X=x+dx,Y=y+dy;if(X<0||Y<0||X>=r||Y>=r)continue;int j=Y*r+X;if(!M[j])continue;
   float d=0,n=0,l=0;for(int k=0;k<3;k++){float t=Q[j*3+k]-Q[i*3+k];d+=t*t;t=N[j*3+k]-N[i*3+k];n+=t*t;}
   l=L[j*3+1]-L[i*3+1];l*=l; float e=expf(-d/(2*sp*sp)-n/(2*sn*sn)-l/(2*sl*sl)-(dx*dx+dy*dy)/(.5f*R*R)); w+=e;for(int k=0;k<3;k++)a[k]+=e*L[j*3+k];}
  for(int k=0;k<3;k++)O[i*3+k]=a[k]/w;}}
