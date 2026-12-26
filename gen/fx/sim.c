// 3D fire and smoke solver plus renderer for the explosion flipbooks.  gcc -O3 -march=native -ffast-math -fopenmp sim.c -o /tmp/sim -lm
// usage: sim kind seed N frames size out.raw   (kind: 0 fireball, 1 dust puff, 2 looping flame)   writes frames x size x size x 3 bytes: heat, light, opacity
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define I(x,y,z) ((size_t)(z)*N*N+(size_t)(y)*N+(x))
#define FOR _Pragma("omp parallel for schedule(static)") for(int z=1;z<N-1;z++)for(int y=1;y<N-1;y++)for(int x=1;x<N-1;x++)
static int N; static size_t M; typedef float *F;
static F nw(){return calloc(M,4);}
static unsigned hs(unsigned x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;return x^x>>16;}
static float h3(int x,int y,int z,int s){return (hs(x*73856093u^y*19349663u^z*83492791u^s*2654435761u)&0xffffff)/16777216.f;}
static float ns(float x,float y,float z,int s){int X=floorf(x),Y=floorf(y),Z=floorf(z);float a=x-X,b=y-Y,c=z-Z;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);float r=0;for(int k=0;k<8;k++){int i=k&1,j=k>>1&1,l=k>>2;r+=h3(X+i,Y+j,Z+l,s)*(i?a:1-a)*(j?b:1-b)*(l?c:1-c);}return r*2-1;}
static float fbm(float x,float y,float z,int s){return ns(x,y,z,s)*.55f+ns(x*2.1f,y*2.1f,z*2.1f,s+1)*.28f+ns(x*4.3f,y*4.3f,z*4.3f,s+2)*.16f;}
static inline float sm(F q,float x,float y,float z){x=x<.5f?.5f:x>N-1.501f?N-1.501f:x;y=y<.5f?.5f:y>N-1.501f?N-1.501f:y;z=z<.5f?.5f:z>N-1.501f?N-1.501f:z;int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;F p=q+I(i,j,k);float A=p[0]+(p[1]-p[0])*a,B=p[N]+(p[N+1]-p[N])*a;p+=N*N;float C=p[0]+(p[1]-p[0])*a,D=p[N]+(p[N+1]-p[N])*a;A+=(B-A)*b;C+=(D-C)*b;return A+(C-A)*c;}
static void adv(F d,F q,F u,F v,F w,float dt,F t1){ // MacCormack with clamping
  FOR{size_t i=I(x,y,z);t1[i]=sm(q,x-u[i]*dt,y-v[i]*dt,z-w[i]*dt);}
  FOR{size_t i=I(x,y,z);float X=x-u[i]*dt,Y=y-v[i]*dt,Z=z-w[i]*dt;float b=sm(t1,x+u[i]*dt,y+v[i]*dt,z+w[i]*dt);float r=t1[i]+.5f*(q[i]-b);
    X=X<1?1:X>N-3?N-3:X;Y=Y<1?1:Y>N-3?N-3:Y;Z=Z<1?1:Z>N-3?N-3:Z;F p=q+I((int)X,(int)Y,(int)Z);float lo=1e9,hi=-1e9;for(int k=0;k<8;k++){float e=p[(k&1)+(k>>1&1)*N+(size_t)(k>>2)*N*N];lo=e<lo?e:lo;hi=e>hi?e:hi;}d[i]=r<lo?lo:r>hi?hi:r;}
}
int main(int c,char**v){int kind=atoi(v[1]),seed=atoi(v[2]);N=atoi(v[3]);int FR=atoi(v[4]),S=atoi(v[5]);M=(size_t)N*N*N;
  F u=nw(),V=nw(),w=nw(),a=nw(),b=nw(),d=nw(),t=nw(),T=nw(),s=nw(),f=nw(),p=nw(),dv=nw(),wx=nw(),wy=nw(),wz=nw(),wm=nw();FILE*o=fopen(v[6],"wb");float h=1.f/N;
  float cy=kind==0?.23f:kind==1?.17f:.10f,R0=kind==0?.125f:kind==1?.115f:.09f;
  if(kind<2)for(int z=1;z<N-1;z++)for(int y=1;y<N-1;y++)for(int x=1;x<N-1;x++){float X=(x+.5f)*h-.5f,Y=(y+.5f)*h-cy,Z=(z+.5f)*h-.5f,r=sqrtf(X*X+Y*Y+Z*Z)+1e-5f;float n=fbm(X/r*2.4f+9,Y/r*2.4f,Z/r*2.4f,seed),n2=fbm(X*26,Y*26,Z*26,seed+9);float R=R0*(1+.62f*n);float k=1/(1+expf((r-R)/(h*1.3f)));size_t i=I(x,y,z);k*=.72f+.5f*n2;if(k<0)k=0;
      if(kind==0){f[i]=k*1.15f;T[i]=k*.9f;s[i]=k*.10f;}else s[i]=k*2.3f;
      float sp=(kind==0?2.3f:2.5f)*(1+.85f*n)*k*expf(-r*2);u[i]=X/r*sp;V[i]=Y/r*sp*(kind==1?.72f:1)+(kind==1?.10f:.05f)*k;w[i]=Z/r*sp;}
  int sub=2,warm=kind==2?70:0;float dt=(kind==0?.030f:kind==1?.032f:.022f)/sub*N*1.f; // cells per unit speed per step
  float DT=dt*h;int total=FR*sub+warm*sub;unsigned char*im=malloc(S*S*3);F L1=nw();
  for(int st=0;st<total;st++){
    float age=st/(float)(FR*sub);
    if(kind==2)for(int z=1;z<N-1;z++)for(int y=1;y<N*.16f;y++)for(int x=1;x<N-1;x++){float X=(x+.5f)*h-.5f,Y=(y+.5f)*h-cy*.7f,Z=(z+.5f)*h-.5f;float a1=st*.11f,n=fbm(X*9,Y*9-a1,Z*9,seed);float r=sqrtf(X*X+Y*Y*1.6f+Z*Z);if(r<R0*(1.1f+.7f*n)){size_t i=I(x,y,z);T[i]=1.15f;f[i]=.5f;s[i]=.12f;V[i]+=.05f;u[i]+=n*.05f;}}
    float grow=kind==0?expf(-age*8)*30.f:kind==1?expf(-age*14)*7.f:3.5f;
    FOR{size_t i=I(x,y,z);float bn=0;if(f[i]>1e-4f&&T[i]>.12f){bn=f[i]*(1-expf(-DT*(kind==0?5.2f:7.f)));f[i]-=bn;T[i]+=bn*1.5f;s[i]+=bn*(kind==0?2.3f:.32f);}
      float T0=T[i];T[i]=T0*expf(-DT*(kind==0?.95f:2.2f))-DT*(kind==0?.13f:.35f)*(T0>0);if(T[i]<0)T[i]=0;if(T[i]>2.2f)T[i]=2.2f;s[i]*=expf(-DT*(kind==1?.05f+age*1.9f:kind==2?1.4f:.08f+age*age*2.2f));dv[i]=bn*grow/DT*.115f+(kind==1?s[i]*expf(-age*11)*9.f:0);
      V[i]+=DT*(T[i]*(kind==2?2.6f:2.05f)-s[i]*(kind==1?.10f:.05f));float dr=expf(-DT*(kind==1?1.15f:.55f));u[i]*=dr;V[i]*=dr;w[i]*=dr;}
    // vorticity confinement keeps the curls crisp
    FOR{size_t i=I(x,y,z);wx[i]=(w[i+N]-w[i-N]-V[i+N*N]+V[i-N*N])*.5f;wy[i]=(u[i+N*N]-u[i-N*N]-w[i+1]+w[i-1])*.5f;wz[i]=(V[i+1]-V[i-1]-u[i+N]+u[i-N])*.5f;wm[i]=sqrtf(wx[i]*wx[i]+wy[i]*wy[i]+wz[i]*wz[i]);}
    float ep=(kind==0?.42f:kind==1?.34f:.25f);FOR{size_t i=I(x,y,z);float gx=(wm[i+1]-wm[i-1]),gy=(wm[i+N]-wm[i-N]),gz=(wm[i+N*N]-wm[i-N*N]),l=ep/(sqrtf(gx*gx+gy*gy+gz*gz)+1e-6f);gx*=l;gy*=l;gz*=l;u[i]+=(gy*wz[i]-gz*wy[i])*DT*N*.10f;V[i]+=(gz*wx[i]-gx*wz[i])*DT*N*.10f;w[i]+=(gx*wy[i]-gy*wx[i])*DT*N*.10f;}
    // floor and open sides, then pressure
    for(int z=0;z<N;z++)for(int x=0;x<N;x++){V[I(x,1,z)]=fabsf(V[I(x,1,z)])*.2f;V[I(x,0,z)]=0;}
    FOR{size_t i=I(x,y,z);d[i]=(u[i+1]-u[i-1]+V[i+N]-V[i-N]+w[i+N*N]-w[i-N*N])*.5f*N-dv[i];}
    for(int k=0;k<34;k++)for(int rb=0;rb<2;rb++){
      _Pragma("omp parallel for schedule(static)") for(int z=1;z<N-1;z++)for(int y=1;y<N-1;y++)for(int x=1+((y+z+rb)&1);x<N-1;x+=2){size_t i=I(x,y,z);float dn=y==1?p[i]:p[i-N];float q=(p[i+1]+p[i-1]+p[i+N]+dn+p[i+N*N]+p[i-N*N]-d[i]*h*h)/6;p[i]+=1.72f*(q-p[i]);}}
    FOR{size_t i=I(x,y,z);float dn=y==1?p[i]:p[i-N];u[i]-=(p[i+1]-p[i-1])*.5f*N;V[i]-=(p[i+N]-dn)*.5f*N;w[i]-=(p[i+N*N]-p[i-N*N])*.5f*N;}
    adv(a,u,u,V,w,dt,t);adv(b,V,u,V,w,dt,t);adv(d,w,u,V,w,dt,t);
    {F q=nw();adv(q,T,u,V,w,dt,t);F r=T;T=q;q=r;memset(q,0,M*4);adv(q,s,u,V,w,dt,t);r=s;s=q;q=r;memset(q,0,M*4);adv(q,f,u,V,w,dt,t);r=f;f=q;free(r);}
    {F r=u;u=a;a=r;r=V;V=b;b=r;r=w;w=d;d=r;}
    if((st+1)%sub||st<warm*sub)continue;
    // light from above and a little to the left, through the smoke
    float K=(kind==1?26.f:30.f)*h;_Pragma("omp parallel for") for(int z=0;z<N;z++)for(int y=N-1;y>=0;y--)for(int x=0;x<N;x++){float q=0;if(y<N-1){float X=x-.45f;int xi=X<0?0:X;float fr=X<0?0:X-xi;int z1=z<N-1?z+1:z;q=(L1[I(xi,y+1,z)]*(1-fr)+L1[I(xi+1<N?xi+1:xi,y+1,z)]*fr)*.55f+.45f*L1[I(x,y+1,z1)]*0+.45f*(L1[I(xi,y+1,z)]*(1-fr)+L1[I(xi+1<N?xi+1:xi,y+1,z)]*fr);}L1[I(x,y,z)]=q+s[I(x,y,z)]*K;}
    _Pragma("omp parallel for") for(int j=0;j<S;j++)for(int i=0;i<S;i++){float X=(i+.5f)/S*N,Y=(1-(j+.5f)/S)*N,tr=1,he=0,li=0;for(float z=N-1.5f;z>.5f&&tr>.004f;z-=.75f){float y=Y+(z-N*.5f)*.10f;if(y<1||y>N-1.6f)continue;float q=sm(s,X-.5f,y-.5f,z),tt=sm(T,X-.5f,y-.5f,z),e=expf(-q*K*1.55f*.75f);float al=1-e;float lt=expf(-sm(L1,X-.5f,y-.5f,z)*.42f)*.82f+.18f*expf(-sm(L1,X-.5f,y-.5f,z)*.10f);li+=tr*al*lt;float ht=tt>.10f?(tt-.10f)*(tt-.10f)*1.6f:0;he+=tr*ht*h*.75f*24.f;tr*=e*expf(-ht*h*9.f);}
      float ex=fabsf((i+.5f)/S*2-1),ey=(j+.5f)/S*2-1,vg=1;vg*=ex>.86f?(1-ex)/.14f:1;vg*=ey<-.86f?(1+ey)/.14f:1;if(kind==2){float g=(float)j/S;vg*=g<.30f?g/.30f:1;}vg=vg<0?0:vg;float A=(1-tr);unsigned char*q=im+(j*S+i)*3;li=A>1e-3f?li/A:0;he=1-expf(-he*1.15f);float al=(A>he?A:he)*vg;q[0]=255*(he*vg);q[1]=255*(li>1?1:li);q[2]=255*(al>1?1:al);}
    fwrite(im,1,S*S*3,o);
  }fclose(o);return 0;}
