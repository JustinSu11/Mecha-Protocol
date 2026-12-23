// An explosion out of the ground, eight moments. Writes light (grey), cover and heat for each, 512 x 512 floats.
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define N 288
#define P 512
static float G[256][3]; static int H[512];
static float D[N][N][N], T[N][N][N], S[N][N];
static float mixf(float a,float b,float t){return a+(b-a)*t;}
static float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static float sm(float a,float b,float x){float t=cl((x-a)/(b-a),0,1);return t*t*(3-2*t);}
static float gr(int h,float x,float y,float z){float*g=G[h&255];return g[0]*x+g[1]*y+g[2]*z;}
static float noise(float x,float y,float z){int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);x-=X;y-=Y;z-=Z;X&=255;Y&=255;Z&=255;
 float u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10),w=z*z*z*(z*(z*6-15)+10);
 int A=H[X]+Y,B=H[(X+1)&255]+Y;int AA=H[A&255]+Z,AB=H[(A+1)&255]+Z,BA=H[B&255]+Z,BB=H[(B+1)&255]+Z;
 return mixf(mixf(mixf(gr(H[AA&255],x,y,z),gr(H[BA&255],x-1,y,z),u),mixf(gr(H[AB&255],x,y-1,z),gr(H[BB&255],x-1,y-1,z),u),v),
  mixf(mixf(gr(H[(AA+1)&255],x,y,z-1),gr(H[(BA+1)&255],x-1,y,z-1),u),mixf(gr(H[(AB+1)&255],x,y-1,z-1),gr(H[(BB+1)&255],x-1,y-1,z-1),u),v),w)*1.5f;}
static float smin(float a,float b,float k){float h=cl(.5f+.5f*(b-a)/k,0,1);return mixf(b,a,h)-k*h*(1-h);}
int main(int c,char**v){int id=atoi(v[1]);srand(7);for(int i=0;i<256;i++){float x,y,z,l;do{x=rand()/(float)RAND_MAX*2-1;y=rand()/(float)RAND_MAX*2-1;z=rand()/(float)RAND_MAX*2-1;l=x*x+y*y+z*z;}while(l>1||l<.01);l=sqrtf(l);G[i][0]=x/l;G[i][1]=y/l;G[i][2]=z/l;H[i]=i;}
 for(int i=255;i>0;i--){int j=rand()%(i+1),t=H[i];H[i]=H[j];H[j]=t;}for(int i=0;i<256;i++)H[256+i]=H[i];
 #define J 84
 float jd[J][5];for(int k=0;k<J;k++){float a=rand()/(float)RAND_MAX*6.2832f,e=.18f+1.25f*powf(rand()/(float)RAND_MAX,.8f);jd[k][0]=cosf(a)*cosf(e);jd[k][1]=sinf(e);jd[k][2]=sinf(a)*cosf(e);jd[k][3]=(.75f+.75f*rand()/(float)RAND_MAX)*(.72f+.42f*sinf(e));jd[k][4]=.6f+.8f*rand()/(float)RAND_MAX;}
 float t=(id+.35f)/8.f; // age, 0 to 1
 // The volume grows with the blast, so the picture always fills its frame. x,z: -1..1, y: -.12..1.88
 float jet=sm(1.05f,.40f,t), hot=powf(1-t,1.1f), er=sm(.42f,1.12f,t);
 float ballY=.50f+.34f*t, ballR=.33f+.20f*t, sk=.60f+.16f*t, skr=.10f+.08f*t;
 #pragma omp parallel for schedule(dynamic,4)
 for(int k=0;k<N;k++)for(int j=0;j<N;j++)for(int i=0;i<N;i++){
  float x=(i+.5f)/N*2-1,y=1.88f-(j+.5f)/N*2,z=(k+.5f)/N*2-1;D[k][j][i]=T[k][j][i]=0;if(y<-.04f)continue;
  float rh=sqrtf(x*x+z*z),r=sqrtf(rh*rh+y*y);
  float b=sqrtf(rh*rh+(y-ballY)*(y-ballY)*.8f)-ballR;
  float st=fmaxf(rh-(.20f+.10f*t+.12f*sm(.35f,0,y)),y-ballY);
  float to=sqrtf((rh-sk)*(rh-sk)+(y-.05f)*(y-.05f))-skr*sm(1.1f,.45f,rh)*(1+.5f*noise(x*3.f+t,z*3.f,4.f));
  float d=smin(smin(b,st,.16f),to,.20f);
  // Jets of earth and fire that shoot out of it.
  if(jet>0)for(int q=0;q<J;q++){float s=x*jd[q][0]+y*jd[q][1]+z*jd[q][2],L=jd[q][3]*(.92f+.35f*t);if(s<=0||s>L)continue;
   float px=x-jd[q][0]*s,py=y-jd[q][1]*s,pz=z-jd[q][2]*s,w=(.092f*jd[q][4]*(1-powf(s/L,.8f))+.006f)*jet;float e=sqrtf(px*px+py*py+pz*pz)-w;d=smin(d,e,.05f);}
  if(d>.24f)continue;
  float f=0,am=1,fr=3.9f,sum=0,ys=y-t*.55f,rs=1; // it rolls upward
  float wx=noise(x*2.1f+5,ys*2.1f,z*2.1f)*.07f,wy=noise(x*2.1f,ys*2.1f+9,z*2.1f)*.07f;
  for(int o=0;o<6;o++){float n=noise((x+wx)*fr*rs+o*17.3f,(ys+wy)*fr*rs,z*fr*rs+o*3.7f);f+=am*(1-fabsf(n)*2.2f);sum+=am;am*=.52f;fr*=2.03f;}
  f/=sum; // near 1 in the round tops, low in the creases
  float jn=sm(.35f,.95f,r)*jet; float dd=d-(f-.44f)*mixf(.36f,.12f,jn);
  float den=cl(-dd/.045f,0,1);
  float n2=noise(x*4.5f,ys*4.5f+3,z*4.5f)*.6f+noise(x*11.f,ys*11.f,z*11.f)*.4f;
  den*=sm(er*1.15f-.35f,er*1.15f+.05f,.5f+n2*.8f+(.45f-cl(r,0,1)*.35f)*(1-er));
  if(den<=0)continue;
  D[k][j][i]=den*sm(-.04f,.10f,y);
  float deep=cl(-d/.22f,0,1.2f);
  T[k][j][i]=cl(hot*2.15f*(.34f+.95f*deep)+(.55f-f)*1.9f*hot-.34f*t-.05f,0,1.4f)*sm(1.35f,.3f,r*(.5f+t));
 }
 // Light from the moon, up and to the right: swept down through the volume.
 static float light[N][N][N];float sh=.55f;
 for(int k=0;k<N;k++)for(int i=0;i<N;i++)S[k][i]=0;
 for(int j=0;j<N;j++){static float Q[N][N];
  #pragma omp parallel for
  for(int k=0;k<N;k++)for(int i=0;i<N;i++){float u=i+sh;int a=(int)u;float w=u-a;int a1=a<N?a:N-1,a2=a+1<N?a+1:N-1,k1=k>0?k-1:0,k2=k<N-1?k+1:k;
   float o=mixf(S[k][a1],S[k][a2],w)*.8f+.1f*(mixf(S[k1][a1],S[k1][a2],w)+mixf(S[k2][a1],S[k2][a2],w));light[k][j][i]=expf(-o*1.0f)*.75f+expf(-o*.22f)*.25f;Q[k][i]=o*.996f+D[k][j][i]*(24.f/N);}
  for(int k=0;k<N;k++)for(int i=0;i<N;i++)S[k][i]=Q[k][i];}
 static float out[3][P][P];
 #pragma omp parallel for
 for(int py=0;py<P;py++)for(int px=0;px<P;px++){float u=(px+.5f)/P*N-.5f,w=(py+.5f)/P*N-.5f;int i=(int)cl(u,0,N-2),j=(int)cl(w,0,N-2);float fx=cl(u-i,0,1),fy=cl(w-j,0,1);
  float tr=1,L=0,Ht=0;
  for(int k=N-1;k>=0&&tr>.004f;k--){
   #define BI(A) mixf(mixf(A[k][j][i],A[k][j][i+1],fx),mixf(A[k][j+1][i],A[k][j+1][i+1],fx),fy)
   float de=BI(D);if(de<.002f)continue;float te=BI(T),li=BI(light);float al=1-expf(-de*46.f/N);
   float em=te*te*1.9f; L+=tr*al*(li*.36f+.03f+em); Ht+=tr*al*sm(.62f,1.15f,te); tr*=1-al;}
  out[0][py][px]=L/fmaxf(1-tr,1e-3f);out[1][py][px]=1-tr;out[2][py][px]=Ht;}
 char nm[64];sprintf(nm,"blast%d.raw",id);FILE*f=fopen(nm,"wb");fwrite(out,4,3*P*P,f);fclose(f);return 0;}
