// Draws a black hole the way its own gravity bends the light, for the picture behind the part.
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <omp.h>
typedef struct{float x,y,z;}v3;
static float *tex; static int TR=1024,TT=4096;
static float samp(float r01,float th){ // disc noise, periodic around
  th-=floorf(th); float a=r01*(TR-1), b=th*TT; int i=(int)a,j=(int)b; float fa=a-i,fb=b-j; if(i<0)i=0; if(i>TR-2)i=TR-2; int j1=(j+1)%TT; j%=TT;
  return (tex[i*TT+j]*(1-fb)+tex[i*TT+j1]*fb)*(1-fa)+(tex[(i+1)*TT+j]*(1-fb)+tex[(i+1)*TT+j1]*fb)*fa;}
static float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
static float smooth(float a,float b,float x){x=clampf((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static void ramp(float q,float*c){ // 0 outside .. 1 inside
  static const float K[7][4]={{0,.10,.03,.30},{.22,.36,.07,.62},{.42,.85,.16,.45},{.6,1.0,.36,.12},{.76,1.0,.66,.26},{.9,1.0,.90,.70},{1.0,.96,.97,1.0}};
  q=clampf(q,0,1); int i=0; while(i<5&&q>K[i+1][0])i++; float t=(q-K[i][0])/(K[i+1][0]-K[i][0]); t=clampf(t,0,1);
  for(int k=0;k<3;k++)c[k]=K[i][k+1]*(1-t)+K[i+1][k+1]*t;}
int main(int n,char**v){
  int W=atoi(v[1]),H=atoi(v[2]); float tilt=atof(v[3])*M_PI/180, D=atof(v[4]), fov=atof(v[5]), roll=atof(v[6])*M_PI/180, phase=atof(v[7]); int S=3;
  tex=malloc(4L*TR*TT); FILE*f=fopen(v[8],"rb"); if(fread(tex,4,(long)TR*TT,f)!=(size_t)TR*TT)return 1; fclose(f);
  float*out=calloc((long)W*H*4,4); const float IN=2.7f,OUT=13.5f;
  v3 e={0,D*sinf(tilt),-D*cosf(tilt)}; v3 fw={0,-sinf(tilt),cosf(tilt)}, rt={1,0,0}, up={0,cosf(tilt),sinf(tilt)};
  float cr=cosf(roll),sr=sinf(roll), k=tanf(fov*M_PI/360);
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    float A[4]={0,0,0,0};
    for(int s=0;s<S*S;s++){
      float px=((x+(s%S+.5f)/S)/W*2-1)*k, py=-((y+(s/S+.5f)/S)/H*2-1)*k*H/W;
      float qx=px*cr-py*sr,qy=px*sr+py*cr;
      v3 d={fw.x+rt.x*qx+up.x*qy,fw.y+rt.y*qx+up.y*qy,fw.z+rt.z*qx+up.z*qy}; float l=1/sqrtf(d.x*d.x+d.y*d.y+d.z*d.z); d.x*=l;d.y*=l;d.z*=l;
      v3 p=e; float hx=p.y*d.z-p.z*d.y,hy=p.z*d.x-p.x*d.z,hz=p.x*d.y-p.y*d.x,h2=hx*hx+hy*hy+hz*hz;
      float C[3]={0,0,0},T=1,minr=1e9; int fell=0;
      for(int it=0;it<900;it++){
        float r2=p.x*p.x+p.y*p.y+p.z*p.z,r=sqrtf(r2); if(r<minr)minr=r; if(r<1.0f){fell=1;break;} if(r>D*1.6f&&p.x*d.x+p.y*d.y+p.z*d.z>0)break;
        float dt=clampf(r*0.045f,0.02f,0.6f); if(fabsf(p.y)<0.6f&&r<OUT+1)dt=fminf(dt,0.12f);
        float g=-1.5f*h2/(r2*r2*r); d.x+=p.x*g*dt;d.y+=p.y*g*dt;d.z+=p.z*g*dt; v3 o=p; p.x+=d.x*dt;p.y+=d.y*dt;p.z+=d.z*dt;
        // a thin glowing haze over the disc
        float rc=sqrtf(p.x*p.x+p.z*p.z);
        if(rc>IN&&rc<OUT){ float hgt=0.05f*rc; float den=expf(-p.y*p.y/(hgt*hgt))*smooth(OUT,OUT*.5f,rc)*smooth(IN,IN*1.2f,rc);
          if(den>0.01f){ float q=(rc-IN)/(OUT-IN),c[3]; ramp(powf(1-q,1.9f)*.86f,c); float m=den*dt*.05f*T; for(int i=0;i<3;i++)C[i]+=c[i]*m*(1.2f+2.5f*(1-q)); }}
        if((o.y>0)!=(p.y>0)){
          float t=o.y/(o.y-p.y),cx=o.x+(p.x-o.x)*t,cz=o.z+(p.z-o.z)*t,R=sqrtf(cx*cx+cz*cz);
          if(R>IN&&R<OUT){ float q=(R-IN)/(OUT-IN), th=atan2f(cz,cx)/(2*M_PI);
            float w=th+phase+1.25f*powf(R/IN,-0.8f)*2.2f; float N=samp(q,w), N2=samp(fmodf(q*3.1f+.17f,1),w*3+.3f);
            float den=smooth(0,.05,q)*powf(1-q,1.25f); float str=clampf(N*1.25f+.35f*(N2-.5f),0,1); str=str*str*(3-2*str); str=powf(str,1.25f);
            float al=clampf(den*(.06f+1.55f*str),0,1); float vel=sqrtf(.5f/(R-1)); // Doppler: one side comes toward us
            float tx=-cz/R,tz=cx/R; float inv=1/sqrtf(d.x*d.x+d.y*d.y+d.z*d.z); float mu=-(tx*d.x+tz*d.z)*inv*vel*.8f; float dop=sqrtf(1-vel*vel*.64f)/(1-mu); float bm=dop*dop*dop;
            float c[3]; ramp(powf(1-q,1.7f)*.80f+.22f*(str-.45f)+.10f*(dop-1),c); float b=(.30f+1.75f*powf(1-q,2.2f)+.8f*str*str)*powf(bm,.8f);
            for(int i=0;i<3;i++)C[i]+=c[i]*b*al*T; T*=1-al*.93f; if(T<.01f)break; }}
      }
      float glow=0; if(!fell){ glow=.55f*expf(-fabsf(minr-1.55f)*9.f)+.10f*expf(-(minr-1.5f)*1.1f); } // the ring of light right around it
      C[0]+=T*glow*1.0f;C[1]+=T*glow*.80f;C[2]+=T*glow*.9f;
      float a=fell?1:1-T; float mx=fmaxf(C[0],fmaxf(C[1],C[2])); a=clampf(fmaxf(a,mx),0,1);
      A[0]+=C[0];A[1]+=C[1];A[2]+=C[2];A[3]+=a; }
    for(int i=0;i<4;i++)out[((long)y*W+x)*4+i]=A[i]/(S*S);
  }
  f=fopen(v[9],"wb"); fwrite(out,4,(long)W*H*4,f); fclose(f); return 0;}
