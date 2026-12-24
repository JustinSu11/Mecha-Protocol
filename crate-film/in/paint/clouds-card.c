// Paints a dawn cloudscape by following light through volumes: a cloud ocean plus hand placed cumulus towers.
// clouds <size> <side> <va.bin> <vb.bin> <out.raw>. Out per pixel: light, alpha, height, haze, rim, transmittance.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#define V 128
static float*A,*B;
static inline float tri(const float*v,float x,float y,float z){x-=floorf(x);y-=floorf(y);z-=floorf(z);x*=V;y*=V;z*=V;int i=(int)x,j=(int)y,k=(int)z;float a=x-i,b=y-j,c=z-k;int m=V-1;i&=m;j&=m;k&=m;int i1=(i+1)&m,j1=(j+1)&m,k1=(k+1)&m;
#define P(i,j,k) v[((k)*V+(j))*V+(i)]
 float q0=(P(i,j,k)*(1-a)+P(i1,j,k)*a)*(1-b)+(P(i,j1,k)*(1-a)+P(i1,j1,k)*a)*b,q1=(P(i,j,k1)*(1-a)+P(i1,j,k1)*a)*(1-b)+(P(i,j1,k1)*(1-a)+P(i1,j1,k1)*a)*b;return q0*(1-c)+q1*c;}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;} static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
typedef struct{float x,y,z,r;}Sph;
typedef struct{float cx,cy,cz,br,s,top,base;int n;Sph p[400];float lx,ly,lz;}Tow;
static Tow TW[24];static int NT=0;
static unsigned RS=12345;static float rnd(){RS=RS*1664525u+1013904223u;return (RS>>8)/16777216.f;}
static void norm3(float*x,float*y,float*z){float l=sqrtf(*x**x+*y**y+*z**z);*x/=l;*y/=l;*z/=l;}
// azimuth (degrees, right of front), distance, top height above the eye, half width
static void tower(float az,float D,float top,float R,unsigned seed){RS=seed*7919u+17;Tow*t=&TW[NT++];float th=az*3.14159265f/180;float x=D*sinf(th),z=-D*cosf(th),rx=cosf(th),rz=sinf(th);
 float base=-4.2f,H=top-base;t->n=0;t->top=top;t->base=base;
 #define ADD(X,Y,Z,Rr) {t->p[t->n++]=(Sph){X,Y,Z,Rr};}
 for(int i=0;i<7;i++){float o=(i-3)/3.f*R*1.5f+(rnd()-.5f)*R*.4f,q=(rnd()-.5f)*R;ADD(x+rx*o-rz*q,base+R*.25f+rnd()*R*.25f,z+rz*o+rx*q,R*(.42f+rnd()*.2f));}
 float lean=(rnd()-.5f)*R*.8f; // the main column: heaps that get smaller upwards
 for(int i=0;i<6;i++){float h=(i+.6f)/6.2f;float r=R*(.68f-.34f*h)*(.9f+rnd()*.25f);float o=lean*h+(rnd()-.5f)*R*.55f,q=(rnd()-.5f)*R*.4f;float yy=base+H*h;if(yy>top-r*1.15f)yy=top-r*1.15f;ADD(x+rx*o-rz*q,yy,z+rz*o+rx*q,r);
   for(int k=0;k<3;k++){float a=rnd()*6.283f,rr=r*(.38f+rnd()*.22f);ADD(x+rx*o-rz*q+cosf(a)*r*.85f,yy+(rnd()-.35f)*r*.9f,z+rz*o+rx*q+sinf(a)*r*.85f,rr);}}
 {float o=-R*.95f*(rnd()<.5f?1:-1);ADD(x+rx*o,base+H*.36f,z+rz*o,R*.42f);ADD(x+rx*o*1.1f,base+H*.5f,z+rz*o*1.1f,R*.27f);}
 int big=t->n; for(int i=0;i<big;i++){Sph m=t->p[i];for(int k=0;k<10&&t->n<398;k++){float ux=rnd()*2-1,uy=rnd()*1.5f-.5f,uz=rnd()*2-1,l=sqrtf(ux*ux+uy*uy+uz*uz)+1e-3f;ux/=l;uy/=l;uz/=l;
   if(ux*x+uz*z>.45f*D){ux=-ux;uz=-uz;} float rr=m.r*(.22f+rnd()*.22f); float yy=m.y+uy*m.r*.92f; if(yy<base+.5f)continue; t->p[t->n++]=(Sph){m.x+ux*m.r*.92f,yy,m.z+uz*m.r*.92f,rr};}}
 float mnx=1e9,mny=1e9,mnz=1e9,mxx=-1e9,mxy=-1e9,mxz=-1e9;for(int i=0;i<t->n;i++){Sph*p=&t->p[i];mnx=fminf(mnx,p->x-p->r);mxx=fmaxf(mxx,p->x+p->r);mny=fminf(mny,p->y-p->r);mxy=fmaxf(mxy,p->y+p->r);mnz=fminf(mnz,p->z-p->r);mxz=fmaxf(mxz,p->z+p->r);}
 t->cx=(mnx+mxx)/2;t->cy=(mny+mxy)/2;t->cz=(mnz+mxz)/2;t->br=0;for(int i=0;i<t->n;i++){Sph*p=&t->p[i];t->br=fmaxf(t->br,sqrtf((p->x-t->cx)*(p->x-t->cx)+(p->y-t->cy)*(p->y-t->cy)+(p->z-t->cz)*(p->z-t->cz))+p->r);}
 t->s=R/4.2f;
 // a painter's light: from the side that faces the middle of the picture, so a lit face shows
 if(fabsf(az)<95){float sg=az<0?1:-1;t->lx=sg*rx*.80f-sinf(th)*.05f;t->ly=.50f;t->lz=sg*rz*.80f+cosf(th)*.05f;} else {t->lx=.35f;t->ly=.55f;t->lz=-.75f;}
 norm3(&t->lx,&t->ly,&t->lz);}
static const float CX=.0931f,CY=.3538f,CZ=-.9307f; // where the moon card hangs
static inline float clearing(float x,float y,float z){if(y<0)return 1;float il=1/sqrtf(x*x+y*y+z*z+1e-6f),c=(x*CX+y*CY+z*CZ)*il;return 1-sm(.891f,.920f,c)*sm(.045f,.10f,y*il);}
static float TM=0;
static inline float billow(float x,float y,float z,int fine){y-=TM;x+=TM*.35f;float n=(tri(A,x*.085f,y*.095f,z*.085f)-.42f)*1.35f+(tri(A,x*.21f+.37f,y*.23f+.11f,z*.21f+.71f)-.42f)*.72f;
 if(fine>0)n+=(tri(B,x*.27f,y*.29f,z*.27f)-.42f)*.38f; if(fine>1)n+=(tri(B,x*.71f+.5f,y*.74f,z*.71f+.2f)-.42f)*.17f+(tri(B,x*1.9f,y*1.9f,z*1.9f)-.42f)*.055f;return n;}

// A lone heap of cloud, seen straight from the front, with see-through edges. card <size> <seed> <wide> <tall> <time> <va> <vb> <out>
static void heap(unsigned seed,float WD,float HT){RS=seed*7919u+17;Tow*t=&TW[NT++];t->n=0;t->base=-3.0f;t->top=-3.0f+HT;
 int m=9; for(int i=0;i<m;i++){float u=(i+.5f)/m*2-1+(rnd()-.5f)*.16f;float env=powf(fmaxf(1-u*u,0),.62f);float r=(.75f+.85f*env)*(.85f+rnd()*.35f);
   float rows=HT*env*(.55f+.6f*rnd()); for(float y=0;y<=rows;y+=r*.85f){float rr=r*(1-.38f*y/(HT+.01f))*(.86f+rnd()*.3f); ADD(u*WD+(rnd()-.5f)*r*.7f,t->base+r*.55f+y,(rnd()-.5f)*2.2f,rr);} }
 int big=t->n; for(int i=0;i<big;i++){Sph q=t->p[i];for(int k=0;k<8&&t->n<398;k++){float ux=rnd()*2-1,uy=rnd()*1.5f-.45f,uz=rnd()*1.3f-.2f,l=sqrtf(ux*ux+uy*uy+uz*uz)+1e-3f;ux/=l;uy/=l;uz/=l;float rr=q.r*(.24f+rnd()*.24f);ADD(q.x+ux*q.r*.92f,fmaxf(q.y+uy*q.r*.92f,t->base+rr*.5f),q.z+uz*q.r*.92f,rr);}}
 t->s=.62f;}
static inline float dens(float x,float y,float z,int fine){Tow*t=&TW[0];float sd=60;for(int k=0;k<t->n;k++){Sph*p=&t->p[k];float ax=x-p->x,ay=y-p->y,az=z-p->z;float m2=sd+p->r+.3f;if(m2<0||ax*ax+ay*ay+az*az>m2*m2)continue;float d=sqrtf(ax*ax+ay*ay+az*az)-p->r;float kk=.16f*t->s,h=cl(.5f+.5f*(sd-d)/kk,0,1);sd=sd+(d-sd)*h-kk*h*(1-h);}
 float amp=t->s;if(sd>2.15f*amp)return -(sd-2.1f*amp);float is=1/(amp*.55f+.45f);float d=sd-billow(x*is+3.1f,y*is,z*is+5.7f,fine)*amp*1.45f+.1f*amp;
 float low=sm(t->base-1.0f,t->base+1.5f,y+.5f*(tri(A,x*.12f,.2f,z*.12f)-.4f)); return cl(-d/(.20f*amp+.05f),0,1)*low;}
int main(int n,char**v){int N=atoi(v[1]);TM=atof(v[5]);A=malloc(4*V*V*V);B=malloc(4*V*V*V);FILE*f=fopen(v[6],"rb");if(fread(A,4,V*V*V,f)==0)return 1;fclose(f);f=fopen(v[7],"rb");if(fread(B,4,V*V*V,f)==0)return 1;fclose(f);
 heap(atoi(v[2]),atof(v[3]),atof(v[4])); float lx=-.45f,ly=.72f,lz=.42f;norm3(&lx,&ly,&lz);float rx=.55f,ry=.35f,rz=-.75f;norm3(&rx,&ry,&rz);
 float*o=calloc((long)N*N*4,4); float E=6.6f;
 #pragma omp parallel for schedule(dynamic,2)
 for(int py=0;py<N;py++)for(int px=0;px<N;px++){float x=((px+.5f)/N*2-1)*E,y=(1-(py+.5f)/N*2)*E;unsigned hs=(px*73856093u)^(py*19349663u);hs=(hs^(hs>>13))*1274126177u;float jit=(hs>>8&0xffff)/65536.f;
  float R=0,T=1,H=0,Q=0,z=5.5f-jit*.06f;for(int s=0;s<900&&z>-5.5f;s++){float d=dens(x,y,z,2);if(d<=.003f){z-=fmaxf(.06f,-d*.9f);continue;}float st=.06f,a=1-expf(-d*8*st),w=T*a;
   if(w>.0015f){float od=0,u=0,ds=.14f;for(int k=0;k<7;k++){float m=u+ds*.5f;od+=fmaxf(dens(x+lx*m,y+ly*m,z+lz*m,k<3?2:1),0)*ds;u+=ds;ds*=1.5f;}
    float L=expf(-od*3.0f)*.66f+expf(-od*.7f)*.34f;float od2=0;u=0;ds=.14f;for(int k=0;k<4;k++){float m=u+ds*.5f;od2+=fmaxf(dens(x+rx*m,y+ry*m,z+rz*m,1),0)*ds;u+=ds;ds*=1.8f;}
    R+=w*L;H+=w*cl((y+3)/(TW[0].top+3),0,1);Q+=w*expf(-od2*4.5f);}
   T*=1-a;if(T<.006f){T=0;break;}z-=st;}
  float al=1-T,in=1/fmaxf(al,1e-4f);long i=((long)py*N+px)*4;o[i]=R*in;o[i+1]=al;o[i+2]=H*in;o[i+3]=Q*in;}
 f=fopen(v[8],"wb");fwrite(o,4,(long)N*N*4,f);fclose(f);return 0;}
