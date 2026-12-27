Shader "Gloam/Fx" {
 Properties { _Tex("Tex",2D)="white"{} _Int("Intensity",Float)=1 _Lit("Lit 0..1",Range(0,1))=0 _Soft("Soft depth",Float)=.6 _Src("src",Float)=5 _Dst("dst",Float)=10 _Cull("cull",Float)=0 _ZT("zt",Float)=4 _Scroll("scroll",Vector)=(0,0,0,0) _Core("Hot core",Range(0,1))=0 _Mode("0 tex,1 disc,2 ring,3 beam,4 wall,5 slash,6 blood",Float)=0 _Near("near fade",Float)=.5 _LumA("alpha from brightness",Float)=0 }
 HLSLINCLUDE
 #pragma target 4.5
 #pragma only_renderers d3d11 metal vulkan
 #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
 #include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
 TEXTURE2D(_Tex); SAMPLER(sampler_Tex); TEXTURE2D(_GSkyVis); float4 _GSunC,_GAmbC,_GSunD,_GClimate,_GRing;
 CBUFFER_START(UnityPerMaterial) float4 _Tex_ST,_Scroll; float _Int,_Lit,_Soft,_Src,_Dst,_Cull,_ZT,_Core,_Mode,_Near,_LumA; CBUFFER_END
 struct A{ float3 p:POSITION; float4 c:COLOR; float4 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V{ float4 p:SV_POSITION; float4 c:COLOR; float4 uv:TEXCOORD0; float3 w:TEXCOORD1; };
 float h2(float2 p){ float3 q=frac(float3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
 float n2(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h2(i),h2(i+float2(1,0)),f.x),lerp(h2(i+float2(0,1)),h2(i+1),f.x),f.y); }
 float f2(float2 p){ return n2(p)*.5+n2(p*2.1+7)*.28+n2(p*4.3+3)*.15+n2(p*9)*.07; }
 V vert(A i){ V o; UNITY_SETUP_INSTANCE_ID(i); float3 w=TransformObjectToWorld(i.p); o.w=w; o.p=TransformWorldToHClip(w); o.c=i.c; o.uv=i.uv; return o; }
 float4 frag(V i):SV_Target{ float t=_GClimate.z; float4 k=1; float2 u=i.uv.xy; int m=(int)(_Mode+.5);
  if(m==0) k=SAMPLE_TEXTURE2D(_Tex,sampler_Tex,u*_Tex_ST.xy+_Tex_ST.zw+_Scroll.xy*t); if(m==0&&_LumA>.5){ k.a=saturate(max(k.r,max(k.g,k.b))*1.15); k.rgb=1; }
  else if(m==1){ float d=length(u*2-1); k.a=pow(saturate(1-d),2); }
  else if(m==2){ float d=length(u*2-1); float an=atan2(u.y-.5,u.x-.5); float br=f2(float2(an*5,d*3-t*.6)); k.a=smoothstep(1,.965,d)*(pow(smoothstep(.55,.965,d),7)*(.35+1.1*br)+pow(smoothstep(.3,.95,d),3)*.05); }
  else if(m==3){ float d=abs(u.x*2-1); k.a=pow(saturate(1-d),1.6)*(.45+.55*f2(float2(u.x*3,u.y*4-t*1.7))); }
  else if(m==4){ float3 P=GetAbsolutePositionWS(i.w); float a0=atan2(P.x-_GRing.x,P.z-_GRing.y),a=abs(a0)*30; a+=(a0>0?1:0)*4*smoothstep(0,5,a)*smoothstep(94.2,89,a); /* mirrored at two points and pulled apart in between: no seam, no symmetry */ // the storm: warped sheets of fire climbing out of a low, dense root, with embers torn loose
   float gy=SAMPLE_TEXTURE2D_LOD(_GSkyVis,s_linear_clamp_sampler,(P.xz+600)/1200,0).b; float hy=max(P.y-gy,0),far_=saturate((_GRing.z-60)/380); float hh=saturate(hy/lerp(30,95,far_)); float2 q=float2(a*.17,hy*lerp(.095,.062,far_)-t*.46); float2 w=float2(n2(q*1.9+float2(t*.10,3)),n2(q*1.9+float2(9.2,-t*.09)))-.5; w+=(float2(n2(q*5.1+float2(2,-t*.5)),n2(q*5.1+float2(-t*.4,7)))-.5)*.42; w*=.85; float2 qn=q+w*1.5; float n=n2(qn)*.62+n2(qn*2.3+7)*.38; float2 qd=q*float2(4.6,2.0)+w*3.4-float2(0,t*.7); float d=n2(qd)*.62+n2(qd*2.2+3)*.38; float2 qr=q*float2(15,4.6)+w*3.6+d*.8-float2(0,t*1.6); float r1=1-abs(n2(qr)*2-1),r2=1-abs(n2(qr*2.3+5)*2-1); float rg=r1*.65+r2*.35; rg=lerp(rg,.6,saturate(length(i.w)/170-.35));
   float f=n*1.12+d*.54+(rg-.55)*.36-.44-hh*.95+.30*smoothstep(.22,0,hh); float body=smoothstep(.04,.42,f); float T=saturate(f*1.25-.05)*lerp(1,.62,hh);
   k.rgb=lerp(float3(.30,.016,.0015),float3(1.0,.150,.012),smoothstep(.0,.38,T)); k.rgb=lerp(k.rgb,float3(1.7,.46,.045),smoothstep(.34,.72,T)); k.rgb=lerp(k.rgb,float3(3.0,1.25,.30),smoothstep(.74,1.05,T)); k.a=body*(.30+.70*smoothstep(.25,.85,rg*.5+d*.7)); k.a*=smoothstep(1,.7,hh);
   { float2 qs=float2(a*.10,hy*.040-t*.20)+w*.7; float sm=smoothstep(.42,.78,n2(qs)*.6+n2(qs*2.4+9)*.4)*smoothstep(.10,.45,hh)*smoothstep(1,.5,u.y)*.62; float3 sc=float3(.030,.020,.016)+float3(.20,.042,.008)*smoothstep(.8,.1,hh)*sm; float ao=k.a+sm*(1-k.a); k.rgb=(k.rgb*k.a+sc*sm*(1-k.a))/max(ao,1e-3); k.a=ao; }
   float2 c0=float2(a*1.15+w.x*3,P.y*1.15-t*2.6); float2 ci=floor(c0); float hs=h2(ci); float2 jt=float2(h2(ci+4.7),h2(ci+8.3))-.5; float em=step(.86,hs)*smoothstep(.07,.0,length((frac(c0)-.5-jt*.7)*float2(1,.5)))*smoothstep(.95,.1,hh); k.rgb=lerp(k.rgb,float3(4.5,1.35,.22),em); k.a=max(k.a,em*.95); }
  else if(m==5){ float e=u.y; float x=saturate(u.x); // steel in motion: a hair-thin lit edge at the front, a faint veil behind it that thins toward the hilt, fine streaks along the arc
   float st=n2(float2(e*46,x*1.1))*.55+n2(float2(e*130+7,x*1.7))*.45; st=smoothstep(.40,.95,st); float front=pow(x,5); float veil=pow(e,2.2)*x*x*(.10+.55*st)*smoothstep(1,.93,e+.06*(1-x)); float lip=smoothstep(.93,.985,e)*smoothstep(1,.99,e)*pow(x,3.5); k.a=veil*.85+lip*.60+front*pow(e,3)*.40*smoothstep(1,.97,e); }
  else if(m==6){ float n=f2(u*5+i.uv.z*13); float d=length(u*2-1); float q=1-d+ (n-.5)*1.1; k.a=smoothstep(.25,.38,q); k.rgb=lerp(float3(.105,.004,.003),float3(.06,.002,.002),smoothstep(.35,.9,q)); }
  else if(m==7){ float d=abs(u.y*2-1); k.a=saturate(pow(saturate(1-d),1.4)*1.3); k.rgb=lerp(float3(.45,.6,1),1,pow(saturate(1-d),3)); }
  float3 c=k.rgb*i.c.rgb; if(m!=4) c+=_Core*pow(k.a,4)*max(i.c.r,max(i.c.g,i.c.b));
  float3 L=c*(_GAmbC.rgb+_GSunC.rgb*.32*(m==6?1+3*pow(saturate(n2(u*11)),6):1)); c=lerp(c*_Int,L,_Lit); if(m==5) c=i.c.rgb*(_GAmbC.rgb*.8+_GSunC.rgb*.3+1.1); float a=k.a*i.c.a; if(m==5) a*=.80;
  if(_Soft>0){ float sd=LinearEyeDepth(LoadCameraDepth(i.p.xy),_ZBufferParams); float d=LinearEyeDepth(i.p.z,_ZBufferParams); a*=saturate((sd-d)/_Soft)*saturate((d-.2)/_Near); }
  return float4(c*GetCurrentExposureMultiplier(),a); }
 // snowfall / ash / rain: one static mesh wrapped round the camera
 float4 _GFall,_GFallC; // xyz velocity, w box; c: a = amount
 V vsnow(A i){ V o; float3 s=i.p; float B=_GFall.w; float3 v=_GFall.xyz; float ph=i.c.r*6.28; float sp=.75+i.c.g*.5; float3 P=s*B+v*sp*_GClimate.z+float3(sin(_GClimate.z*.9+ph),0,cos(_GClimate.z*.7+ph*1.7))*.35*i.c.b; float3 cam=_WorldSpaceCameraPos; float3 r=frac((P-cam)/B+.5)-.5; r*=B; float3 fw=normalize(r); float d=length(r);
  float3 vel=v*sp; float3 up=normalize(vel+float3(0,1e-3,0)); float st=_Near; float3 side=normalize(cross(up,fw)); float3 u2=lerp(cross(fw,side),up,saturate(st)); float sz=lerp(.005,.0135,i.c.b)*_Soft*(1+d*.018); float3 w=r+side*i.uv.x*sz+u2*i.uv.y*sz*(1+st*length(vel)*.55); o.w=w; o.p=TransformWorldToHClip(w); o.uv=i.uv*.5+.5; float on=step(i.c.a,_GFallC.a); o.c=float4(_GFallC.rgb,on*saturate((d-.7)*1.2)*saturate((B*.5-d)*.25)); if(on<.5) o.p=0; return o; }
 float4 fsnow(V i):SV_Target{ float d=length(i.uv.xy*2-1); float a=pow(saturate(1-d),1.3)*i.c.a; float sd=LinearEyeDepth(LoadCameraDepth(i.p.xy),_ZBufferParams); a*=step(LinearEyeDepth(i.p.z,_ZBufferParams),sd); float3 c=i.c.rgb*lerp(_GAmbC.rgb*1.25+_GSunC.rgb*.22,_Int,_Lit); return float4(c*GetCurrentExposureMultiplier(),a); }
 ENDHLSL
 SubShader { Tags{ "RenderPipeline"="HDRenderPipeline" "Queue"="Transparent+10" "RenderType"="HDUnlitShader" }
  Pass { Name "ForwardOnly" Tags{ "LightMode"="ForwardOnly" } Blend [_Src] [_Dst], Zero One ZWrite Off ZTest [_ZT] Cull [_Cull]
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #pragma multi_compile_instancing
   ENDHLSL } }
}
