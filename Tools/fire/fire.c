// fire.c: a small combustion solver. Fuel leaves the bed, burns where it is hot, the heat drives the air, soot glows until it cools into smoke.
// usage: fire <scene> <outdir>   writes one float frame (NY*2 x NX*2 x 6: light, heat*light, smoke, vx, vy, w) per output step
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <omp.h>
static int NX,NY,NZ; static size_t N; 
#define ID(x,y,z) ((size_t)(z)*NY*NX+(size_t)(y)*NX+(x))
typedef float* F; static F al(){ return (F)calloc(N,4); }
static inline float cl(float a,float b,float c){ return a<b?b:a>c?c:a; }
static F u,v,w,u0,v0,w0,T,Y,S,K,t1,t2,t3,p,dv,cx,cy,cz,cm;
static inline float tri(const F a,float x,float y,float z){ x=cl(x,0,NX-1.001f); y=cl(y,0,NY-1.001f); z=cl(z,0,NZ-1.001f); int i=(int)x,j=(int)y,k=(int)z; float fx=x-i,fy=y-j,fz=z-k; const float*q=a+ID(i,j,k); size_t sy=NX,sz=(size_t)NX*NY; float a0=q[0]+(q[1]-q[0])*fx,a1=q[sy]+(q[sy+1]-q[sy])*fx,b0=q[sz]+(q[sz+1]-q[sz])*fx,b1=q[sz+sy]+(q[sz+sy+1]-q[sz+sy])*fx; float c0=a0+(a1-a0)*fy,c1=b0+(b1-b0)*fy; return c0+(c1-c0)*fz; }
static inline void lim(const F a,float x,float y,float z,float*lo,float*hi){ x=cl(x,0,NX-1.001f); y=cl(y,0,NY-1.001f); z=cl(z,0,NZ-1.001f); int i=(int)x,j=(int)y,k=(int)z; const float*q=a+ID(i,j,k); size_t sy=NX,sz=(size_t)NX*NY; float m=q[0],M=q[0]; size_t o[7]={1,sy,sy+1,sz,sz+1,sz+sy,sz+sy+1}; for(int n=0;n<7;n++){ float s=q[o[n]]; if(s<m)m=s; if(s>M)M=s; } *lo=m;*hi=M; }
// faces: u at x-1/2, v at y-1/2, w at z-1/2
static inline void vel(float x,float y,float z,float*a,float*b,float*c){ *a=tri(u0,x+.5f,y,z); *b=tri(v0,x,y+.5f,z); *c=tri(w0,x,y,z+.5f); }
static void adv(F q,F tmp,F tmp2,float ox,float oy,float oz,float dt,int mac){
 #pragma omp parallel for schedule(static)
 for(int k=0;k<NZ;k++) for(int j=0;j<NY;j++) for(int i=0;i<NX;i++){ float x=i+ox,y=j+oy,z=k+oz,a,b,c; vel(x,y,z,&a,&b,&c); vel(x-.5f*dt*a,y-.5f*dt*b,z-.5f*dt*c,&a,&b,&c); tmp[ID(i,j,k)]=tri(q,i-dt*a,j-dt*b,k-dt*c); }
 if(!mac){ memcpy(q,tmp,N*4); return; }
 #pragma omp parallel for schedule(static)
 for(int k=0;k<NZ;k++) for(int j=0;j<NY;j++) for(int i=0;i<NX;i++){ float x=i+ox,y=j+oy,z=k+oz,a,b,c; vel(x,y,z,&a,&b,&c); float a2,b2,c2; vel(x+.5f*dt*a,y+.5f*dt*b,z+.5f*dt*c,&a2,&b2,&c2); float back=tri(tmp,i+dt*a2,j+dt*b2,k+dt*c2); vel(x-.5f*dt*a,y-.5f*dt*b,z-.5f*dt*c,&a2,&b2,&c2); float lo,hi; lim(q,i-dt*a2,j-dt*b2,k-dt*c2,&lo,&hi); size_t d=ID(i,j,k); float r=tmp[d]+.5f*(q[d]-back); tmp2[d]=r<lo||r>hi?tmp[d]:r; }
 memcpy(q,tmp2,N*4); }
static void project(int it,int floor_){ 
 #pragma omp parallel for
 for(int k=0;k<NZ;k++) for(int j=0;j<NY;j++) for(int i=0;i<NX;i++){ size_t d=ID(i,j,k); float a=i<NX-1?u[d+1]:u[d],b=j<NY-1?v[d+NX]:v[d],c=k<NZ-1?w[d+(size_t)NX*NY]:w[d]; float vb=(j==0&&floor_)?0:v[d]; dv[d]=(a-u[d])+(b-vb)+(c-w[d])-dv[d]; }
 size_t sz=(size_t)NX*NY; float om=1.86f;
 for(int n=0;n<it;n++) for(int rb=0;rb<2;rb++){
  #pragma omp parallel for
  for(int k=0;k<NZ;k++) for(int j=0;j<NY;j++) for(int i=(j+k+rb)&1;i<NX;i+=2){ size_t d=ID(i,j,k); float s=0; s+=i>0?p[d-1]:0; s+=i<NX-1?p[d+1]:0; float g=6; if(j>0) s+=p[d-NX]; else if(floor_) g=5; s+=j<NY-1?p[d+NX]:0; s+=k>0?p[d-sz]:0; s+=k<NZ-1?p[d+sz]:0; p[d]+=om*((s-dv[d])/g-p[d]); } }
 #pragma omp parallel for
 for(int k=0;k<NZ;k++) for(int j=0;j<NY;j++) for(int i=0;i<NX;i++){ size_t d=ID(i,j,k); u[d]-=p[d]-(i>0?p[d-1]:0); if(j>0) v[d]-=p[d]-p[d-NX]; else if(floor_) v[d]=0; else v[d]-=p[d]; w[d]-=p[d]-(k>0?p[d-sz]:0); } }
static float h3(int x,int y,int z){ unsigned n=x*374761393u+y*668265263u+z*2147483647u*7u; n=(n^(n>>13))*1274126177u; return ((n^(n>>16))&0xffffff)/16777215.f; }
static float ns(float x,float y,float z){ int i=floorf(x),j=floorf(y),k=floorf(z); float a=x-i,b=y-j,c=z-k; a=a*a*(3-2*a); b=b*b*(3-2*b); c=c*c*(3-2*c); float r=0; for(int n=0;n<8;n++){ int q=n&1,s=(n>>1)&1,t=n>>2; r+=h3(i+q,j+s,k+t)*(q?a:1-a)*(s?b:1-b)*(t?c:1-c); } return r; }
static float fb(float x,float y,float z){ return ns(x,y,z)*.55f+ns(x*2.1f+5,y*2.1f,z*2.1f)*.3f+ns(x*4.3f,y*4.3f+9,z*4.3f)*.15f; }
int main(int c,char**a){ char*sc=a[1],*out=a[2]; int mode=!strcmp(sc,"camp")?0:!strcmp(sc,"wide")?1:!strcmp(sc,"ball")?2:3; int frames=64,sub=2,pre=70; float dt=.55f,buoy=.105f,conf=.42f,cool=.020f,kr=.115f,heat=2.3f;
 if(mode==0){ NX=104;NY=224;NZ=88; } if(mode==1){ NX=240;NY=128;NZ=64; buoy=.095f; } if(mode==2){ NX=144;NY=144;NZ=128; pre=0; sub=2; buoy=.058f; cool=.027f; dt=.5f; conf=.75f; kr=.055f; heat=1.1f; } if(mode==3){ NX=128;NY=128;NZ=112; pre=0; sub=3; buoy=.034f; dt=.55f; conf=.62f; }
 if(c>3) frames=atoi(a[3]); int loop=mode<2; int tot=pre+frames+(loop?16:0); N=(size_t)NX*NY*NZ; F*all[]={&u,&v,&w,&u0,&v0,&w0,&T,&Y,&S,&K,&t1,&t2,&t3,&p,&dv,&cx,&cy,&cz,&cm}; for(int i=0;i<19;i++) *all[i]=al(); size_t sz=(size_t)NX*NY; float time=0;
 if(mode>=2){ // a ball of fuel, or of smoke, with a push
  #pragma omp parallel for
  for(int k=0;k<NZ;k++) for(int j=0;j<NY;j++) for(int i=0;i<NX;i++){ float x=i-NX*.5f,y=j-NY*(mode==2?.34f:.40f),z=k-NZ*.5f; float r=sqrtf(x*x+y*y+z*z); float n=fb(i*.085f+3,j*.085f,k*.085f)-.5f; float R=(mode==2?15:21)+n*(mode==2?22:26); float q=cl((R-r)/3.f,0,1); size_t d=ID(i,j,k); if(mode==2){ Y[d]=q*2.6f; T[d]=q*.9f; } else S[d]=0,K[d]=q; float m=1/(r+1); float pw=(mode==2?4.2f:3.0f)*exp(-r*r/(mode==2?900.f:1100.f)); u[d]+=x*m*pw*(1+n*2); v[d]+=(y*m+.35f)*pw*(1+n*2); w[d]+=z*m*pw*(1+n*2); } }
 float*im=(float*)malloc((size_t)NX*NY*4*6*4); int fr=0;
 for(int f=0;f<tot;f++){ for(int s=0;s<sub;s++){ time+=dt; memset(dv,0,N*4);
   if(loop){ int by=3;
    #pragma omp parallel for
    for(int k=0;k<NZ;k++) for(int j=0;j<by+3;j++) for(int i=0;i<NX;i++){ float x=(i-NX*.5f),z=(k-NZ*.5f); float q; if(mode==0){ float r=sqrtf(x*x+z*z*1.15f); float n=fb(i*.16f,time*.060f,k*.16f); q=cl((23.f*(.52f+.95f*n)-r)/4.f,0,1)*cl((n-.25f)*4.f,0,1); } else { float n=fb(i*.085f,time*.050f,k*.13f); float e=cl((NX*.5f-16-fabsf(x))/12.f,0,1); q=cl((15.f*(.35f+1.15f*n)-fabsf(z))/3.5f,0,1)*cl((n-.36f)*5.f,0,1)*e; } size_t d=ID(i,j,k); if(q>0){ Y[d]=fmaxf(Y[d],q*.95f); T[d]=fmaxf(T[d],q*.62f); v[d]=fmaxf(v[d],q*.55f); } } }
   // burning, cooling, soot, and what the heat does to the air
   #pragma omp parallel for
   for(size_t d=0;d<N;d++){ float y=Y[d],t=T[d]; float hot=cl((t-.18f)*3.f,0,1); float r=fminf(y,kr*dt*hot*(.35f+y)); Y[d]=y-r; t+=r*heat; S[d]+=r*2.2f; dv[d]=r*(mode==2?1.9f:.55f); float t2_=t*t; t-=dt*cool*(t2_*t2_*.9f+t*.32f); if(t<0)t=0; T[d]=t; float ox=dt*(.030f+.055f*cl(t-.5f,0,1)); float lost=S[d]*ox; S[d]-=lost; K[d]+=lost*.35f*cl(1.1f-t,0,1); K[d]*=1-dt*(mode==3?.0075f:.004f); }
   #pragma omp parallel for
   for(int k=0;k<NZ;k++) for(int j=1;j<NY;j++) for(int i=0;i<NX;i++){ size_t d=ID(i,j,k); v[d]+=dt*buoy*(.5f*(T[d]+T[d-NX]))*(mode==3?0:1)+(mode==3?dt*buoy*.5f*(K[d]+K[d-NX]):0); }
   // keep the small eddies alive
   #pragma omp parallel for
   for(int k=1;k<NZ-1;k++) for(int j=1;j<NY-1;j++) for(int i=1;i<NX-1;i++){ size_t d=ID(i,j,k); float a1=.5f*((w[d+NX]-w[d-NX])-(v[d+sz]-v[d-sz])),b1=.5f*((u[d+sz]-u[d-sz])-(w[d+1]-w[d-1])),c1=.5f*((v[d+1]-v[d-1])-(u[d+NX]-u[d-NX])); cx[d]=a1;cy[d]=b1;cz[d]=c1; cm[d]=sqrtf(a1*a1+b1*b1+c1*c1); }
   #pragma omp parallel for
   for(int k=2;k<NZ-2;k++) for(int j=2;j<NY-2;j++) for(int i=2;i<NX-2;i++){ size_t d=ID(i,j,k); float gx=cm[d+1]-cm[d-1],gy=cm[d+NX]-cm[d-NX],gz=cm[d+sz]-cm[d-sz]; float m=1/(sqrtf(gx*gx+gy*gy+gz*gz)+1e-4f); gx*=m;gy*=m;gz*=m; float e=conf*dt*cl(T[d]*1.6f+K[d]+S[d],.05f,1); u[d]+=e*(gy*cz[d]-gz*cy[d]); v[d]+=e*(gz*cx[d]-gx*cz[d]); w[d]+=e*(gx*cy[d]-gy*cx[d]); }
   if(loop){ // the air of a room is never still
    #pragma omp parallel for
    for(int k=0;k<NZ;k++) for(int j=0;j<NY;j++) for(int i=0;i<NX;i++){ if((i|j|k)&0) continue; size_t d=ID(i,j,k); if(T[d]<.05f) continue; float n=ns(i*.05f,j*.05f-time*.05f,k*.05f+time*.02f)-.5f,n2=ns(i*.05f+31,j*.05f-time*.05f,k*.05f)-.5f; u[d]+=dt*.075f*n; w[d]+=dt*.075f*n2; } }
   project(mode==3?26:32,1); memcpy(u0,u,N*4);memcpy(v0,v,N*4);memcpy(w0,w,N*4);
   adv(T,t1,t2,0,0,0,dt,1); adv(Y,t1,t2,0,0,0,dt,1); adv(S,t1,t2,0,0,0,dt,1); adv(K,t1,t2,0,0,0,dt,1); adv(u,t1,t2,-.5f,0,0,dt,1); adv(v,t1,t2,0,-.5f,0,dt,1); adv(w,t1,t2,0,0,-.5f,dt,1);
   #pragma omp parallel for
   for(int k=0;k<NZ;k++) for(int j=0;j<NY;j++) for(int i=0;i<NX;i++){ int e=i<k?i:k; int e2=NX-1-i<NZ-1-k?NX-1-i:NZ-1-k; if(e2<e)e=e2; if(NY-1-j<e)e=NY-1-j; if(e<6){ float q=1-(6-e)*.05f; size_t d=ID(i,j,k); T[d]*=q;Y[d]*=q;S[d]*=q;K[d]*=q; } } }
  if(f<pre) continue; int W=NX*2,H=NY*2;
  #pragma omp parallel for schedule(dynamic,4)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++){ float x=(i-.5f)*.5f,y=(j-.5f)*.5f; float L=0,TL=0,tr=1,V1=0,V2=0,WW=0,D=0; for(float z=.5f;z<NZ-1;z+=1){ float t=tri(T,x,y,z),so=tri(S,x,y,z),kk=tri(K,x,y,z); if(so<.002f&&kk<.002f) continue; float g=cl(t-.22f,0,3); float e=so*g*g*(1.1f+g); L+=e*tr; TL+=e*tr*t; float wt=e+kk*.3f; V1+=wt*tri(u,x+.5f,y,z); V2+=wt*tri(v,x,y+.5f,z); WW+=wt; D+=kk; tr*=exp(-(so*(mode==2?.11f:.020f)+kk*(mode==2?.07f:.030f))); } float*q=im+((size_t)(H-1-j)*W+i)*6; q[0]=L;q[1]=TL;q[2]=D;q[3]=V1;q[4]=V2;q[5]=WW; }
  if(mode==3){ // smoke is lit from six sides, one at a time
   static F li[6]; if(!li[0]) for(int q=0;q<6;q++) li[q]=al(); float ka=.115f;
   #pragma omp parallel for
   for(int ax=0;ax<3;ax++){ int n[3]={NX,NY,NZ}; size_t st[3]={1,NX,sz}; int b=(ax+1)%3,e=(ax+2)%3; for(int q=0;q<n[b];q++) for(int r=0;r<n[e];r++){ size_t d0=q*st[b]+r*st[e]; float tr=1; for(int s=0;s<n[ax];s++){ size_t d=d0+s*st[ax]; tr*=exp(-ka*K[d]*.5f); li[ax*2+1][d]=tr; tr*=exp(-ka*K[d]*.5f); } tr=1; for(int s=n[ax]-1;s>=0;s--){ size_t d=d0+s*st[ax]; tr*=exp(-ka*K[d]*.5f); li[ax*2][d]=tr; tr*=exp(-ka*K[d]*.5f); } } }
   char fn2[256]; sprintf(fn2,"%s/%03d.six",out,fr); FILE*g=fopen(fn2,"wb"); float*s6=(float*)malloc((size_t)W*H*7*4);
   #pragma omp parallel for schedule(dynamic,4)
   for(int j=0;j<H;j++) for(int i=0;i<W;i++){ float x=(i-.5f)*.5f,y=(j-.5f)*.5f,tr=1,A[6]={0}; for(float z=.5f;z<NZ-1;z+=1){ float kk=tri(K,x,y,z); if(kk<.002f) continue; float al_=1-exp(-ka*1.5f*kk); for(int q=0;q<6;q++) A[q]+=tr*al_*powf(tri(li[q],x,y,z),.62f); tr*=1-al_; } float*q=s6+((size_t)(H-1-j)*W+i)*7; for(int n=0;n<6;n++) q[n]=A[n]; q[6]=1-tr; }
   fwrite(s6,4,(size_t)W*H*7,g); fclose(g); free(s6); }
  char fn[256]; sprintf(fn,"%s/%03d.raw",out,fr++); FILE*g=fopen(fn,"wb"); fwrite(im,4,(size_t)W*H*6,g); fclose(g); if(fr%8==1){ float mt=0,mv=0; for(size_t d=0;d<N;d++){ if(T[d]>mt)mt=T[d]; if(fabsf(v[d])>mv)mv=fabsf(v[d]); } printf("%s %d T %.2f v %.2f\n",sc,fr,mt,mv); fflush(stdout); } }
 FILE*g; char fn[256]; sprintf(fn,"%s/size.txt",out); g=fopen(fn,"w"); fprintf(g,"%d %d %d\n",NX*2,NY*2,fr); fclose(g); return 0; }
