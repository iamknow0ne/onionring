#ifndef GLOAM_SURF
#define GLOAM_SURF
#ifdef SHADERGRAPH_PREVIEW
#define GPRE 1
#else
#define GPRE 0
#endif
float4 _GWind,_GTrailP,_GClimate,_GPush[4],_GRing; // climate: x snow, y wet, z time, w ember; ring: xz centre, z radius, w strength
float4 _GIsland; // x size, y origin
float4 _GPressP,_GRipP,_GSunD; // the pressed ground and the moving water round the hero: centre, width, texel; towards the sun, w its strength
#if !GPRE
TEXTURE2D_ARRAY(_GTAlb); TEXTURE2D_ARRAY(_GTNor); TEXTURE2D_ARRAY(_GTMsk);
TEXTURE2D(_GCtl0); TEXTURE2D(_GCtl1); TEXTURE2D(_GAux); TEXTURE2D(_GTrail); TEXTURE2D(_GTrail2); TEXTURE2D(_GPress); TEXTURE2D(_GRip); TEXTURE2D(_GSkyVis); float _GSkyK;
SAMPLER(gloam_trilinear_repeat_aniso8_sampler); SAMPLER(gloam_linear_clamp_sampler);
#define SREP gloam_trilinear_repeat_aniso8_sampler
#define SCLA gloam_linear_clamp_sampler
#endif
float gh2(float2 p){ float3 q=frac(float3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
float gn2(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(gh2(i),gh2(i+float2(1,0)),f.x),lerp(gh2(i+float2(0,1)),gh2(i+1),f.x),f.y); }
float gf2(float2 p){ return gn2(p)*.5+gn2(p*2.03+7.1)*.27+gn2(p*4.1+3.7)*.15+gn2(p*8.3+1.3)*.08; }
float3 gun(float4 n,float s){ // DXT5nm / BC5 / RGB
    float3 r; n.a*=n.r; r.xy=(n.ag*2-1); r.z=sqrt(saturate(1-dot(r.xy,r.xy))); r.xy*=s; return normalize(r+float3(0,0,1e-4)); }
#if !GPRE
// open sky at this spot: r what the hills leave, g what the crowns and walls take, b height of the ground
float gsky(float3 P){ float4 w=SAMPLE_TEXTURE2D_LOD(_GSkyVis,SCLA,(P.xz-_GIsland.y)/_GIsland.x,0); float h=max(P.y-w.b,0); float a=lerp(w.r*w.r,1,saturate(h/28)); a*=1-w.g*.78*saturate(1-h/12); return lerp(1,a,_GSkyK); }
float4 gtrail(float3 p){ float2 u=(p.xz-_GTrailP.xy)/max(_GTrailP.z,1)+.5; float2 e=smoothstep(.5,.44,abs(u-.5)); return SAMPLE_TEXTURE2D_LOD(_GTrail,SCLA,u,0)*e.x*e.y; }
// the ground as it has been trodden: r depth, g loose snow, b melt, a churned. Fine close by, the coarse map further out
float gwin(float2 p,float4 w){ float2 q=abs((p-w.xy)/max(w.z,1)); float2 e=smoothstep(.5,.455,q); return w.z>0?e.x*e.y:0; }
float4 gpress(float3 p){ float k=gwin(p.xz,_GPressP); float4 c=0; [branch] if(k>0) c=SAMPLE_TEXTURE2D_LOD(_GPress,SCLA,(p.xz-_GPressP.xy)/_GPressP.z+.5,0)*k; [branch] if(k<1) c.r=max(c.r,gtrail(p).r*(1-k)); return c; }
float gdent(float2 p,float2 K){ float4 c=SAMPLE_TEXTURE2D_LOD(_GPress,SCLA,(p-_GPressP.xy)/_GPressP.z+.5,0); return c.g*K.y-c.r*K.x; } // height in metres
// slope of the water's surface, and foam
float3 grip(float2 p){ float k=gwin(p,_GRipP); [branch] if(k<=0) return 0; float2 u=(p-_GRipP.xy)/_GRipP.z+.5; float e=1.0/1024; float4 c=SAMPLE_TEXTURE2D_LOD(_GRip,SCLA,u,0); float x=SAMPLE_TEXTURE2D_LOD(_GRip,SCLA,u+float2(e,0),0).r-SAMPLE_TEXTURE2D_LOD(_GRip,SCLA,u-float2(e,0),0).r; float y=SAMPLE_TEXTURE2D_LOD(_GRip,SCLA,u+float2(0,e),0).r-SAMPLE_TEXTURE2D_LOD(_GRip,SCLA,u-float2(0,e),0).r; return float3(float2(x,y)/(2*_GRipP.w),c.b)*k; }
// anything standing between the lens and the hero is stippled away
float4 _GHero; // xyz centre, w on
float gsee(float3 P){
#if defined(SHADERPASS)&&defined(SHADERPASS_SHADOWS)
#if SHADERPASS==SHADERPASS_SHADOWS
 return 1;
#endif
#endif
 if(_GHero.w<.5) return 1; float nr=length(P-_WorldSpaceCameraPos); [branch] if(nr<1.05){ float4 h0=TransformWorldToHClip(GetCameraRelativePositionWS(P)); float2 s0=floor((h0.xy/h0.w*.5+.5)*_ScreenSize.xy); if(frac(52.9829189*frac(dot(s0+_TaaFrameInfo.z*5.588238,float2(.06711056,.00583715))))>smoothstep(.45,1.0,nr)) return 0; }
 float3 C=_WorldSpaceCameraPos,d=_GHero.xyz-C; float L=length(d); d/=max(L,.01); float3 q=P-C; float t=dot(q,d); if(t<-.3||t>L-.62) return 1; float r=length(q-d*t); float R=lerp(.95,.62,saturate(t/L)); float k=smoothstep(R*.62,R,r); k=max(k,smoothstep(L-1.0,L-.62,t)); if(k>=.999) return 1;
 float4 h=TransformWorldToHClip(GetCameraRelativePositionWS(P)); float2 s=floor((h.xy/h.w*.5+.5)*_ScreenSize.xy); float g=frac(52.9829189*frac(dot(s+_TaaFrameInfo.z*5.588238,float2(.06711056,.00583715)))); return max(k,.12)>g?1:0; }
float4 gtrail2(float3 p){ float2 u=(p.xz-_GTrailP.xy)/max(_GTrailP.z,1)+.5; float2 e=smoothstep(.5,.44,abs(u-.5)); return SAMPLE_TEXTURE2D_LOD(_GTrail2,SCLA,u,0)*e.x*e.y; }
// hoarfrost: pale, faceted, gathering along a crystal pattern
// where fire has been: a singed brown fringe, black crust split by cracks, pale ash in the hollows, and coals that go on breathing in the cracks
float gcrust(float2 P){ return min(abs(gf2(P*7.3+3.1)-.5)*2.2,abs(gf2(P*17.7+8.7)-.5)*3.2+.05); }
void gchar(float3 W,float4 tr,float3 gN,inout float3 c,inout float sm,inout float3 N,inout float3 em){ [branch] if(max(tr.b,tr.a)<.02) return; float2 P=W.xz; float big=gf2(P*2.3+1.7),fi=gn2(P*61),gr=gn2(P*143);
 float b=tr.b+(big-.5)*.55+(gn2(P*13)-.5)*.22; float sing=smoothstep(.05,.38,b)*saturate(tr.b*6),k=smoothstep(.26,.62,b)*saturate(tr.b*5); c=lerp(c,c*float3(.50,.33,.20),sing);
 float h0=gcrust(P),hx=gcrust(P+float2(.007,0)),hz=gcrust(P+float2(0,.007)); float cr=smoothstep(.20,.03,h0); float3 crust=lerp(float3(.010,.009,.0085),float3(.040,.036,.033),fi*.6+gr*.4); float ash=smoothstep(.50,.72,gf2(P*3.7+11)+(gr-.5)*.30)*(1-cr); crust=lerp(crust,float3(.33,.32,.31)*(.62+.6*gr),ash*.75*saturate(1.2-tr.a*1.6)); crust*=1-.75*cr;
 c=lerp(c,crust,k); sm=lerp(sm,.18+.16*(1-ash)*fi,k); N=normalize(lerp(N,normalize(gN+float3(h0-hx,0,h0-hz)*4.2*(1-.5*ash)),k*.92));
 float br=.55+.45*sin(_GClimate.z*1.6+big*19+fi*3); float hot=saturate(tr.a*1.25)*smoothstep(.02,.30,b+.2); em+=float3(9,1.9,.22)*(34*smoothstep(.16,.0,h0)*smoothstep(.34,.62,big)*br+20*step(.90,gn2(P*37))*smoothstep(.45,.7,big)*br)*hot; }
void gfrost(float3 P,float3 gN,float k,inout float3 c,inout float sm,inout float3 N,inout float met){ if(k<.01) return; float2 q=P.xz*3.1+P.y*2.3; float a=gn2(q*2.3+gn2(q*.8)*3),b=gn2(q*9),d=abs(gn2(q*4.7+b)-.5)*2; float f=smoothstep(1.02-k*1.15,1.25-k*1.0,a*.55+b*.25+(1-d)*.35); c=lerp(c,lerp(float3(.40,.58,.72),float3(.82,.92,.98),saturate(1-d+.2*b)),f*.88); sm=lerp(sm,.42+.45*d,f); met*=1-f; N=normalize(lerp(N,normalize(gN+float3(a-.5,b-.5,d-.5)*.7),f*.7)); }
// shared blood look: wet, dark in the middle, dries at the rim
void gblood(float m,float n,inout float3 a,inout float sm,inout float3 N,float3 gN,inout float met){ float k=smoothstep(.5-.18,.5+.1,m*.95+n*.45-.2); float th=smoothstep(.45,1.0,m*.9+n*.35-.1); a=lerp(a,lerp(float3(.135,.010,.007),float3(.045,.002,.002),th),k*.96); sm=lerp(sm,lerp(.36,.64,th),k); N=normalize(lerp(N,gN,k*.4*th)); met*=1-k; }
#endif
void SurfProp_float(float3 POS,float3 NRM,float3 TAN,float3 BIT,float4 UV,float4 VC,float3 OPOS,UnityTexture2D Alb,UnityTexture2D Nor,UnityTexture2D Msk,float4 Tint,float Tile,float Tri,float Snow,float Blood,float Dis,float4 Glow,float NStr,float4 FxV,float4 WearV,
 out float3 oAlb,out float3 oN,out float Metal,out float Smooth,out float AO,out float3 Emis,out float Alp){
#if GPRE
 oAlb=Tint.rgb; oN=NRM; Metal=0; Smooth=.4; AO=1; Emis=0; Alp=1;
#else
 float3 gN=normalize(NRM); float4 a,m; float3 N; float cakeK=floor(FxV.x+.0001)*.02,soakH=floor(FxV.z+.0001)*.02; FxV.x=frac(FxV.x+.0001); FxV.z=frac(FxV.z+.0001);
 if(Tri>.5){ float3 w=pow(abs(gN),6); w/=dot(w,1); float3 q=POS*Tile; float2 dx1=ddx(q.zy),dy1=ddy(q.zy),dx2=ddx(q.xz),dy2=ddy(q.xz),dx3=ddx(q.xy),dy3=ddy(q.xy);
  a=0; m=0; N=0;
  [branch] if(w.x>.03){ a+=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,q.zy,dx1,dy1)*w.x; m+=SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,q.zy,dx1,dy1)*w.x; float3 t=gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,q.zy,dx1,dy1),NStr); N+=float3(gN.x,gN.y+t.y,gN.z+t.x)*w.x; }
  [branch] if(w.y>.03){ a+=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,q.xz,dx2,dy2)*w.y; m+=SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,q.xz,dx2,dy2)*w.y; float3 t=gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,q.xz,dx2,dy2),NStr); N+=float3(gN.x+t.x,gN.y,gN.z+t.y)*w.y; }
  [branch] if(w.z>.03){ a+=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,q.xy,dx3,dy3)*w.z; m+=SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,q.xy,dx3,dy3)*w.z; float3 t=gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,q.xy,dx3,dy3),NStr); N+=float3(gN.x+t.x,gN.y+t.y,gN.z)*w.z; }
  N=normalize(N); a.a=1;
 } else { float2 u=UV.xy*Tile; a=SAMPLE_TEXTURE2D(Alb.tex,SREP,u); m=SAMPLE_TEXTURE2D(Msk.tex,SREP,u); float3 t=gun(SAMPLE_TEXTURE2D(Nor.tex,SREP,u),NStr);
  [branch] if(WearV.y>8){ float2 f0=abs(gN.x)>abs(gN.z)?POS.zy:POS.xy; float k=smoothstep(.45,.55,gf2(f0*.21+float2(5,1.7*floor(f0.x*.07)))+(m.b-.5)*.10); float2 du=ddx(u),dv=ddy(u); [branch] if(k>.01){ float2 u2=u+float2(.463,0); a=lerp(a,SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,u2,du,dv),k); m=lerp(m,SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,u2,du,dv),k); t=normalize(lerp(t,gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,u2,du,dv),NStr),k)); } } // the same few stones, laid in another order along the wall
  N=normalize(t.x*TAN+t.y*BIT+t.z*gN); }
 float3 c=lerp(dot(a.rgb,float3(.3,.5,.2)).xxx,a.rgb,Tint.a)*Tint.rgb; float mac=gf2(POS.xz*.35+POS.y*.2); if(Tri>.5) c*=.75+.5*mac; Metal=m.r; Smooth=m.a; AO=m.g*VC.a; float3 em=Glow.rgb*Glow.a; if(Tri>.5&&Glow.a>0){ float k=abs(gf2(OPOS.xy*.09+gf2(OPOS.yz*.13)*1.3)-.5); float vein=smoothstep(.06,.0,k)+smoothstep(.2,.0,k)*.12; if(VC.b>.9){ float pu=.75+.45*gf2(OPOS.xy*.06+_Time.y*.13); vein=VC.g*VC.g*1.25*pu+smoothstep(.45,.0,VC.g)*0+.004; c*=lerp(1,.25,VC.g); } em*=vein; } if(Glow.a<0){ float3 q=OPOS*13; float w=gf2(q.yz*.7+q.x)*1.6; float k=abs(gf2(float2(q.y*.55+w,q.z+q.x*1.3+w*.6))-.5); float pu=.6+.6*gf2(float2(OPOS.y*4-_Time.y*1.4,_Time.y*.5)); em=Glow.rgb*-Glow.a*(smoothstep(.045,.0,k)+smoothstep(.16,.0,k)*.10)*pu; }
 // what the road has done to them. x amount, y kind (0 cloth, 1 skin, 2 metal), z this one's seed, w ground height
 [branch] if(WearV.x>.01){ float2 q=UV.xy; float sd=WearV.z; float st=gf2(q*5+sd),fi=gf2(q*17+sd*1.7); float gr=smoothstep(.40,.72,st*.7+fi*.3)*WearV.x; float vf=1-saturate(abs(dot(N,GetWorldSpaceNormalizeViewDir(GetCameraRelativePositionWS(POS)))));
  if(WearV.y<.5){ float run=gn2(float2(q.x*46+sd,q.y*3)); c*=lerp(1,float3(.40,.34,.28),gr*.85); c*=1-.28*WearV.x*run*run; float old=smoothstep(.60,.66,gf2(q*8.3+sd*2.3)); c=lerp(c,float3(.050,.016,.011),old*.75*WearV.x); Smooth=lerp(Smooth*.75,.5,old*.35); c*=1+.9*vf*vf*vf; AO*=lerp(1,.72,gr); }
  else if(WearV.y<1.5){ float mo=gf2(q*11+sd),v1=abs(gf2(q*13+gn2(q*31)*.35+sd)-.5); float ve=smoothstep(.035,.0,v1); c*=lerp(1,float3(1.05,.78,.74),smoothstep(.45,.7,mo)*.7*WearV.x); c=lerp(c,c*float3(.42,.50,.62),ve*.62*WearV.x); c=lerp(c,c*float3(.30,.26,.22),gr*.8); float so=smoothstep(.665,.70,gf2(q*9.1+sd*3.1)); c=lerp(c,float3(.075,.012,.009),so*.9*WearV.x); Smooth=lerp(clamp(Smooth*.62,.12,.40),.55,so*.6); }
  else if(WearV.y>2.5){ // a weapon that is cared for: dark polished steel, breath-marks and small stains, wood and leather left alone
   float mk=smoothstep(.25,.6,Metal),hz=gf2(q*3.7+sd),sp=smoothstep(.70,.78,fi*.6+gn2(q*61)*.4); c=lerp(c,c*lerp(.80,.62,hz)*float3(.985,1,1.03),mk); c=lerp(c,float3(.09,.055,.035),sp*mk*.45*WearV.x); Smooth=lerp(Smooth*.9,clamp(.80-.26*hz+.10*(m.a-.5)-.35*sp,.2,.86),mk); }
  else { float f3=gn2(q*71+sd); float ru=smoothstep(.50,.74,st*.55+fi*.33+f3*.12)*WearV.x; float stn=smoothstep(.34,.66,gf2(q*2.7+sd*.7)); c*=lerp(.80,.60,stn)*float3(.985,.995,1.02); c=lerp(c,float3(.105,.046,.024)*(.45+.9*fi+.3*f3),ru*.88); Metal*=1-ru*.85; Smooth=lerp(clamp(Smooth*(1.10-.34*stn+.22*(fi-.5)),0,.86),.20,ru); { float ed=saturate((1-m.g)*2.2+(1-VC.a)*1.1); c*=1-.62*ed*(.5+.5*fi); Smooth*=1-.35*ed; } float sc=smoothstep(.985,1,gn2(float2(q.x*7+q.y*90,q.y*6+sd)))*(1-ru); c=lerp(c,.62,sc*.5*WearV.x); c*=1-.35*gr; N=normalize(N+float3(gn2(q*21+sd)-.5,gn2(q*21+9+sd)-.5,gn2(q*21+5+sd)-.5)*.10*WearV.x); }
  if(WearV.w>-900){ float h=POS.y-WearV.w; float hn=gn2(POS.xz*9+POS.y*5)*.5+gn2(q*60)*.25; float mud=saturate((.62-h)/.55+hn*.9-.55)*step(h,1.1); c=lerp(c,float3(.060,.045,.032),mud*.85*(1-.5*_GClimate.x*.6)); Smooth=lerp(Smooth,.30,mud); Metal*=1-mud*.9; float cake=saturate((.24-h)/.3+hn*1.5-.72)*saturate(_GClimate.x); c=lerp(c,float3(.72,.77,.83),smoothstep(.55,.85,cake)*.85); } }
 // centuries of weather on standing stone: tone drifts from course to course, rain leaves dark runs, moss keeps to the joints and the shaded side, lichen grows in rings
 [branch] if(WearV.y>8){ float2 fw=abs(gN.x)>abs(gN.z)?POS.zy:POS.xy; float t1=gf2(fw*.23+3),t2=gn2(fw*float2(1.7,3.1)+9),fi=gn2(fw*19); c*=lerp(float3(.66,.69,.74),float3(1.24,1.15,1.02),saturate(t1*1.7-.35))*(.80+.40*t2); { float tn=VC.r; c*=lerp(.76,1.20,tn)*lerp(float3(1.07,1.0,.90),float3(.93,1.0,1.07),frac(tn*7.31)); }
  float side=1-abs(gN.y); float run=gn2(float2(fw.x*2.3,fw.y*.16+t1*2))*.62+gn2(float2(fw.x*7.1,fw.y*.33))*.38; run=smoothstep(.50,.78,run)*side*smoothstep(.35,.62,gf2(fw*.11+21)); c*=1-.52*run; Smooth=lerp(Smooth,.42,run*.5);
  float jo=saturate((1-m.g)*1.7+(1-VC.a)*.8); float ph=step(15,WearV.y); float mo=smoothstep(.56+.06*ph,.72+.09*ph,gf2(fw*.55+13)*.86+jo*lerp(.30,.13,ph)+saturate(gN.z*.6+gN.y*.5)*.10+(fi-.5)*.14); float3 mc=lerp(float3(.045,.050,.022),float3(.108,.110,.046),fi*.7+t2*.3); mc=lerp(dot(mc,.333).xxx,mc,.72); c=lerp(c,mc,mo*lerp(.86,.72,ph)); c=lerp(c,dot(c,float3(.3,.5,.2)).xxx*float3(1.03,1,.95),.18*ph); { float mj=ph*saturate((.62-m.g)*2.2)*(1-mo); c=lerp(c,c+float3(.050,.046,.038),mj); } Smooth=lerp(Smooth,.12,mo); AO=lerp(AO,1,mo*.3); N=normalize(N+float3(fi-.5,gn2(fw*23+5)-.5,gn2(fw*17+2)-.5)*.5*mo);
  [branch] if(mo<.9){ float2 lq=fw*3.3; float2 li=floor(lq),lf=frac(lq); float lc=0; for(int ly=-1;ly<=1;ly++) for(int lx=-1;lx<=1;lx++){ float2 g=li+float2(lx,ly); float h0=gh2(g+7.7); if(h0<.72) continue; float2 o=float2(gh2(g),gh2(g+3.3)); float r=.16+.42*gh2(g+5.1),d=length(float2(lx,ly)+o-lf)+(gn2(fw*26)-.5)*.16; float ring=smoothstep(r,r-.07,d)*(.45+.55*smoothstep(r*.35,r*.9,d)); lc=max(lc,ring*(h0>.93?-1:1)*1.0); if(h0>.93) lc=ring>.2?-ring:lc; } float la=abs(lc)*smoothstep(.40,.58,gf2(fw*.31+41))*(1-mo); c=lerp(c,lc<0?float3(.36,.235,.060):float3(.42,.44,.36),la*.62); Smooth=lerp(Smooth,.10,la); } }
 float wet=_GClimate.y*saturate(gN.y*.6+.5); c*=1-.45*wet*(1-Metal); Smooth=lerp(Smooth,.88,wet*.7);
 [branch] if(soakH>.005&&WearV.w>-900){ float hw=POS.y-WearV.w-soakH+(gn2(POS.xz*13+POS.y*9)-.5)*.10; FxV.z=max(FxV.z,smoothstep(.10,-.06,hw)); } c*=1-.55*FxV.z*(1-Metal); Smooth=lerp(Smooth,.93,FxV.z*.8); c=lerp(c,float3(.012,.010,.009),FxV.w*.75); { float ck=saturate(FxV.y*1.5-.5+gn2(OPOS.xy*7+OPOS.z*5)*FxV.y); c=lerp(c,c*float3(.07,.06,.055)+.004,ck); Smooth*=1-.6*ck; Metal*=1-ck; em+=float3(1,.22,.03)*220*pow(saturate(1-abs(ck-.5)*4),3)*gn2(POS.xz*13+_GClimate.z*.5)*step(.02,FxV.y)*step(FxV.y,.98); }
 // snow settles where the surface faces up, thinned by the height map and noise
 float det=gn2(POS.xz*7+POS.y*5)*.5+gn2(POS.xz*23)*.25+m.b*.35; float s=saturate(Snow)*_GClimate.x; if(WearV.y>8) s*=1-.55*VC.g; float tide=smoothstep(2.3,.7,POS.y+(gn2(POS.xz*.35)-.5)*1.3+(gn2(POS.xz*3.1)-.5)*.35)*step(-8,POS.y); [branch] if(tide>.001){ s*=1-tide; float alg=smoothstep(1.0,.25,POS.y+(gn2(POS.xz*1.7)-.5)*.6)*smoothstep(.35,.6,gf2(POS.xz*2.3+POS.y)); c*=1-.52*tide; c=lerp(c,float3(.018,.022,.010),alg*.75); Smooth=lerp(Smooth,.80-.25*alg,tide*.85); } { float2 gu=(POS.xz-_GIsland.y)/_GIsland.x; float ash=SAMPLE_TEXTURE2D_LOD(_GCtl1,SCLA,gu,0).z; s*=1-smoothstep(.35,.8,ash); s*=smoothstep(100,134,length(POS.xz-float2(0,10))+(det-.4)*14); } float up=lerp(N.y,gN.y,.45); { float3 fc=cross(ddy(POS),ddx(POS)); up=min(up,abs(fc.y)/max(length(fc),1e-7)+.22); } // thinned far meshes have loose normals; the real face decides
 float sn=smoothstep(.0,.22,(up-lerp(1.05,.38,s))+(det-.55)*.42)*step(.01,s); float gl=gh2(floor(POS.xz*190)+floor(POS.y*190));
 c=lerp(c,float3(.745,.79,.845)*(.9+.16*det),sn); Smooth=lerp(Smooth,.28+.4*step(.985,gl),sn); Metal*=1-sn; AO=lerp(AO,1,sn*.7); N=normalize(lerp(N,normalize(gN+float3(det-.5,0,gn2(POS.zx*9)-.5)*.35),sn*.85));
 [branch] if(cakeK>.01&&WearV.w>-900){ float cn=gn2(OPOS.xy*9+OPOS.z*7)*.6+gn2(OPOS.yz*31+OPOS.x*23)*.4; float ck=smoothstep(1.02-cakeK*.62,1.12-cakeK*.62,cn+.28*saturate(m.b)+.10); c=lerp(c,float3(.74,.785,.84),ck*.94); Smooth=lerp(Smooth,.30,ck); Metal*=1-ck; N=normalize(lerp(N,normalize(gN+float3(gn2(OPOS.xy*70)-.5,gn2(OPOS.yz*70)-.5,gn2(OPOS.zx*70)-.5)*.7),ck*.8)); }
 { float fk=max(FxV.x,gtrail2(POS).b*saturate(gN.y*.5+.75)*.8); gfrost(POS,gN,fk,c,Smooth,N,Metal); if(FxV.x>.9){ float n=gf2(OPOS.xy*8+OPOS.z*5.3),e=abs(gn2(OPOS.yz*11+OPOS.x*7)-.5); c=lerp(float3(.09,.20,.27),float3(.50,.66,.74),smoothstep(.34,.72,n)); c=lerp(float3(.80,.90,.95),c,smoothstep(.0,.07,e)); Smooth=lerp(.93,.62,smoothstep(.5,.8,n)); Metal=0; em+=float3(.10,.35,.6)*9*(1-smoothstep(.0,.2,e)); } }
 if(Blood>.001){ float2 bu=Tri>.5?POS.xz*2+POS.y*3:UV.xy*9; float bn=gf2(bu); gblood(saturate(Blood*1.25-.05),bn,c,Smooth,N,gN,Metal); }
 float d=gf2(OPOS.xy*6+OPOS.z*4); Alp=gsee(POS); if(Dis>.001){ float e=d-Dis*1.15+.02; Alp=e>0?Alp:0; em+=float3(6,1.6,.35)*30*smoothstep(.07,0,e); c=lerp(c,.01,smoothstep(.2,.02,e)); }
 oAlb=c; oN=N; Emis=em; AO*=gsky(POS);
#endif
}
void SurfLeaf_float(float3 POS,float3 NRM,float3 TAN,float3 BIT,float4 UV,float4 VC,bool FF,UnityTexture2D Alb,UnityTexture2D Nor,UnityTexture2D Msk,float4 Tint,float Snow,float Dis,
 out float3 oAlb,out float3 oN,out float Metal,out float Smooth,out float AO,out float3 Emis,out float Alp,out float Trans){
#if GPRE
 oAlb=Tint.rgb; oN=NRM; Metal=0; Smooth=.3; AO=1; Emis=0; Alp=1; Trans=.5;
#else
 float4 a=SAMPLE_TEXTURE2D(Alb.tex,SREP,UV.xy),m=SAMPLE_TEXTURE2D(Msk.tex,SREP,UV.xy); float3 t=gun(SAMPLE_TEXTURE2D(Nor.tex,SREP,UV.xy),1); float3 gN=normalize(NRM); float3 N=normalize(t.x*TAN+t.y*BIT+t.z*gN);
 float v=gn2(POS.xz*.12)*.5+VC.r*.5; oAlb=a.rgb*Tint.rgb*(.95+.55*v); float sn=saturate(Snow)*_GClimate.x*smoothstep(.30,.95,gN.y*.85+(gn2(POS.xz*2.3+POS.y*2)-.5)*1.0+(gn2(UV.xy*70)-.5)*.50+.10); sn*=lerp(.03,1,smoothstep(.0,.018,a.g-a.r)); { float rime=step(Snow,.5)*saturate(Snow*2.86)*_GClimate.x*smoothstep(.25,.95,VC.b*1.05+(gn2(POS.xz*3.1)-.5)*.75+(gn2(UV.xy*90+POS.xz*5)-.5)*.5)*smoothstep(.2,.7,gn2(POS.xz*.21+3)*1.25); sn=max(sn,rime*.95); } oAlb=lerp(oAlb,float3(.78,.83,.89),saturate(sn)*.85);
 oN=N; Metal=0; Smooth=lerp(m.a*.8,.75,_GClimate.y*.6); Smooth=lerp(Smooth,.3,sn); AO=m.g*VC.a*gsky(POS); Emis=0; Trans=lerp(.35,.8,sn)*lerp(.04,1,smoothstep(.0,.018,a.g-a.r)); Alp=a.a*gsee(POS);
 if(Dis>.001){ float e=gf2(UV.xy*14+VC.r*5)-Dis*1.15+.02; Alp=e>0?Alp:0; Emis=float3(6,1.6,.35)*25*smoothstep(.09,0,e); oAlb*=smoothstep(0,.25,e); }
#endif
}
// vertex colour: r phase, g flutter, b bend weight, a occlusion
void VertLeaf_float(float3 OPOS,float3 ONRM,float4 VC,float4 UV,float Sway,out float3 oP,out float3 oNr){
#if GPRE
 oP=OPOS; oNr=ONRM;
#else
 float3 w=GetAbsolutePositionWS(TransformObjectToWorld(OPOS)); float3 o=GetAbsolutePositionWS(TransformObjectToWorld(float3(0,0,0))); float t=_GClimate.z; float2 d=_GWind.xz; float g=_GWind.w;
 float gust=gn2(o.xz*.035-d*t*(.35+g*.25)); gust=.35+gust*1.3; float ph=dot(o.xz,float2(.13,.17)); float sw=(sin(t*(1.1+g*.4)+ph)*.35+.65)*gust*g;
 float3 k=float3(d.x,0,d.y)*sw*VC.b*Sway; k+=float3(sin(t*5.3+VC.r*31+w.x),sin(t*6.1+VC.r*17+w.z)*.6,cos(t*4.7+VC.r*23+w.y))*VC.g*.045*Sway*(.4+g)*gust; k.y-=dot(k.xz,k.xz)*.18*VC.b;
 for(int i=0;i<4;i++){ float3 q=w-_GPush[i].xyz; float r=_GPush[i].w; if(r>0){ float l=length(q.xz); float f=saturate(1-l/r)*step(abs(q.y),2.2); k.xz+=q.xz/max(l,.05)*f*r*.7*VC.b*saturate(Sway); k.y-=f*.35*VC.b*saturate(Sway); } }
 oP=TransformWorldToObject(GetCameraRelativePositionWS(w+k)); oNr=ONRM;
#endif
}
#if !GPRE
struct GL { float3 c,n; float4 m; };
GL glayer(int i,float3 P,float3 gN,float sc,float2 dx,float2 dy){ GL o; float2 u=P.xz*sc; // two rotated scales, chosen by noise, hide the repeat
 float k=smoothstep(.38,.62,gf2(P.xz*.045+i*3.7)); k=lerp(k,step(.5,k),saturate(length(GetCameraRelativePositionWS(P))/60-1)); float2 v=float2(u.x*.8-u.y*.6,u.x*.6+u.y*.8)*.71+.37; float2 vx=float2(dx.x*.8-dx.y*.6,dx.x*.6+dx.y*.8)*.71,vy=float2(dy.x*.8-dy.y*.6,dy.x*.6+dy.y*.8)*.71;
 float4 a=0,m=0; float2 n=0;
 [branch] if(k<.99){ float w=1-k; a+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,u,i,dx,dy)*w; m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,u,i,dx,dy)*w; n+=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,u,i,dx,dy),1).xy*w; }
 [branch] if(k>.01){ a+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,v,i,vx,vy)*k; m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,v,i,vx,vy)*k; float2 q=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,v,i,vx,vy),1).xy; n+=float2(q.x*.8+q.y*.6,-q.x*.6+q.y*.8)*k; }
 o.c=a.rgb; o.m=m; o.n=float3(n,1); return o; }
GL gcliff(int i,float3 P,float3 gN,float sc){ GL o; float3 w=pow(abs(gN),5); w.y*=.35; w/=dot(w,1); float3 q=P*sc; float2 a1=ddx(q.zy),b1=ddy(q.zy),a3=ddx(q.xy),b3=ddy(q.xy),a2=ddx(q.xz),b2=ddy(q.xz); o.c=0; o.m=0; float3 N=0;
 [branch] if(w.x>.02){ o.c+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,q.zy,i,a1,b1).rgb*w.x; o.m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,q.zy,i,a1,b1)*w.x; float3 t=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,q.zy,i,a1,b1),1.3); N+=float3(0,t.y,t.x)*w.x; }
 [branch] if(w.z>.02){ o.c+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,q.xy,i,a3,b3).rgb*w.z; o.m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,q.xy,i,a3,b3)*w.z; float3 t=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,q.xy,i,a3,b3),1.3); N+=float3(t.x,t.y,0)*w.z; }
 [branch] if(w.y>.02){ o.c+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,q.xz,i,a2,b2).rgb*w.y; o.m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,q.xz,i,a2,b2)*w.y; float3 t=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,q.xz,i,a2,b2),1.3); N+=float3(t.x,0,t.y)*w.y; }
 o.n=N; return o; }
// height of wind-combed snow: long ridges that lean with the wind, small ripples riding on them
float gsast(float2 q,float w){ float a=gn2(float2(q.x*1.35+w,q.y*.30+w*.35)); a=a*a*(3-2*a); return a*.72+gn2(float2(q.x*4.6+w*2.3,q.y*.95+w))*.28; }
static const float GSC[8]={.09,.22,.075,.33,.30,.26,.24,.30};
#endif
void SurfTerrain_float(float3 POS,float3 NRM,float4 UV,float Dummy,out float3 oAlb,out float3 oN,out float Metal,out float Smooth,out float AO,out float3 Emis){
#if GPRE
 oAlb=.5; oN=NRM; Metal=0; Smooth=.3; AO=1; Emis=0;
#else
 float2 uv=(POS.xz-_GIsland.y)/_GIsland.x; float3 gN=normalize(NRM); float2 ju=uv+(float2(gn2(POS.xz*.9),gn2(POS.zx*.9+5))-.5)*1.6/_GIsland.x;
 float4 c0=SAMPLE_TEXTURE2D_LOD(_GCtl0,SCLA,ju,0),c1=SAMPLE_TEXTURE2D_LOD(_GCtl1,SCLA,ju,0),ax=SAMPLE_TEXTURE2D_LOD(_GAux,SCLA,ju,0); float w[8]={c0.x,c0.y,c0.z,c0.w,c1.x,c1.y,c1.z,c1.w};
 float4 tr=gtrail(POS); float4 pr=gpress(POS); tr.r=pr.r; float2 dx=ddx(POS.xz),dy=ddy(POS.xz); float tide=smoothstep(2.3,.7,POS.y+(gn2(POS.xz*.35)-.5)*1.3+(gn2(POS.xz*3.1)-.5)*.35);
 // cover varies with the weather: fresh snow is blended over the ground layers
 float cover=saturate(ax.r*_GClimate.x*1.25+(gf2(POS.xz*.21)-.5)*.7*(1-abs(ax.r*2-1))); cover=lerp(cover,cover*.12,saturate(tr.r*1.35-.25)*(1-.85*smoothstep(.55,.9,ax.r*_GClimate.x)))*(1-tide); cover=max(cover,saturate(ax.r*_GClimate.x*2.5)*pr.g*.55); float g=0; int j;
 for(j=1;j<8;j++) g+=w[j]; w[0]=0; float inv=(1-0)/max(g,1e-3); for(j=1;j<8;j++) w[j]*=inv; { float st=smoothstep(.76,.58,gN.y+(gn2(POS.xz*.7+POS.y*.4)-.5)*.10); for(j=1;j<8;j++) w[j]*=1-st; w[2]+=st; }
 float3 c=0,n=0; float4 m=0; float tw=0,mx=0; GL L[4]; float W[4]; int cnt=0;
 float dist0=length(GetCameraRelativePositionWS(POS)); bool buried=cover*1.30-.51-saturate((.74-gN.y)*2.4)>.37&&gN.y>.87; // deep snow hides whatever is under it
 [branch] if(!buried){ [loop] for(j=1;j<8&&cnt<3;j++) if(w[j]>.09){ GL l; [branch] if(j==2){ l=gcliff(2,POS,gN,GSC[2]); float cd=length(GetCameraRelativePositionWS(POS)); [branch] if(cd>46){ GL b=gcliff(2,POS.zyx*float3(1,1.35,1)+11,gN.zyx,GSC[2]*.21); float k=saturate(cd/90-.5)*.72; l.c=lerp(l.c,b.c,k); l.n=lerp(l.n,b.n.zyx*1.15,k); l.m=lerp(l.m,b.m,k); float bd=gn2(float2(POS.y*.16+gn2(POS.xz*.018)*5,3)); l.c*=lerp(1,lerp(.66,1.28,bd),k); } [branch] if(cd<38){ GL f=gcliff(2,POS.zyx+3.7,gN.zyx,GSC[2]*3.7); float k=saturate(1.25-cd/38); l.c*=lerp(1,clamp(f.c/max(dot(l.c,.333),.05),.45,1.7),k*.62); l.n+=f.n.zyx*k*.75; l.m.b=lerp(l.m.b,l.m.b*.55+f.m.b*.45,k); l.m.g*=lerp(1,f.m.g,k*.7); } } else l=glayer(j,POS,gN,GSC[j],dx*GSC[j],dy*GSC[j]); L[cnt]=l; W[cnt]=w[j]+l.m.b*.6*saturate(w[j]*4); mx=max(mx,W[cnt]); cnt++; } }
 [loop] for(j=0;j<cnt;j++){ float b=max(W[j]-mx+.22,0); c+=L[j].c*b; n+=L[j].n*b; m+=L[j].m*b; tw+=b; }
 tw=max(tw,1e-4); c/=tw; n/=tw; m/=tw; if(!buried){ float ma=gf2(POS.xz*.031+11),mb=gn2(POS.xz*.13+3); c*=lerp(float3(.74,.77,.80),float3(1.22,1.13,1.0),saturate(ma*1.5-.25))*(.86+.28*mb); } if(buried){ m=float4(0,1,.5,.3); } float hgt=m.b;
 float wet=saturate(max(max(_GClimate.y,ax.g),tide)+tr.r*.25*(1-cover)); { c*=1-.38*tide; float alg=tide*smoothstep(1.0,.25,POS.y+(gn2(POS.xz*1.7)-.5)*.6)*smoothstep(.35,.6,gf2(POS.xz*2.3)); c=lerp(c,float3(.020,.025,.012),alg*.75); } c*=1-.5*wet; float sm=lerp(m.a,.9,wet*.75*(1-hgt*.6));
 float3 dN=normalize(lerp(normalize(float3(gN.x+n.x*.8,gN.y,gN.z+n.y*.8)),normalize(gN+n*1.5),smoothstep(.15,.6,w[2]))); float ledge=clamp(dN.y-gN.y,-.5,.5); float fine=(gn2(POS.xz*2.6+POS.y*1.9)-.5)*.55+(gn2(POS.xz*9.7+POS.y*7)-.5)*.45*saturate(1.2-dist0/45); float steep=saturate((.86-gN.y)*3.2);
 // snow lies on what faces up: the ledges and lips of the rock itself decide the line, not a soft band
 float wd=lerp(lerp(.13,.40,saturate(dist0/70)),lerp(.16,.30,saturate(dist0/160)),steep); float hk=lerp(.62,.12,steep)*saturate(1.15-dist0/90)+lerp(.0,.0,steep); float soilw=0; float edge=buried?1:smoothstep(.0,wd,cover*1.30-(hgt*max(hk,lerp(.30,.12,steep))+.21-.16*saturate(hk-.3)-(fine*.16)*(1-steep))-saturate((.74-gN.y)*2.4)+steep*(ledge*1.15+fine*.36+.04-.34*(1-smoothstep(.40,.60,gf2(float2(dot(POS.xz,float2(.7,.71))*.055,POS.y*.085+2))))))*smoothstep(.36,.36+lerp(.2,.10,steep),gN.y+steep*(ledge*.55+fine*.16));
 if(!buried){ float near_=smoothstep(.02,.34,cover*1.30-(hgt*.3+.02)-saturate((.74-gN.y)*2.4))*(1-edge)*(1-steep); c*=1-.34*near_; sm=lerp(sm,.62,near_*.55*(1-hgt)); } // melt soaks the rim of every bare patch
 float gleam=0; float3 gleamN=0;
 [branch] if(edge>.004){ GL s=glayer(0,POS,gN,GSC[0],dx*GSC[0],dy*GSC[0]); GL s2=s; [branch] if(dist0<70){ s2=glayer(1,POS,gN,GSC[1],dx*GSC[1],dy*GSC[1]); s2.n=lerp(s2.n,s.n,saturate(dist0/35-1)); s2.c=lerp(s2.c,s.c,saturate(dist0/35-1)); } float k=saturate(tr.r*1.6); float3 sc=lerp(s.c*1.12,s2.c*.98,.35+.4*k); sc=lerp(dot(sc,.333),sc,.55)*float3(.955,.985,1.03); { float bl=gf2(POS.xz*.35); sc=lerp(float3(.79,.825,.875)*(.93+.14*bl),sc,.34+.22*bl); } sc=lerp(sc,sc*float3(.76,.84,.95),k*.62); sc=lerp(sc,sc*float3(.50,.57,.62),pr.b*.8);
  float dist=length(GetCameraRelativePositionWS(POS)); float3 sn=float3(s.n.xy*.8+s2.n.xy*.75,1); float ssm=lerp(.22+.12*s2.m.a,.78,pr.b*.75);
  float op=smoothstep(.80,.96,gN.y)*smoothstep(.35,.8,ax.r)*(1-k)*saturate(1.6-dist/36)*(.35+.9*smoothstep(.35,.65,gn2(POS.xz*.06+4))); [branch] if(op>.02&&edge>.3){ const float2 WD=float2(.862,.507); float2 q=float2(dot(POS.xz,WD),dot(POS.xz,float2(-WD.y,WD.x))); float ww=(gn2(POS.xz*.10)*.68+gn2(POS.xz*.23+7)*.32)*5; float e0=.05+dist*.002,h0=gsast(q,ww); float2 gr=float2(gsast(q+float2(e0,0),ww)-h0,gsast(q+float2(0,e0),ww)-h0)/e0; gr=float2(gr.x*WD.x-gr.y*WD.y,gr.x*WD.y+gr.y*WD.x);
   sn.xy-=gr*.085*op; sc*=lerp(1,lerp(float3(.885,.925,.985),float3(1.05,1.05,1.045),h0),op); ssm+=.16*smoothstep(.62,.85,h0)*op; }
  float glk=0; float3 gln=0; [branch] if(dist<34){ float lv=floor(log2(max(dist*.42,.2))); float cs=170*exp2(-lv); float2 cq=POS.xz*cs; float2 ci=floor(cq),cf=frac(cq)-.5; float h1=gh2(ci+17.3); float2 jt=float2(gh2(ci+3.1),gh2(ci+9.7))-.5; glk=step(.80,h1)*step(length(cf-jt*.4),.30)*saturate(1.25-dist/28)*edge*(1-k)*smoothstep(.86,.95,gN.y); gln=float3(jt.x,0,jt.y)*1.7; }
  c=lerp(c,min(sc,.95),edge); n=lerp(n,sn,edge); sm=lerp(sm,ssm,edge); m.g=lerp(m.g,1,edge*.75); gleam=glk; gleamN=gln; }
 // pressed-in tracks: the true slope of the walls and rims, crumbs of loose snow, the sky shut out of the hole and the sun's own shadow across it
 float sK=saturate(ax.r*_GClimate.x); float2 pK=float2(lerp(.055,.27,sK),lerp(.012,.085,sK)); float2 tg=0; float pw=gwin(POS.xz,_GPressP),pit=0,psh=0;
 [branch] if(pw>.01&&dist0<34){ float e=max(_GPressP.w*.8,dist0*.0011); float2 ux=float2(e,0); tg=-float2(gdent(POS.xz+ux.xy,pK)-gdent(POS.xz-ux.xy,pK),gdent(POS.xz+ux.yx,pK)-gdent(POS.xz-ux.yx,pK))/(2*e)*pw; float near_=saturate(1.4-dist0/16); float cr=saturate(pr.g*2.2+pr.a*.45)*near_; tg+=(float2(gn2(POS.xz*57),gn2(POS.zx*57+9))-.5)*1.1*cr+(float2(gn2(POS.xz*131),gn2(POS.zx*131+4))-.5)*.7*cr; tg/=max(1,length(tg)/1.9);
  float2 pu=(POS.xz-_GPressP.xy)/_GPressP.z+.5; float2 av=SAMPLE_TEXTURE2D_LOD(_GPress,SCLA,pu,3.6).rg; float h0=gdent(POS.xz,pK); pit=saturate((av.g*pK.y-av.r*pK.x-h0)/(pK.x*.42))*pw;
  [branch] if(dist0<20&&av.r+av.g>.012&&_GSunD.w>.01){ float2 sd=_GSunD.xz/max(length(_GSunD.xz),.05); float tn=_GSunD.y/max(length(_GSunD.xz),.05); [unroll] for(int k=1;k<6;k++){ float t=.011*k*k*.55+.008; psh=max(psh,saturate((gdent(POS.xz+sd*t,pK)-h0-t*tn)/.016)*(1-.13*k)); } psh*=_GSunD.w*pw*saturate(1.6-dist0/12.5); } }
 else tg=float2(gtrail(POS+float3(.045,0,0)).r-gtrail(POS-float3(.045,0,0)).r,gtrail(POS+float3(0,0,.045)).r-gtrail(POS-float3(0,0,.045)).r)*(1.1*sK+.25)*(1-pw);
 float3 N=normalize(float3(gN.x+n.x*.9+tg.x,gN.y,gN.z+n.y*.9+tg.y)); N=normalize(lerp(N,normalize(gN+n*.95),smoothstep(.15,.6,max(c0.z,w[2])))); c*=lerp(1,lerp(.62,float3(.66,.74,.86),edge),pit*.75)*(1-psh*lerp(.62,.52,edge)); m.g*=1-.55*pit;
 float met=0; { float4 t2=gtrail2(POS); gfrost(POS,gN,t2.b,c,sm,N,met); float ol=smoothstep(.35,.6,t2.g+(gn2(POS.xz*6)-.5)*.35); c=lerp(c,float3(.010,.009,.008),ol*.96); sm=lerp(sm,.96,ol); N=normalize(lerp(N,gN,ol*.85)); }
 float bn=gf2(POS.xz*5.5); [branch] if(tr.g>.03){ float b2=(gn2(POS.xz*43)-.5)*.30+(gn2(POS.xz*91)-.5)*.22; float fr=smoothstep(.10,.55,tr.g+(bn-.5)*.55+b2*.8)*edge; c=lerp(c,c*float3(.92,.16,.14),fr*.85); /* snow drinks it: a pink fringe first */ float3 c9=c; gblood(tr.g,bn+b2*.7,c,sm,N,gN,met); c=lerp(c,c+float3(.115,.004,.004)*saturate(c9.r),edge*.75); sm=lerp(sm,min(sm,.42),edge); } float3 chE=0; gchar(POS,tr,gN,c,sm,N,chE);
 float ca=c1.z; float crv=abs(gf2(POS.xz*.33+gf2(POS.xz*.9)*.6)-.5); float crk=smoothstep(.026,.0,crv)+smoothstep(.09,.0,crv)*.10; float crm=smoothstep(.62,1.02,ca*(1-edge)+gn2(POS.xz*.05)*.42-.18); c*=1-.55*smoothstep(.10,.0,crv)*crm; Emis=float3(9,1.7,.18)*42*_GClimate.w*crk*crm*(.6+.4*sin(_GClimate.z*.7+POS.x*.2)); Emis+=chE;
 { float gk=gleam*(1-saturate(tr.g*2))*(1-saturate(tr.b*2)); N=normalize(lerp(N,normalize(gN+gleamN),gk)); sm=lerp(sm,.90,gk); } // single crystals, each facing its own way, lit by the real sun and its real shadows
 oAlb=c*(.86+.28*ax.b); oN=N; Metal=met; Smooth=sm; AO=m.g*lerp(1,ax.b,.6)*gsky(POS);
#endif
}
void VertTerrain_float(float3 POS,float3 NRM,float Dummy,out float TFac,out float3 TDis){
#if GPRE
 TFac=1; TDis=0;
#else
 float d=length(GetCameraRelativePositionWS(POS)); TFac=lerp(22,1,sqrt(saturate((d-3)/27))); float f=saturate(1-(d-14)/14); float4 ax=SAMPLE_TEXTURE2D_LOD(_GAux,SCLA,(POS.xz-_GIsland.y)/_GIsland.x,0); float sn=ax.r*_GClimate.x; float4 t=gpress(POS); { float vk=gwin(POS.xz,_GPressP); if(vk>0) t.rg=lerp(t.rg,float2(SAMPLE_TEXTURE2D_LOD(_GPress,SCLA,(POS.xz-_GPressP.xy)/_GPressP.z+.5,.6).r,SAMPLE_TEXTURE2D_LOD(_GPress,SCLA,(POS.xz-_GPressP.xy)/_GPressP.z+.5,1.7).g),vk); }
 float h=(gf2(POS.xz*.9)-.5)*.10*sn+sn*.13+t.g*lerp(.012,.085,saturate(sn))-t.r*lerp(.055,.27,saturate(sn)); TDis=float3(0,1,0)*h*f*saturate(NRM.y*3-1.2);
#endif
}
// lake ice: clear and dark, cracked at two depths, with snow blown over it in long drifts
void SurfIce_float(float3 POS,float3 NRM,float4 UV,UnityTexture2D Alb,UnityTexture2D Nor,UnityTexture2D Msk,out float3 oAlb,out float3 oN,out float Metal,out float Smooth,out float AO,out float3 Emis){
#if GPRE
 oAlb=float3(.1,.2,.25); oN=NRM; Metal=0; Smooth=.9; AO=1; Emis=0;
#else
 float3 gN=normalize(NRM); float top=saturate(gN.y*2-.6); float2 P=POS.xz; float2 u=top>.5?P*.06:UV.xy; float3 V=GetWorldSpaceNormalizeViewDir(GetCameraRelativePositionWS(POS)); float dist=length(GetCameraRelativePositionWS(POS));
 float2 dx=ddx(u),dy=ddy(u); float k=smoothstep(.42,.58,gf2(P*.037)); float2 v=float2(u.x*.8-u.y*.6,u.x*.6+u.y*.8)*.77+.31; float2 vx=float2(dx.x*.8-dx.y*.6,dx.x*.6+dx.y*.8)*.77,vy=float2(dy.x*.8-dy.y*.6,dy.x*.6+dy.y*.8)*.77;
 float3 a=0; float m=0; float2 n=0;
 [branch] if(k<.99){ a+=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,u,dx,dy).rgb*(1-k); m+=SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,u,dx,dy).a*(1-k); n+=gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,u,dx,dy),.8).xy*(1-k); }
 [branch] if(k>.01){ a+=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,v,vx,vy).rgb*k; m+=SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,v,vx,vy).a*k; float2 q=gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,v,vx,vy),.8).xy; n+=float2(q.x*.8+q.y*.6,-q.x*.6+q.y*.8)*k; }
 [branch] if(UV.z>.5){ float dp=UV.z-1; float2 q=P*.42; float sk=gf2(q)+gf2(P*1.9)*.32; float4 pr=gpress(POS); float3 rg=grip(P); float ice=smoothstep(.72,.78,sk+smoothstep(.16,.02,dp)*.34+(_GClimate.x-1.12)*.5); float brk=smoothstep(.25,.45,pr.r+(gn2(P*23)-.5)*.25); float bre=brk*(1-brk)*4*ice; ice*=1-brk; if(UV.w>1.5){ ice=0; bre=0; } float cr=abs(gf2(P*1.3+5)-.5); 
  float3 bed=float3(.045,.031,.017)*exp(-dp*5.5)*.8; float3 c0=float3(.0075,.0085,.0060)+bed; float2 rp=float2(gn2(P*7+_GClimate.z*float2(.9,.5))-gn2(P*7+.13+_GClimate.z*float2(.9,.5)),gn2(P.yx*7+3+_GClimate.z*float2(-.6,.8))-gn2(P.yx*7+3.13+_GClimate.z*float2(-.6,.8)))*.10*_GWind.w*smoothstep(.05,.3,dp); rp-=clamp(rg.xy,-.9,.9)*(1-.85*ice); c0+=float3(.020,.024,.020)*saturate(length(rg.xy)*1.2)*exp(-dp*2);
  float3 ci=lerp(float3(.16,.19,.19),float3(.36,.41,.43),saturate(a.g*1.4+gf2(P*3.1)*.5-.25)); ci=lerp(ci,float3(.70,.76,.82),smoothstep(.03,.0,cr)*.55+smoothstep(.70,.86,sk)*.6); ci=lerp(ci,c0*2.5+.02,.35*smoothstep(.70,.62,sk)); { float cb=smoothstep(.06,.55,pr.r)*(1-brk); float hair=smoothstep(.045,.0,abs(gf2(P*3.7+9)-.5)); ci=lerp(ci,float3(.80,.86,.90),max(hair*smoothstep(.0,.25,pr.r),bre*.8)); } float3 c1=lerp(c0,ci,ice); float s1=lerp(.975,lerp(.80,.50,smoothstep(.68,.85,sk)),ice); { float fm=smoothstep(.25,.75,rg.z*(.55+.9*gn2(P*29+rg.xy*2)))*(1-ice)*.75; fm*=.5+.5*smoothstep(.3,.6,gn2(P*61)); c1=lerp(c1,float3(.46,.49,.46),fm); s1=lerp(s1,.45,fm); } float3 N1=normalize(float3(rp.x+n.x*.22*ice,1,rp.y+n.y*.22*ice)); float met=0; float4 tr=gtrail(POS),t2=gtrail2(POS); gfrost(POS,gN,t2.b,c1,s1,N1,met); float ol=smoothstep(.35,.6,t2.g+(gn2(P*6)-.5)*.35); c1=lerp(c1,float3(.010,.009,.008),ol*.96); { float bw=smoothstep(.08,.85,tr.g*(.55+.9*gf2(P*2.1+rg.xy*.6+_GClimate.z*.03)))*(1-ice); c1=lerp(c1,lerp(float3(.075,.007,.005),float3(.030,.0025,.002),bw),bw*.88); } gblood(tr.g*.8*ice,gf2(P*5.5),c1,s1,N1,gN,met); /* it lies on ice, but in water it clouds */ oAlb=c1; oN=N1; Metal=0; Smooth=s1; AO=1; Emis=float3(9,2.1,.3)*30*saturate(tr.a)*gn2(P*9+_GClimate.z*.6); return; }
 // a second sheet of fractures lies deeper, and slides against the first as you walk
 float2 par=-V.xz/max(V.y,.22)*.085; float3 deep=0; [branch] if(top>.5&&dist<90){ float2 w=(u+par).yx*1.37+.53; deep=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,w,dx.yx*1.37,dy.yx*1.37).rgb; float2 w2=(u+par*2.4)*2.1+.17; deep+=.5*SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,w2,dx*2.1,dy*2.1).rgb; }
 float dl=dot(deep,.333); float depth=gf2(P*.021+3); float3 c=lerp(float3(.010,.028,.036),float3(.045,.120,.135),smoothstep(.3,.75,depth))*.55+a*lerp(.62,.95,gf2(P*.05+9)); c+=float3(.30,.46,.50)*saturate(dl-.10)*.42*saturate(1-dist/90);
 float sm=lerp(m,1,.25); float sn=0;
 float3 chE2=0; [branch] if(top>.5){ float2 wd=normalize(_GWind.xz+float2(.001,0)); wd=float2(.862,.507); float2 q=float2(dot(P,wd),dot(P,float2(-wd.y,wd.x))); float w0=gf2(P*.03)*9; float dr=gf2(float2(q.x*.030+w0*.05,q.y*.115+w0*.22)); float fr=gf2(float2(q.x*.42,q.y*1.5)); float gr=gn2(P*11); float2 iu=(P-_GIsland.y)/_GIsland.x; float sh=SAMPLE_TEXTURE2D_LOD(_GAux,SCLA,iu,0).a; float cov=(dr-.5)*2.4+(fr-.5)*.55+(gr-.5)*.10+(_GClimate.x-1)*1.1+smoothstep(.92,.45,sh)*.9; float4 tr=gtrail(POS); float4 pr=gpress(POS); cov-=pr.r*1.5; cov+=pr.g*.55*step(.25,cov+.3); { float ck=smoothstep(.05,.20,pr.r); [branch] if(ck>.01){ float c1=abs(gf2(P*1.9+3)-.5),c2=abs(gf2(P*4.7+11)-.5); float cr=max(smoothstep(.030,.004,c1),smoothstep(.035,.006,c2)*.6)*ck; c=lerp(c,float3(.62,.74,.78),cr*.8); sm=lerp(sm,.35,cr*.7); } }
  sn=smoothstep(.16,.36,cov); float veil=smoothstep(-.35,.2,cov)*.30*(.4+.6*gn2(P*37)); float body=smoothstep(.3,1.0,cov); c=lerp(c,float3(.70,.77,.84),veil*(1-sn)); c=lerp(c,float3(.80,.845,.90)*(.90+.12*gr),sn); sm=lerp(lerp(sm,.45,veil),.26,sn); float e=.12; float2 g=float2(gf2(float2((q.x+e)*.42,q.y*1.5))-fr,gf2(float2(q.x*.42,(q.y+e)*1.5))-fr)/e; g=float2(g.x*wd.x-g.y*wd.y,g.x*wd.y+g.y*wd.x); n=lerp(n,-g*.22*body+(gn2(P*23)-.5)*.10,sn);
  float met=0; float3 N0=normalize(float3(gN.x+n.x,gN.y,gN.z+n.y)); float4 t2=gtrail2(POS); gfrost(POS,gN,t2.b,c,sm,N0,met); float ol=smoothstep(.35,.6,t2.g+(gn2(P*6)-.5)*.35); c=lerp(c,float3(.010,.009,.008),ol*.96); sm=lerp(sm,.96,ol); gblood(tr.g,gf2(P*5.5),c,sm,N0,gN,met); gchar(POS,tr,gN,c,sm,N0,chE2); oN=N0; }
 else { oN=normalize(gN+float3(n.x,n.y,n.x)*.6); c=lerp(float3(.09,.22,.27),float3(.42,.60,.66),saturate(a.g*1.6)); sm=.86; }
 sm=lerp(sm,.96,_GClimate.y*.6*(1-sn)); oAlb=c; Metal=0; Smooth=sm; AO=1; Emis=chE2;
#endif
}
#endif
