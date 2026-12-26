#include <math.h>
#include <stdlib.h>
// interpolate per corner values over triangles in texture space
void raster(int W,int H,int n,const float*uv,const float*val,int C,float*img,unsigned char*mask){
 for(int t=0;t<n;t++){const float*p=uv+t*6,*v=val+t*3*C;float x0=p[0]*W-.5f,y0=p[1]*H-.5f,x1=p[2]*W-.5f,y1=p[3]*H-.5f,x2=p[4]*W-.5f,y2=p[5]*H-.5f;float d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(d)<1e-9f)continue;
  int a=(int)floorf(fminf(x0,fminf(x1,x2))),b=(int)ceilf(fmaxf(x0,fmaxf(x1,x2))),c=(int)floorf(fminf(y0,fminf(y1,y2))),e=(int)ceilf(fmaxf(y0,fmaxf(y1,y2)));if(a<0)a=0;if(c<0)c=0;if(b>=W)b=W-1;if(e>=H)e=H-1;
  for(int y=c;y<=e;y++)for(int x=a;x<=b;x++){float w1=((x-x0)*(y2-y0)-(x2-x0)*(y-y0))/d,w2=((x1-x0)*(y-y0)-(x-x0)*(y1-y0))/d,w0=1-w1-w2;const float E=-.02f;if(w0<E||w1<E||w2<E)continue;float*o=img+(size_t)(y*W+x)*C;for(int k=0;k<C;k++)o[k]=w0*v[k]+w1*v[C+k]+w2*v[2*C+k];mask[y*W+x]=1;}}}
