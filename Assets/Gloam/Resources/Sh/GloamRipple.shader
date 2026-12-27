// real waves on small water: a height field stepped sixty times a second, thrown back by the banks. r height in metres, g the height before, b foam
Shader "Hidden/Gloam/Ripple" { Properties{ _MainTex("",2D)="black"{} _Bed("",2D)="black"{} }
 SubShader { Cull Off ZWrite Off ZTest Always
 CGINCLUDE
 #include "UnityCG.cginc"
 #pragma target 4.5
 sampler2D _MainTex,_Bed; float4 _MainTex_TexelSize,_Shift,_Win,_K; float4 _A[128],_B[128];
 struct V{ float4 p:SV_POSITION; float2 u:TEXCOORD0; }; V vert(appdata_img i){ V o; o.p=UnityObjectToClipPos(i.vertex); o.u=i.texcoord; return o; }
 float4 T(float2 s){ return any(s<0)||any(s>1)?0:tex2Dlod(_MainTex,float4(s,0,0)); }
 float wet(float2 u){ return tex2Dlod(_Bed,float4(u,0,0)).r; } // depth of water here, under nought on land
 float4 step_(V i):SV_Target{ float2 s=i.u+_Shift.xy; float4 c=T(s); if(wet(i.u)<=0) return 0; float2 e=float2(_MainTex_TexelSize.x,0); float l=0; float2 d[4]={e.xy,-e.xy,e.yx,-e.yx}; [unroll] for(int k=0;k<4;k++) l+=wet(i.u+d[k])<=0?c.r:T(s+d[k]).r; l=l-4*c.r;
  float v=(c.r-c.g)*_K.y; float dp=saturate(wet(i.u)/.25); float h=c.r+v+_K.x*lerp(.45,1,dp)*l; h*=_K.z; h=clamp(h,-.12,.12); float2 q=abs(i.u-.5); h*=smoothstep(.5,.47,max(q.x,q.y)); float f=c.b*_K.w+saturate(abs(l)*9-.10)*.10; return float4(h,c.r*smoothstep(.5,.47,max(q.x,q.y)),min(f,1),0); }
 struct S{ float4 p:SV_POSITION; float2 q:TEXCOORD0; nointerpolation float4 b:TEXCOORD1; };
 S vs(uint id:SV_VertexID){ uint k=id/6,v=id%6; float2 c=float2(v==1||v==2||v==4?1:-1,v==2||v==4||v==5?1:-1); float4 a=_A[k]; float2 w=a.xy+c*a.z*2; float2 u=(w-_Win.xy)/_Win.z+.5; S o; o.p=float4(u*2-1,0,1);
 #if UNITY_UV_STARTS_AT_TOP
  o.p.y=-o.p.y;
 #endif
  o.q=c*2; o.b=float4(a.w,_B[k].xyz); return o; }
 // water is pushed aside, not made: what goes down in the middle comes up round it
 float4 push(S i):SV_Target{ float r2=dot(i.q,i.q); float g=exp(-r2*2); float h=(2*r2-1)*g; float dir=dot(i.q,i.b.zw)*g*1.6; return float4(i.b.x*(h*(1-saturate(length(i.b.zw)))+dir),0,i.b.y*g,0); }
 ENDCG
 Pass { CGPROGRAM
 #pragma vertex vert
 #pragma fragment step_
 ENDCG }
 Pass { Blend One One
 CGPROGRAM
 #pragma vertex vs
 #pragma fragment push
 ENDCG }
} }
