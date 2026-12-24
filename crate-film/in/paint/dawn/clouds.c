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
static inline float billow(float x,float y,float z,int fine){float n=(tri(A,x*.085f,y*.095f,z*.085f)-.42f)*1.35f+(tri(A,x*.21f+.37f,y*.23f+.11f,z*.21f+.71f)-.42f)*.72f;
 if(fine>0)n+=(tri(B,x*.27f,y*.29f,z*.27f)-.42f)*.38f; if(fine>1)n+=(tri(B,x*.71f+.5f,y*.74f,z*.71f+.2f)-.42f)*.17f+(tri(B,x*1.9f,y*1.9f,z*1.9f)-.42f)*.055f;return n;}
#define OTOP -.4f
static inline float oceanTop(float x,float z){float a=tri(A,x*.021f+.13f,.31f,z*.021f+.57f),b=tri(A,x*.063f+.7f,.77f,z*.063f);float r=sqrtf(x*x+z*z);
 float t=-5.2f+2.6f*sm(.22f,.85f,a)+1.3f*b;return t-(1-sm(3,11,r))*1.0f;}
// density at a point; *who is the tower (or -1 for the ocean), *bound how far the ray may jump when empty
static inline float dens(float x,float y,float z,int fine,int*who,float*hh,float*bound){float best=0;float bd=1e9f;*who=-1;*hh=0;
 if(y<OTOP){float top=oceanTop(x,z);float sd=(y-top)*.8f;
   if(sd<1.0f){float d=sd-billow(x*1.15f,y*1.15f,z*1.15f,fine)*.95f;float q=cl(-d/.17f,0,1);if(q>0){best=q;*hh=cl((y-top+1.6f)/2.4f,0,1);} bd=fminf(bd,0);} else bd=fminf(bd,(sd-1.0f)*.7f+.05f);
   } else bd=fminf(bd,y-OTOP+.05f);
 for(int i=0;i<NT;i++){Tow*t=&TW[i];float dx=x-t->cx,dy=y-t->cy,dz=z-t->cz;float o=sqrtf(dx*dx+dy*dy+dz*dz)-t->br-2.1f*t->s;if(o>0){bd=fminf(bd,o);continue;}
   float sd=60.f;for(int k=0;k<t->n;k++){Sph*p=&t->p[k];float ax=x-p->x,ay=y-p->y,az=z-p->z;float m2=sd+p->r+.3f; if(m2<0||ax*ax+ay*ay+az*az>m2*m2)continue;float d=sqrtf(ax*ax+ay*ay+az*az)-p->r;
     float kk=.16f*t->s,h=cl(.5f+.5f*(sd-d)/kk,0,1);sd=sd+(d-sd)*h-kk*h*(1-h);}
   float amp=t->s;if(sd>2.15f*amp){bd=fminf(bd,sd-2.1f*amp);continue;} bd=fminf(bd,0);
   float is=1/(amp*.55f+.45f);float d=sd-billow(x*is+i*.173f,y*is,z*is+i*.291f,fine)*amp*1.45f+.1f*amp;
   float q=cl(-d/(.16f*amp+.05f),0,1)*sm(t->base-.2f,t->base+1.6f,y);if(q>best){best=q;*who=i;*hh=cl((y-t->base)/(t->top-t->base),0,1);}}
 *bound=bd; if(best>0)best*=clearing(x,y,z); return best;}
int main(int n,char**v){int N=atoi(v[1]);int side=atoi(v[2]);
 A=malloc(4*V*V*V);B=malloc(4*V*V*V);FILE*f=fopen(v[3],"rb");if(fread(A,4,V*V*V,f)==0)return 1;fclose(f);f=fopen(v[4],"rb");if(fread(B,4,V*V*V,f)==0)return 1;fclose(f);
 //     az    dist top   half width
 //     az  dist  top  half width
 tower(-47, 42,17.5f,6.0f,3); tower(-67, 58,14.0f,6.5f,8); tower( 51, 40,20.0f,5.6f,5); tower( 70, 55,12.0f,6.5f,11);
 tower(-27, 70, 7.0f,5.5f,2); tower( 33, 75, 9.0f,6.0f,13); tower(-9, 100, 5.0f,6.5f,21); tower(17, 118, 4.2f,7.5f,23); tower(-17,135, 4.5f,8.0f,25);
 tower(-105,40,17.0f,5.0f,4); tower(103,46,20.0f,5.5f,6); tower(140,38,13.0f,4.5f,9); tower(-145,48,23.0f,6.0f,12); tower(178,66,13.0f,5.5f,17);
 float sx=.42f,sy=.2305f,sz=-1;norm3(&sx,&sy,&sz); float ox=.42f,oy=.36f,oz=-.9f;norm3(&ox,&oy,&oz);
 float*o=calloc((long)N*N*6,4);
 #pragma omp parallel for schedule(dynamic,2)
 for(int py=0;py<N;py++)for(int px=0;px<N;px++){float X=(px+.5f)/N*2-1,Y=1-(py+.5f)/N*2,x,y,z;
  switch(side){case 0:x=X;y=Y;z=-1;break;case 1:x=-X;y=Y;z=1;break;case 2:x=1;y=Y;z=X;break;case 3:x=-1;y=Y;z=-X;break;case 4:x=X;y=1;z=Y;break;default:x=X;y=-1;z=-Y;}
  float l=1/sqrtf(x*x+y*y+z*z);x*=l;y*=l;z*=l; float mu=x*sx+y*sy+z*sz;
  float R=0,T=1,H=0,W=0,Q=0; unsigned hs=(px*73856093u)^(py*19349663u)^(side*83492791u); hs=(hs^(hs>>13))*1274126177u; float jit=(hs>>8&0xffff)/65536.f;
  float t=1.5f+jit*.1f;
  for(int s=0;s<1600&&t<150;s++){float qx=x*t,qy=y*t,qz=z*t,hh,bound;int who;
   if(qy>26&&y>0)break; if(qy>OTOP&&t>100)break;
   float step=fmaxf(.05f,.0038f*t);
   float d=dens(qx,qy,qz,t<70?2:1,&who,&hh,&bound);
   if(d<=.003f){ t+=fmaxf(step*(1+jit*.1f),bound*.9f); continue;}
   float lx=ox,ly=oy,lz=oz;if(who>=0){lx=TW[who].lx;ly=TW[who].ly;lz=TW[who].lz;}
   float a=1-expf(-d*9*step); float w=T*a;
   if(w>.0015f){float od=0,u=0,ds=.16f,b2,h2;int w2;for(int k=0;k<7;k++){float m=u+ds*.5f;od+=dens(qx+lx*m,qy+ly*m,qz+lz*m,k<3?2:1,&w2,&h2,&b2)*ds;u+=ds;ds*=1.55f;}
     float L=expf(-od*3.2f)*.68f+expf(-od*.75f)*.32f;
     float rim=0; if(mu>.3f){float od2=0;u=0;ds=.14f;for(int k=0;k<4;k++){float m=u+ds*.5f;od2+=dens(qx+sx*m,qy+sy*m,qz+sz*m,1,&w2,&h2,&b2)*ds;u+=ds;ds*=1.8f;} rim=expf(-od2*5.5f)*powf(mu,5);}
     float hz=1-expf(-fmaxf(t-15,0)/120);
     R+=w*L;H+=w*hh;W+=w*hz;Q+=w*rim;}
   T*=1-a; if(T<.006f){T=0;break;} t+=step; }
  float al=1-T,in=1/fmaxf(R>0||H>0||W>0?al:1,1e-4f); long i=((long)py*N+px)*6;
  o[i]=R*in;o[i+1]=al;o[i+2]=H*in;o[i+3]=W*in;o[i+4]=Q*in;o[i+5]=T; }
 f=fopen(v[5],"wb");fwrite(o,4,(long)N*N*6,f);fclose(f);return 0;}
