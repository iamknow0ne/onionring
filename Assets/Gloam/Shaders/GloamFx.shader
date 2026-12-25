Shader "Gloam/Fx" {
 Properties { _Tex("Tex",2D)="white"{} _Int("Intensity",Float)=1 _Lit("Lit 0..1",Range(0,1))=0 _Soft("Soft depth",Float)=.6 _Src("src",Float)=5 _Dst("dst",Float)=10 _Cull("cull",Float)=0 _ZT("zt",Float)=4 _Scroll("scroll",Vector)=(0,0,0,0) _Core("Hot core",Range(0,1))=0 _Mode("0 tex,1 disc,2 ring,3 beam,4 wall,5 slash,6 blood",Float)=0 _Near("near fade",Float)=.5 _LumA("alpha from brightness",Float)=0 }
 HLSLINCLUDE
 #pragma target 4.5
 #pragma only_renderers d3d11 metal vulkan
 #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
 #include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
 TEXTURE2D(_Tex); SAMPLER(sampler_Tex); float4 _GSunC,_GAmbC,_GSunD,_GClimate,_GRing;
 CBUFFER_START(UnityPerMaterial) float4 _Tex_ST,_Scroll; float _Int,_Lit,_Soft,_Src,_Dst,_Cull,_ZT,_Core,_Mode,_Near,_LumA; CBUFFER_END
 struct A{ float3 p:POSITION; float4 c:COLOR; float4 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V{ float4 p:SV_POSITION; float4 c:COLOR; float4 uv:TEXCOORD0; float3 w:TEXCOORD1; };
 float h2(float2 p){ float3 q=frac(float3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
 float n2(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h2(i),h2(i+float2(1,0)),f.x),lerp(h2(i+float2(0,1)),h2(i+1),f.x),f.y); }
 float f2(float2 p){ return n2(p)*.5+n2(p*2.1+7)*.28+n2(p*4.3+3)*.15+n2(p*9)*.07; }
 V vert(A i){ V o; UNITY_SETUP_INSTANCE_ID(i); float3 w=TransformObjectToWorld(i.p); o.w=w; o.p=TransformWorldToHClip(w); o.c=i.c; o.uv=i.uv; return o; }
 float4 frag(V i):SV_Target{ float t=_GClimate.z; float4 k=1; float2 u=i.uv.xy; int m=(int)(_Mode+.5);
  if(m==0) k=SAMPLE_TEXTURE2D(_Tex,sampler_Tex,u*_Tex_ST.xy+_Tex_ST.zw+_Scroll.xy*t); if(m==0&&_LumA>.5){ k.a=saturate(max(k.r,max(k.g,k.b))*1.15); k.rgb=1; }
  else if(m==1){ float d=length(u*2-1); k.a=pow(saturate(1-d),2); }
  else if(m==2){ float d=length(u*2-1); k.a=smoothstep(.62,.93,d)*smoothstep(1,.95,d)*(.5+.5*f2(u*7)); }
  else if(m==3){ float d=abs(u.x*2-1); k.a=pow(saturate(1-d),1.6)*(.45+.55*f2(float2(u.x*3,u.y*4-t*1.7))); }
  else if(m==4){ float3 P=GetAbsolutePositionWS(i.w); float a=atan2(P.x-_GRing.x,P.z-_GRing.y)*30; float n=f2(float2(a*.8+t*.35,P.y*.10-t*.35))*f2(float2(a*.23-t*.1,P.y*.035-t*.12))*2.3; k.a=saturate(n-.18)*smoothstep(1,.25,u.y)*smoothstep(-.02,.02,u.y); k.rgb=lerp(float3(.95,.22,.05),float3(1.0,.42,.12),n)*(1+3*pow(saturate(n-.55),2)); }
  else if(m==5){ float e=u.y; float n=f2(float2(u.x*3.5-t*2,u.y*9)); k.a=pow(smoothstep(.1,1,u.x),1.6)*(pow(e,3.2)*.85+.10*e)*(.25+1.1*n)*smoothstep(1,.965,e); }
  else if(m==6){ float n=f2(u*5+i.uv.z*13); float d=length(u*2-1); float q=1-d+ (n-.5)*1.1; k.a=smoothstep(.25,.38,q); k.rgb=lerp(float3(.105,.004,.003),float3(.06,.002,.002),smoothstep(.35,.9,q)); }
  else if(m==7){ float d=abs(u.y*2-1); k.a=saturate(pow(saturate(1-d),1.4)*1.3); k.rgb=lerp(float3(.45,.6,1),1,pow(saturate(1-d),3)); }
  float3 c=k.rgb*i.c.rgb; c+=_Core*pow(k.a,4)*max(i.c.r,max(i.c.g,i.c.b));
  float3 L=c*(_GAmbC.rgb+_GSunC.rgb*.32*(m==6?1+3*pow(saturate(n2(u*11)),6):1)); c=lerp(c*_Int,L,_Lit); if(m==5) c=i.c.rgb*(_GAmbC.rgb*.8+_GSunC.rgb*.3+1.1); float a=k.a*i.c.a; if(m==5) a*=.62;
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
