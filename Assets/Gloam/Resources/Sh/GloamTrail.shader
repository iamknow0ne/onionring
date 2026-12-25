Shader "Hidden/Gloam/Trail" { Properties{ _MainTex("",2D)="black"{} }
 SubShader { Cull Off ZWrite Off ZTest Always
 CGINCLUDE
 #include "UnityCG.cginc"
 sampler2D _MainTex; float4 _Shift; float4 _St[64]; float4 _Sc[64]; int _N; float4 _Tm;
 struct V{ float4 p:SV_POSITION; float2 u:TEXCOORD0; }; V vert(appdata_img i){ V o; o.p=UnityObjectToClipPos(i.vertex); o.u=i.texcoord; return o; }
 float h2(float2 p){ float3 q=frac(float3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
 float n2(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h2(i),h2(i+float2(1,0)),f.x),lerp(h2(i+float2(0,1)),h2(i+1),f.x),f.y); }
 float4 frag(V i):SV_Target{ float2 s=i.u+_Shift.xy; float4 c=(any(s<0)||any(s>1))?0:tex2D(_MainTex,s); c=max(0,c-float4(_Tm.x,_Tm.y,_Tm.x,_Tm.z));
  float2 w=(i.u-.5)*_Shift.z+float2(_Tm.w,_Shift.w);
  for(int k=0;k<_N;k++){ float2 d=w-_St[k].xy; float an=_Sc[k].w; float r=_St[k].z; float2 q=d; if(an>-9){ float cs=cos(an),sn=sin(an); q=float2(d.x*cs-d.y*sn,(d.x*sn+d.y*cs)*.42); } float l=length(q)/r; if(l<1.4){ float e=_St[k].w; float nz=n2(w*7+e*9)*.5+n2(w*19)*.3; float a=smoothstep(1,.72,l); float sp=smoothstep(.05,.45,(1-l)+(nz-.42)*1.5); c.r=max(c.r,a*_Sc[k].x); c.r=saturate(c.r-(l>1?(1.4-l)*.25*_Sc[k].x*(an>-9?1:.4):0)); c.g=saturate(max(c.g,c.g*.6+sp*_Sc[k].y)); if(_Sc[k].z>0) c.b=max(c.b,smoothstep(1.1,.2,l+nz*.4)*_Sc[k].z); if(e<0) c.a=max(c.a,smoothstep(1,.3,l)*-e); } }
  return c; }
 ENDCG
 Pass { CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #pragma target 4.5
 ENDCG } } }
