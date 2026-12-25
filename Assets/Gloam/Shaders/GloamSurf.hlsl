#ifndef GLOAM_SURF
#define GLOAM_SURF
#ifdef SHADERGRAPH_PREVIEW
#define GPRE 1
#else
#define GPRE 0
#endif
float4 _GWind,_GTrailP,_GClimate,_GPush[4],_GRing; // climate: x snow, y wet, z time, w ember; ring: xz centre, z radius, w strength
float4 _GIsland; // x size, y origin
#if !GPRE
TEXTURE2D_ARRAY(_GTAlb); TEXTURE2D_ARRAY(_GTNor); TEXTURE2D_ARRAY(_GTMsk);
TEXTURE2D(_GCtl0); TEXTURE2D(_GCtl1); TEXTURE2D(_GAux); TEXTURE2D(_GTrail); TEXTURE2D(_GTrail2);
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
float4 gtrail(float3 p){ float2 u=(p.xz-_GTrailP.xy)/max(_GTrailP.z,1)+.5; float2 e=smoothstep(.5,.44,abs(u-.5)); return SAMPLE_TEXTURE2D_LOD(_GTrail,SCLA,u,0)*e.x*e.y; }
// anything standing between the lens and the hero is stippled away
float4 _GHero; // xyz centre, w on
float gsee(float3 P){
#if defined(SHADERPASS)&&defined(SHADERPASS_SHADOWS)
#if SHADERPASS==SHADERPASS_SHADOWS
 return 1;
#endif
#endif
 if(_GHero.w<.5) return 1; float3 C=_WorldSpaceCameraPos,d=_GHero.xyz-C; float L=length(d); d/=max(L,.01); float3 q=P-C; float t=dot(q,d); if(t<-.3||t>L-.62) return 1; float r=length(q-d*t); float R=lerp(.95,.62,saturate(t/L)); float k=smoothstep(R*.62,R,r); k=max(k,smoothstep(L-1.0,L-.62,t)); if(k>=.999) return 1;
 float4 h=TransformWorldToHClip(GetCameraRelativePositionWS(P)); float2 s=floor((h.xy/h.w*.5+.5)*_ScreenSize.xy); float g=frac(52.9829189*frac(dot(s+_TaaFrameInfo.z*5.588238,float2(.06711056,.00583715)))); return max(k,.12)>g?1:0; }
float4 gtrail2(float3 p){ float2 u=(p.xz-_GTrailP.xy)/max(_GTrailP.z,1)+.5; float2 e=smoothstep(.5,.44,abs(u-.5)); return SAMPLE_TEXTURE2D_LOD(_GTrail2,SCLA,u,0)*e.x*e.y; }
// hoarfrost: pale, faceted, gathering along a crystal pattern
void gfrost(float3 P,float3 gN,float k,inout float3 c,inout float sm,inout float3 N,inout float met){ if(k<.01) return; float2 q=P.xz*3.1+P.y*2.3; float a=gn2(q*2.3+gn2(q*.8)*3),b=gn2(q*9),d=abs(gn2(q*4.7+b)-.5)*2; float f=smoothstep(1.02-k*1.15,1.25-k*1.0,a*.55+b*.25+(1-d)*.35); c=lerp(c,lerp(float3(.40,.58,.72),float3(.82,.92,.98),saturate(1-d+.2*b)),f*.88); sm=lerp(sm,.42+.45*d,f); met*=1-f; N=normalize(lerp(N,normalize(gN+float3(a-.5,b-.5,d-.5)*.7),f*.7)); }
// shared blood look: wet, dark in the middle, dries at the rim
void gblood(float m,float n,inout float3 a,inout float sm,inout float3 N,float3 gN,inout float met){ float k=smoothstep(.5-.18,.5+.1,m*.95+n*.45-.2); float th=smoothstep(.45,1.0,m*.9+n*.35-.1); a=lerp(a,lerp(float3(.20,.012,.008),float3(.055,.002,.002),th),k*.96); sm=lerp(sm,lerp(.55,.9,th),k); N=normalize(lerp(N,gN,k*.55*th)); met*=1-k; }
#endif
void SurfProp_float(float3 POS,float3 NRM,float3 TAN,float3 BIT,float4 UV,float4 VC,float3 OPOS,UnityTexture2D Alb,UnityTexture2D Nor,UnityTexture2D Msk,float4 Tint,float Tile,float Tri,float Snow,float Blood,float Dis,float4 Glow,float NStr,float4 FxV,
 out float3 oAlb,out float3 oN,out float Metal,out float Smooth,out float AO,out float3 Emis,out float Alp){
#if GPRE
 oAlb=Tint.rgb; oN=NRM; Metal=0; Smooth=.4; AO=1; Emis=0; Alp=1;
#else
 float3 gN=normalize(NRM); float4 a,m; float3 N;
 if(Tri>.5){ float3 w=pow(abs(gN),6); w/=dot(w,1); float3 q=POS*Tile; float2 dx1=ddx(q.zy),dy1=ddy(q.zy),dx2=ddx(q.xz),dy2=ddy(q.xz),dx3=ddx(q.xy),dy3=ddy(q.xy);
  a=0; m=0; N=0;
  [branch] if(w.x>.03){ a+=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,q.zy,dx1,dy1)*w.x; m+=SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,q.zy,dx1,dy1)*w.x; float3 t=gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,q.zy,dx1,dy1),NStr); N+=float3(gN.x,gN.y+t.y,gN.z+t.x)*w.x; }
  [branch] if(w.y>.03){ a+=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,q.xz,dx2,dy2)*w.y; m+=SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,q.xz,dx2,dy2)*w.y; float3 t=gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,q.xz,dx2,dy2),NStr); N+=float3(gN.x+t.x,gN.y,gN.z+t.y)*w.y; }
  [branch] if(w.z>.03){ a+=SAMPLE_TEXTURE2D_GRAD(Alb.tex,SREP,q.xy,dx3,dy3)*w.z; m+=SAMPLE_TEXTURE2D_GRAD(Msk.tex,SREP,q.xy,dx3,dy3)*w.z; float3 t=gun(SAMPLE_TEXTURE2D_GRAD(Nor.tex,SREP,q.xy,dx3,dy3),NStr); N+=float3(gN.x+t.x,gN.y+t.y,gN.z)*w.z; }
  N=normalize(N); a.a=1;
 } else { float2 u=UV.xy*Tile; a=SAMPLE_TEXTURE2D(Alb.tex,SREP,u); m=SAMPLE_TEXTURE2D(Msk.tex,SREP,u); float3 t=gun(SAMPLE_TEXTURE2D(Nor.tex,SREP,u),NStr); N=normalize(t.x*TAN+t.y*BIT+t.z*gN); }
 float3 c=lerp(dot(a.rgb,float3(.3,.5,.2)).xxx,a.rgb,Tint.a)*Tint.rgb; float mac=gf2(POS.xz*.35+POS.y*.2); if(Tri>.5) c*=.75+.5*mac; Metal=m.r; Smooth=m.a; AO=m.g*VC.a; float3 em=Glow.rgb*Glow.a; if(Tri>.5&&Glow.a>0){ float k=abs(gf2(OPOS.xy*.09+gf2(OPOS.yz*.13)*1.3)-.5); float vein=smoothstep(.06,.0,k)+smoothstep(.2,.0,k)*.12; if(VC.b>.9){ float pu=.75+.45*gf2(OPOS.xy*.06+_Time.y*.13); vein=VC.g*VC.g*1.25*pu+smoothstep(.45,.0,VC.g)*0+.004; c*=lerp(1,.25,VC.g); } em*=vein; } if(Glow.a<0){ float3 q=OPOS*13; float w=gf2(q.yz*.7+q.x)*1.6; float k=abs(gf2(float2(q.y*.55+w,q.z+q.x*1.3+w*.6))-.5); float pu=.6+.6*gf2(float2(OPOS.y*4-_Time.y*1.4,_Time.y*.5)); em=Glow.rgb*-Glow.a*(smoothstep(.045,.0,k)+smoothstep(.16,.0,k)*.10)*pu; }
 float wet=_GClimate.y*saturate(gN.y*.6+.5); c*=1-.45*wet*(1-Metal); Smooth=lerp(Smooth,.88,wet*.7);
 c*=1-.55*FxV.z*(1-Metal); Smooth=lerp(Smooth,.93,FxV.z*.8); c=lerp(c,float3(.012,.010,.009),FxV.w*.75); { float ck=saturate(FxV.y*1.5-.5+gn2(OPOS.xy*7+OPOS.z*5)*FxV.y); c=lerp(c,c*float3(.07,.06,.055)+.004,ck); Smooth*=1-.6*ck; Metal*=1-ck; em+=float3(1,.22,.03)*220*pow(saturate(1-abs(ck-.5)*4),3)*gn2(POS.xz*13+_GClimate.z*.5)*step(.02,FxV.y)*step(FxV.y,.98); }
 // snow settles where the surface faces up, thinned by the height map and noise
 float det=gn2(POS.xz*7+POS.y*5)*.5+gn2(POS.xz*23)*.25+m.b*.35; float s=saturate(Snow)*_GClimate.x; float up=lerp(N.y,gN.y,.45);
 float sn=smoothstep(.0,.22,(up-lerp(1.05,.38,s))+(det-.55)*.42)*step(.01,s); float gl=gh2(floor(POS.xz*190)+floor(POS.y*190));
 c=lerp(c,float3(.80,.845,.90)*(.9+.16*det),sn); Smooth=lerp(Smooth,.28+.4*step(.985,gl),sn); Metal*=1-sn; AO=lerp(AO,1,sn*.7); N=normalize(lerp(N,normalize(gN+float3(det-.5,0,gn2(POS.zx*9)-.5)*.35),sn*.85));
 { float fk=max(FxV.x,gtrail2(POS).b*saturate(gN.y*.5+.75)*.8); gfrost(POS,gN,fk,c,Smooth,N,Metal); if(FxV.x>.9){ float n=gf2(OPOS.xy*8+OPOS.z*5.3),e=abs(gn2(OPOS.yz*11+OPOS.x*7)-.5); c=lerp(float3(.09,.20,.27),float3(.50,.66,.74),smoothstep(.34,.72,n)); c=lerp(float3(.80,.90,.95),c,smoothstep(.0,.07,e)); Smooth=lerp(.93,.62,smoothstep(.5,.8,n)); Metal=0; em+=float3(.10,.35,.6)*9*(1-smoothstep(.0,.2,e)); } }
 if(Blood>.001){ float2 bu=Tri>.5?POS.xz*2+POS.y*3:UV.xy*9; float bn=gf2(bu); gblood(saturate(Blood*1.25-.05),bn,c,Smooth,N,gN,Metal); }
 float d=gf2(OPOS.xy*6+OPOS.z*4); Alp=gsee(POS); if(Dis>.001){ float e=d-Dis*1.15+.02; Alp=e>0?Alp:0; em+=float3(6,1.6,.35)*30*smoothstep(.07,0,e); c=lerp(c,.01,smoothstep(.2,.02,e)); }
 oAlb=c; oN=N; Emis=em;
#endif
}
void SurfLeaf_float(float3 POS,float3 NRM,float3 TAN,float3 BIT,float4 UV,float4 VC,bool FF,UnityTexture2D Alb,UnityTexture2D Nor,UnityTexture2D Msk,float4 Tint,float Snow,float Dis,
 out float3 oAlb,out float3 oN,out float Metal,out float Smooth,out float AO,out float3 Emis,out float Alp,out float Trans){
#if GPRE
 oAlb=Tint.rgb; oN=NRM; Metal=0; Smooth=.3; AO=1; Emis=0; Alp=1; Trans=.5;
#else
 float4 a=SAMPLE_TEXTURE2D(Alb.tex,SREP,UV.xy),m=SAMPLE_TEXTURE2D(Msk.tex,SREP,UV.xy); float3 t=gun(SAMPLE_TEXTURE2D(Nor.tex,SREP,UV.xy),1); float3 gN=normalize(NRM); float3 N=normalize(t.x*TAN+t.y*BIT+t.z*gN);
 float v=gn2(POS.xz*.12)*.5+VC.r*.5; oAlb=a.rgb*Tint.rgb*(.72+.5*v); float sn=saturate(Snow)*_GClimate.x*smoothstep(.30,.95,gN.y*.85+(gn2(POS.xz*2.3+POS.y*2)-.5)*1.0+(gn2(UV.xy*70)-.5)*.75+.12); oAlb=lerp(oAlb,float3(.78,.83,.89),saturate(sn)*.85);
 oN=N; Metal=0; Smooth=lerp(m.a*.8,.75,_GClimate.y*.6); Smooth=lerp(Smooth,.3,sn); AO=m.g*VC.a; Emis=0; Trans=lerp(.35,.8,sn); Alp=a.a*gsee(POS);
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
 float k=smoothstep(.38,.62,gf2(P.xz*.045+i*3.7)); float2 v=float2(u.x*.8-u.y*.6,u.x*.6+u.y*.8)*.71+.37; float2 vx=float2(dx.x*.8-dx.y*.6,dx.x*.6+dx.y*.8)*.71,vy=float2(dy.x*.8-dy.y*.6,dy.x*.6+dy.y*.8)*.71;
 float4 a=0,m=0; float2 n=0;
 [branch] if(k<.99){ float w=1-k; a+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,u,i,dx,dy)*w; m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,u,i,dx,dy)*w; n+=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,u,i,dx,dy),1).xy*w; }
 [branch] if(k>.01){ a+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,v,i,vx,vy)*k; m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,v,i,vx,vy)*k; float2 q=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,v,i,vx,vy),1).xy; n+=float2(q.x*.8+q.y*.6,-q.x*.6+q.y*.8)*k; }
 o.c=a.rgb; o.m=m; o.n=float3(n,1); return o; }
GL gcliff(int i,float3 P,float3 gN,float sc){ GL o; float3 w=pow(abs(gN),5); w.y*=.35; w/=dot(w,1); float3 q=P*sc; float2 a1=ddx(q.zy),b1=ddy(q.zy),a3=ddx(q.xy),b3=ddy(q.xy),a2=ddx(q.xz),b2=ddy(q.xz); o.c=0; o.m=0; float3 N=0;
 [branch] if(w.x>.02){ o.c+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,q.zy,i,a1,b1).rgb*w.x; o.m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,q.zy,i,a1,b1)*w.x; float3 t=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,q.zy,i,a1,b1),1.3); N+=float3(0,t.y,t.x)*w.x; }
 [branch] if(w.z>.02){ o.c+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,q.xy,i,a3,b3).rgb*w.z; o.m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,q.xy,i,a3,b3)*w.z; float3 t=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,q.xy,i,a3,b3),1.3); N+=float3(t.x,t.y,0)*w.z; }
 [branch] if(w.y>.02){ o.c+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTAlb,SREP,q.xz,i,a2,b2).rgb*w.y; o.m+=SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTMsk,SREP,q.xz,i,a2,b2)*w.y; float3 t=gun(SAMPLE_TEXTURE2D_ARRAY_GRAD(_GTNor,SREP,q.xz,i,a2,b2),1.3); N+=float3(t.x,0,t.y)*w.y; }
 o.n=N; return o; }
static const float GSC[8]={.09,.22,.075,.33,.3,.26,.24,.13};
#endif
void SurfTerrain_float(float3 POS,float3 NRM,float4 UV,float Dummy,out float3 oAlb,out float3 oN,out float Metal,out float Smooth,out float AO,out float3 Emis){
#if GPRE
 oAlb=.5; oN=NRM; Metal=0; Smooth=.3; AO=1; Emis=0;
#else
 float2 uv=(POS.xz-_GIsland.y)/_GIsland.x; float3 gN=normalize(NRM); float2 ju=uv+(float2(gn2(POS.xz*.9),gn2(POS.zx*.9+5))-.5)*1.6/_GIsland.x;
 float4 c0=SAMPLE_TEXTURE2D_LOD(_GCtl0,SCLA,ju,0),c1=SAMPLE_TEXTURE2D_LOD(_GCtl1,SCLA,ju,0),ax=SAMPLE_TEXTURE2D_LOD(_GAux,SCLA,ju,0); float w[8]={c0.x,c0.y,c0.z,c0.w,c1.x,c1.y,c1.z,c1.w};
 float4 tr=gtrail(POS); float2 dx=ddx(POS.xz),dy=ddy(POS.xz);
 // cover varies with the weather: fresh snow is blended over the ground layers
 float cover=saturate(ax.r*_GClimate.x*1.25+(gf2(POS.xz*.21)-.5)*.7*(1-abs(ax.r*2-1))); cover=lerp(cover,cover*.12,saturate(tr.r*1.35-.25)); float g=0; int j;
 for(j=1;j<8;j++) g+=w[j]; w[0]=0; float inv=(1-0)/max(g,1e-3); for(j=1;j<8;j++) w[j]*=inv; { float st=smoothstep(.76,.58,gN.y+(gn2(POS.xz*.7+POS.y*.4)-.5)*.10); for(j=1;j<8;j++) w[j]*=1-st; w[2]+=st; }
 float3 c=0,n=0; float4 m=0; float tw=0,mx=0; GL L[4]; float W[4]; int cnt=0;
 [loop] for(j=1;j<8&&cnt<3;j++) if(w[j]>.09){ GL l; [branch] if(j==2) l=gcliff(2,POS,gN,GSC[2]); else l=glayer(j,POS,gN,GSC[j],dx*GSC[j],dy*GSC[j]); L[cnt]=l; W[cnt]=w[j]+l.m.b*.6*saturate(w[j]*4); mx=max(mx,W[cnt]); cnt++; }
 [loop] for(j=0;j<cnt;j++){ float b=max(W[j]-mx+.22,0); c+=L[j].c*b; n+=L[j].n*b; m+=L[j].m*b; tw+=b; }
 tw=max(tw,1e-4); c/=tw; n/=tw; m/=tw; float hgt=m.b;
 float wet=saturate(max(_GClimate.y,ax.g)+tr.r*.25*(1-cover)); c*=1-.5*wet; float sm=lerp(m.a,.9,wet*.75*(1-hgt*.6));
 float edge=smoothstep(.0,.36,cover*1.30-(hgt*.30+.21)-saturate((.74-gN.y)*2.4))*smoothstep(.40,.58,gN.y); 
 [branch] if(edge>.004){ GL s=glayer(0,POS,gN,GSC[0],dx*GSC[0],dy*GSC[0]); GL s2=glayer(1,POS,gN,GSC[1],dx*GSC[1],dy*GSC[1]); float k=saturate(tr.r*1.6); float3 sc=lerp(s.c*1.12,s2.c*.98,.35+.4*k); sc=lerp(dot(sc,.333),sc,.55)*float3(.955,.985,1.03); { float bl=gf2(POS.xz*.35); sc=lerp(float3(.79,.825,.875)*(.93+.14*bl),sc,.34+.22*bl); } sc=lerp(sc,sc*float3(.80,.86,.95),k*.55);
  float dist=length(GetCameraRelativePositionWS(POS)); float sp=step(.9955,gh2(floor(POS.xz*120)))*saturate(1-dist/22); c=lerp(c,min(sc,.93),edge); n=lerp(n,float3(s.n.xy*.8+s2.n.xy*.75,1),edge); sm=lerp(sm,.22+.12*s2.m.a+sp*.6,edge); m.g=lerp(m.g,1,edge*.75); }
 // pressed-in tracks: slope of the trail map becomes a normal
 float e=.045; float2 tg=float2(gtrail(POS+float3(e,0,0)).r-gtrail(POS-float3(e,0,0)).r,gtrail(POS+float3(0,0,e)).r-gtrail(POS-float3(0,0,e)).r)*(1.1*ax.r*_GClimate.x+.25);
 float3 N=normalize(float3(gN.x+n.x*.9+tg.x,gN.y,gN.z+n.y*.9+tg.y)); if(c0.z>.5) N=normalize(gN+n*.95);
 float met=0; { float4 t2=gtrail2(POS); gfrost(POS,gN,t2.b,c,sm,N,met); float ol=smoothstep(.35,.6,t2.g+(gn2(POS.xz*6)-.5)*.35); c=lerp(c,float3(.010,.009,.008),ol*.96); sm=lerp(sm,.96,ol); N=normalize(lerp(N,gN,ol*.85)); }
 float bn=gf2(POS.xz*5.5); gblood(tr.g,bn,c,sm,N,gN,met); c=lerp(c,c*float3(.12,.10,.09),saturate(tr.b));
 float ca=_GClimate.w*c1.z; float crk=smoothstep(.055,.0,abs(gf2(POS.xz*.33+gf2(POS.xz*.9)*.6)-.5)); Emis=float3(9,1.7,.18)*42*crk*crk*smoothstep(.55,.95,ca*(1-edge)+gn2(POS.xz*.08)*.35-.1)*(.6+.4*sin(_GClimate.z*.7+POS.x*.2)); Emis+=float3(9,2.1,.3)*30*saturate(tr.a)*gn2(POS.xz*9+_GClimate.z*.6);
 oAlb=c*(.86+.28*ax.b); oN=N; Metal=met; Smooth=sm; AO=m.g*lerp(1,ax.b,.6);
#endif
}
void VertTerrain_float(float3 POS,float3 NRM,float Dummy,out float TFac,out float3 TDis){
#if GPRE
 TFac=1; TDis=0;
#else
 float d=length(GetCameraRelativePositionWS(POS)); TFac=lerp(14,1,saturate((d-3)/27)); float f=saturate(1-(d-14)/14); float4 ax=SAMPLE_TEXTURE2D_LOD(_GAux,SCLA,(POS.xz-_GIsland.y)/_GIsland.x,0); float sn=ax.r*_GClimate.x; float4 t=gtrail(POS);
 float h=(gf2(POS.xz*.9)-.5)*.10*sn+sn*.10-t.r*.24*sn-t.r*.03; TDis=float3(0,1,0)*h*f*saturate(NRM.y*3-1.2);
#endif
}
#endif
