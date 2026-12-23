// Paints a night sky with moonlit clouds, by following light through real volumes of cloud. One side of the sky box per call.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static float*A,*B; static int V=128;
static inline float tri(const float*v,float x,float y,float z){x-=floorf(x);y-=floorf(y);z-=floorf(z);x*=V;y*=V;z*=V;int i=(int)x,j=(int)y,k=(int)z;float a=x-i,b=y-j,c=z-k;int m=V-1;i&=m;j&=m;k&=m;int i1=(i+1)&m,j1=(j+1)&m,k1=(k+1)&m;
#define P(i,j,k) v[((k)*V+(j))*V+(i)]
 float q0=(P(i,j,k)*(1-a)+P(i1,j,k)*a)*(1-b)+(P(i,j1,k)*(1-a)+P(i1,j1,k)*a)*b,q1=(P(i,j,k1)*(1-a)+P(i1,j,k1)*a)*(1-b)+(P(i,j1,k1)*(1-a)+P(i1,j1,k1)*a)*b;return q0*(1-c)+q1*c;}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static float LO=1.1f,HI=2.3f,COV=.5f; static float HX,HZ,HR; // a hole in the clouds
static float dens(float x,float y,float z,int fine){ if(y<LO||y>HI)return 0; float h=(y-LO)/(HI-LO);
 // Bent a little, so no edge follows the grid. Higher up less of it is cloud, so the tops are round heaps.
 float wx=x+(tri(A,x*.09f,y*.09f+.2f,z*.09f)-.5f)*2.6f+(tri(A,x*.31f+.6f,y*.31f,z*.31f)-.5f)*.9f,wz=z+(tri(A,x*.09f+.5f,y*.09f,z*.09f+.7f)-.5f)*2.6f+(tri(A,x*.31f,y*.31f+.4f,z*.31f)-.5f)*.9f;
 float c=tri(A,wx*.052f+.3f,.37f,wz*.052f+.1f)*.60f+tri(A,wx*.13f,.71f,wz*.13f+.4f)*.40f; c=sm(1-COV-.20f,1-COV+.34f,c-.20f*h*h);
 float hr=hypotf(x-HX,z-HZ)/HR; if(HR>0)c*=sm(.75f,1.35f,hr+.35f*(tri(A,x*.3f,y*.3f,z*.3f)-.5f));
 float prof=sm(0,.12f,h)*sm(1,.25f+.65f*c,h); float b=tri(A,x*.24f,y*.30f,z*.24f)*.66f+tri(B,x*.55f,y*.62f,z*.55f)*.34f;
 float d=c*prof*1.25f-(1-b)*.78f; if(d<=0)return 0; if(fine){ float e=tri(B,x*1.7f,y*1.9f,z*1.7f)*.6f+tri(B,x*4.3f,y*4.6f,z*4.3f)*.4f; d-=(1-e)*.42f*(1-d); } return d>0?d*1.0f:0;}
int main(int n,char**v){int N=atoi(v[1]);int side=atoi(v[2]);float eye=atof(v[3]);COV=atof(v[4]);float mx=atof(v[5]),my=atof(v[6]),mz=atof(v[7]);HX=atof(v[8]);HZ=atof(v[9]);HR=atof(v[10]);
 A=malloc(4*V*V*V);B=malloc(4*V*V*V);FILE*f=fopen(v[11],"rb");if(fread(A,4,V*V*V,f)==0)return 1;fclose(f);f=fopen(v[12],"rb");if(fread(B,4,V*V*V,f)==0)return 1;fclose(f);
 float ml=sqrtf(mx*mx+my*my+mz*mz);mx/=ml;my/=ml;mz/=ml; float*o=calloc((long)N*N*4,4);
 #pragma omp parallel for schedule(dynamic,4)
 for(int py=0;py<N;py++)for(int px=0;px<N;px++){float X=(px+.5f)/N*2-1,Y=1-(py+.5f)/N*2,x,y,z;
  switch(side){case 0:x=X;y=Y;z=-1;break;case 1:x=-X;y=Y;z=1;break;case 2:x=1;y=Y;z=X;break;case 3:x=-1;y=Y;z=-X;break;case 4:x=X;y=1;z=Y;break;default:x=X;y=-1;z=-Y;}
  float l=1/sqrtf(x*x+y*y+z*z);x*=l;y*=l;z*=l; float mu=x*mx+y*my+z*mz;
  float t0,t1; if(fabsf(y)<1e-4f)y=1e-4f; float ta=(LO-eye)/y,tb=(HI-eye)/y; if(ta>tb){float q=ta;ta=tb;tb=q;} t0=ta>0?ta:0;t1=tb; float R=0,T=1,W=0,Z=0; // R moon light, Z light of the sky
  if(t1>t0&&t0<60){ if(t1>t0+16)t1=t0+16; if(t1>70)t1=70; int S=110; float dt=(t1-t0)/S; unsigned h=(px*73856093u)^(py*19349663u); h=(h^(h>>13))*1274126177u; float jit=(h>>8&0xffff)/65536.f;
   float ph=.62f*(1-.64f)/powf(1+.64f-1.6f*mu,1.5f)*.30f+.38f*(1-.04f)/powf(1.04f+.4f*mu,1.5f)*.55f+.18f;
   for(int s=0;s<S;s++){float t=t0+(s+jit)*dt;float qx=x*t,qy=eye+y*t,qz=z*t;float d=dens(qx,qy,qz,1); if(d<=.002f)continue; float ext=d*7.5f;
    float od=0,ls=.05f; for(int k=0;k<7;k++){float u=ls*(k+.5f)*(1+k*.32f);od+=dens(qx+mx*u,qy+my*u,qz+mz*u,k<2)*ls*(1+k*.55f);} 
    float beer=expf(-od*7.5f)*.72f+expf(-od*1.7f)*.28f; float pow_=1-expf(-ext*.55f-.12f); float a=1-expf(-ext*dt); float far=expf(-t*.030f);
    R+=T*a*beer*ph*pow_*2.1f*far; Z+=T*a*(.35f+.65f*(qy-LO)/(HI-LO))*far; W+=T*a*(1-far); T*=1-a; if(T<.004f)break; } }
  long i=((long)py*N+px)*4;o[i]=R;o[i+1]=Z;o[i+2]=T;o[i+3]=W; }
 f=fopen(v[13],"wb");fwrite(o,4,(long)N*N*4,f);fclose(f);return 0;}
