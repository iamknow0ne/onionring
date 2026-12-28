Shader "Gloam/Flame" { Properties { _Tex("light, heat, smoke",2D)="black"{} _Mv("motion",2D)="grey"{} _P("lit from behind, above, right",2D)="black"{} _N("lit from the front, below, left",2D)="black"{} _Grid("cells",Vector)=(8,8,64,0) _MvS("motion scale",Vector)=(.03,.03,0,0) _Int("nits",Float)=9000 _Kind("0 flame 1 burst 2 smoke 3 haze",Float)=0 _Gain("gain",Float)=1 _St("keep out of the history",Float)=0 _Soft("soft",Float)=.35 _Hide("how much the flame hides",Float)=.70 }
 HLSLINCLUDE
 #pragma target 4.5
 #pragma only_renderers d3d11 metal vulkan
 #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
 #include "Packages/com.unity.render-pipelines.high-definition/Runtime/ShaderLibrary/ShaderVariables.hlsl"
 TEXTURE2D(_Tex); TEXTURE2D(_Mv); TEXTURE2D(_P); TEXTURE2D(_N); float4 _GSunC,_GAmbC,_GSunD,_GClimate;
 CBUFFER_START(UnityPerMaterial) float4 _Grid,_MvS; float _Int,_Gain,_Kind,_Soft,_Hide; CBUFFER_END
 // uv.xy place on the card, uv.z frame, uv.w seed; c: rgb tint, a strength; e.xyz glow from the fire below, e.w how far the heat has gone
 struct A{ float3 p:POSITION; float4 c:COLOR; float4 uv:TEXCOORD0; float4 e:TEXCOORD1; }; struct V{ float4 p:SV_POSITION; float4 c:COLOR; float4 uv:TEXCOORD0; float3 w:TEXCOORD1; float4 e:TEXCOORD2; };
 float h2(float2 p){ float3 q=frac(float3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
 float n2(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h2(i),h2(i+float2(1,0)),f.x),lerp(h2(i+float2(0,1)),h2(i+1),f.x),f.y); }
 V vert(A i){ V o; float3 w=TransformObjectToWorld(i.p); o.w=w; o.p=TransformWorldToHClip(w); o.c=i.c; o.uv=i.uv; o.e=i.e; return o; }
 float2 Cell(float2 u,float f){ float2 c=float2(fmod(f,_Grid.x),floor(f/_Grid.x)); u=clamp(u,.004,.996); return float2((c.x+u.x)/_Grid.x,1-(c.y+1-u.y)/_Grid.y); }
 // soot as it cools: straw, orange, blood, nothing
 float3 Soot(float t){ float3 c=lerp(float3(.02,.002,.000),float3(.34,.060,.005),smoothstep(.10,.36,t)); c=lerp(c,float3(.95,.250,.018),smoothstep(.30,.54,t)); c=lerp(c,float3(1.55,.53,.050),smoothstep(.48,.74,t)); c=lerp(c,float3(2.2,1.08,.20),smoothstep(.70,.92,t)); return lerp(c,float3(2.8,1.85,.75),smoothstep(.92,1.08,t)); }
 float Lim(){ float e=_Int*GetCurrentExposureMultiplier(); return 1/(1+e/5.2); }
 float Fade(V i,float s){ float sd=LinearEyeDepth(LoadCameraDepth(i.p.xy),_ZBufferParams),d=LinearEyeDepth(i.p.z,_ZBufferParams); return saturate((sd-d)/s)*saturate((d-.25)*1.4); }
 float4 frag(V i):SV_Target{ float2 u=i.uv.xy; float fr=i.uv.z,f0=floor(fr),k=fr-f0; float F=_Grid.z; int kd=(int)(_Kind+.5);
  if(kd<2){ if(kd==0){ float h=u.y; float t=_GClimate.z; u.x+=(n2(float2(u.x*3+i.uv.w*7,h*2.2-t*1.7))-.5)*.07*h; } float a=fmod(f0,F),b=kd==0?fmod(f0+1,F):min(f0+1,F-1); a=kd==1?min(a,F-1):a; float2 ua=Cell(u,a),ub=Cell(u,b); float2 dx=ddx(i.uv.xy)/_Grid.xy,dy=ddy(i.uv.xy)/_Grid.xy; float2 ma=(SAMPLE_TEXTURE2D_GRAD(_Mv,s_linear_clamp_sampler,ua,dx,dy).rg-.502)*2*_MvS.xy,mb=(SAMPLE_TEXTURE2D_GRAD(_Mv,s_linear_clamp_sampler,ub,dx,dy).rg-.502)*2*_MvS.xy;
   float3 A0=SAMPLE_TEXTURE2D_GRAD(_Tex,s_linear_clamp_sampler,Cell(u-ma*k,a),dx,dy).rgb,B0=SAMPLE_TEXTURE2D_GRAD(_Tex,s_linear_clamp_sampler,Cell(u+mb*(1-k),b),dx,dy).rgb; float3 q=lerp(A0,B0,k); float L=q.r*q.r; float T=q.g*i.e.w; if(kd==1) T=(T-.57)*1.75+.52; else L*=.55+.9*L; float al=i.c.a; float I0=_Int*Lim()*_Gain; float3 c=Soot(T)*L*I0*al*i.c.rgb; { float day=smoothstep(.02,.45,Lim()); c*=float3(1,1-.17*day,1-.25*day); } float foot=kd==0?smoothstep(0,.10,i.uv.y-.30*pow(abs(i.uv.x-.5)*2,2))*smoothstep(.86,.72,i.uv.y)*smoothstep(.40,.34,abs(i.uv.x-.5)):1; c*=foot; float ed=smoothstep(0,.04,i.uv.x)*smoothstep(1,.96,i.uv.x)*smoothstep(1,.95,i.uv.y); float s=q.b*(1-L)*(kd==1?.95:.32)*saturate(al*1.4); float3 sm=float3(.055,.050,.047)*(_GAmbC.rgb+_GSunC.rgb*.25)+Soot(.45)*I0*.012*s; float fd=Fade(i,_Soft)*ed; float hid=saturate(L*_Hide*al+s); hid*=foot; float4 o=float4((c+sm*s)*fd*GetCurrentExposureMultiplier(),hid*fd); if(max(o.a,o.r)<.03) discard; return o; }
  if(kd==2){ float a=min(f0,F-1),b=min(f0+1,F-1); float4 P=lerp(SAMPLE_TEXTURE2D(_P,s_linear_clamp_sampler,Cell(u,a)),SAMPLE_TEXTURE2D(_P,s_linear_clamp_sampler,Cell(u,b)),k),N=lerp(SAMPLE_TEXTURE2D(_N,s_linear_clamp_sampler,Cell(u,a)),SAMPLE_TEXTURE2D(_N,s_linear_clamp_sampler,Cell(u,b)),k); // six pictures of one cloud, each lit from its own side
   float3 X=normalize(ddx(i.w)*ddy(i.uv.y)-ddy(i.w)*ddx(i.uv.y)),Y=normalize(ddy(i.w)*ddx(i.uv.x)-ddx(i.w)*ddy(i.uv.x)); float dt=ddx(i.uv.x)*ddy(i.uv.y)-ddy(i.uv.x)*ddx(i.uv.y); X*=sign(dt);Y*=sign(dt); float3 v=normalize(i.w); float3 l=_GSunD.xyz; float3 q=float3(dot(l,X),dot(l,Y),dot(l,v)); float3 q2=q*q; float sun=dot(q2,float3(q.x>0?P.b:N.b,q.y>0?P.g:N.g,q.z>0?P.r*1.25:N.r)); float sky=(P.g*.55+(P.b+N.b+N.r)*.13+N.g*.06); float3 g=i.e.rgb*Lim()*(abs(Y.y)>.5?(Y.y>0?N.g:P.g):.4); float3 c=i.c.rgb*(_GSunC.rgb*.33*sun+_GAmbC.rgb*1.15*sky+g); float al=P.a*i.c.a*Fade(i,_Soft*3); return float4(c*al*GetCurrentExposureMultiplier(),al); }
  { float t=_GClimate.z; float2 w=float2(n2(float2(u.x*5+i.uv.w*9,u.y*4-t*3.1)),n2(float2(u.x*5+3,u.y*4-t*2.7+i.uv.w*5)))-.5; w+=(float2(n2(float2(u.x*13,u.y*9-t*6)),n2(float2(u.x*13+5,u.y*9-t*5.4)))-.5)*.4; float m=smoothstep(0,.35,u.x)*smoothstep(1,.65,u.x)*smoothstep(0,.12,u.y)*smoothstep(1,.35,u.y)*i.c.a*Fade(i,.5); float2 s=i.p.xy*_ScreenSize.zw+w*.012*m/max(1,LinearEyeDepth(i.p.z,_ZBufferParams)*.22); return float4(SampleCameraColor(s),1)*saturate(m*3); } }
 ENDHLSL
 SubShader { Tags{ "RenderPipeline"="HDRenderPipeline" "Queue"="Transparent+12" "RenderType"="HDUnlitShader" }
  Pass { Name "ForwardOnly" Tags{ "LightMode"="ForwardOnly" } Stencil{ Ref [_St] WriteMask [_St] Comp Always Pass Replace } Blend One OneMinusSrcAlpha, Zero One ZWrite Off ZTest LEqual Cull Off
   HLSLPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   ENDHLSL } }
}
