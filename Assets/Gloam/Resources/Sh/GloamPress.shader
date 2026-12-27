// what has been pressed into the ground round the hero, to the centimetre. r how deep, g loose snow pushed up beside it, b melt, a churned grain
Shader "Hidden/Gloam/Press" { Properties{ _MainTex("",2D)="black"{} }
 SubShader { Cull Off ZWrite Off ZTest Always
 CGINCLUDE
 #include "UnityCG.cginc"
 #pragma target 4.5
 sampler2D _MainTex; float4 _Shift,_Win,_Fade; float4 _A[64],_B[64],_C[64];
 float h2(float2 p){ float3 q=frac(float3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return frac((q.x+q.y)*q.z); }
 float n2(float2 p){ float2 i=floor(p),f=frac(p); f=f*f*(3-2*f); return lerp(lerp(h2(i),h2(i+float2(1,0)),f.x),lerp(h2(i+float2(0,1)),h2(i+1),f.x),f.y); }
 struct V{ float4 p:SV_POSITION; float2 u:TEXCOORD0; }; V vert(appdata_img i){ V o; o.p=UnityObjectToClipPos(i.vertex); o.u=i.texcoord; return o; }
 // scroll with the hero; new snow and wind fill what is old, softening the walls first
 float4 move(V i):SV_Target{ float2 s=i.u+_Shift.xy; if(any(s<0)||any(s>1)) return 0; float4 c=tex2D(_MainTex,s); if(_Fade.x+_Fade.y+_Fade.z<=0) return c; float e=_Win.w/_Win.z; float4 q=(tex2D(_MainTex,s+float2(e,0))+tex2D(_MainTex,s-float2(e,0))+tex2D(_MainTex,s+float2(0,e))+tex2D(_MainTex,s-float2(0,e)))*.25; float2 w=(i.u-.5)*_Win.z+_Win.xy; float k=.5+n2(w*2.1); c=lerp(c,q,_Fade.w); return max(0,c-float4(_Fade.x,_Fade.y,_Fade.z,_Fade.y)*k); }
 struct S{ float4 p:SV_POSITION; float2 q:TEXCOORD0; float2 w:TEXCOORD1; nointerpolation uint k:TEXCOORD2; };
 // a: centre, half length, half width. b: depth, rim, kind, heading. c: seed, melt, side, spare
 S vs(uint id:SV_VertexID){ uint k=id/6,v=id%6; float2 c=float2(v==1||v==2||v==4?1:-1,v==2||v==4||v==5?1:-1); float4 a=_A[k],b=_B[k]; int t=(int)b.z; float2 h=t==6?a.zz*2.4:t==4||t==7?float2(a.w*1.9+.05,a.z+a.w*1.9+.05):t==5?float2(a.w,a.z)*1.5+.05:float2(a.w+.13,a.z+.13)*1.05; float2 q=c*h; float sn=sin(b.w),cs=cos(b.w); float2 w=a.xy+q.x*float2(cs,-sn)+q.y*float2(sn,cs); float2 u=(w-_Win.xy)/_Win.z+.5; S o; o.p=float4(u*2-1,0,1);
 #if UNITY_UV_STARTS_AT_TOP
  o.p.y=-o.p.y;
 #endif
  o.q=q; o.w=w; o.k=k; return o; }
 float ell(float2 q,float2 r){ return (length(q/r)-1)*min(r.x,r.y); }
 float smin(float a,float b,float k){ float h=saturate(.5+.5*(b-a)/k); return lerp(b,a,h)-k*h*(1-h); }
 // returns press, pile, melt, grain; wipe is how much of the loose snow under it is trodden flat
 float4 shape(S i,out float wipe){ float4 a=_A[i.k],b=_B[i.k],c=_C[i.k]; float2 q=i.q; int t=(int)b.z; float D=b.x,R=b.y; float n=n2(i.w*31+c.x*17),n3=n2(i.w*83+c.x*7),nb=n2(i.w*11+c.x*5); float pr=0,pl=0; wipe=0;
  if(t==1){ // a boot: ball, waist, heel; the heel lands first and the toe pushes off
   float s=a.z/.15; q/=s; q.x*=c.z; float d=smin(ell(q-float2(.005+.10*max(0,q.y-.04)*0,.052),float2(.058,.092)),ell(q-float2(-.003,-.100),float2(.043,.047)),.045); d+=(n-.5)*.010*(.4+D)+(n3-.5)*.004; pr=smoothstep(.007,-.011,d); float2 hb=frac(q/.021)-.5; float nail=smoothstep(.30,.16,length(hb))*step(d,-.010); pr*=D*(1+.13*saturate(q.y*8)+.10*smoothstep(-.05,-.11,q.y)-.05*smoothstep(.004,.0,abs(d+.012))+.035*nail);
   float back=.55+.75*saturate(-q.y*7+.1)+.35*saturate(q.y*9-.8); pl=R*exp(-pow((d-.020)/.017,2))*(.25+1.1*n)*back; pl=max(pl,R*.85*smoothstep(.70,.80,n3)*saturate(1-(d-.01)/.095)*step(.012,d)*back); wipe=smoothstep(.006,-.006,d); }
  else if(t==2){ float d=length(q*float2(1.04,.94))/a.w; d=(d-1)*a.w+(n-.5)*.010; pr=smoothstep(.008,-.012,d); float frog=smoothstep(.45,.15,length((q-float2(0,-.008))/a.w)); pr*=D*(1-.22*frog*step(q.y,.02)); pl=R*exp(-pow((d-.024)/.020,2))*(.3+1.1*n)*(.6+.8*saturate(-q.y*8)); pl=max(pl,R*smoothstep(.68,.8,n3)*saturate(1-d/.11)*step(.012,d)); wipe=smoothstep(.006,-.006,d); }
  else if(t==3){ float s=a.z/.07; q/=s; float d=ell(q-float2(0,-.026),float2(.036,.028)); [unroll] for(int j=0;j<4;j++){ float x=(j-1.5)*.027; d=min(d,ell(q-float2(x,.036-abs(j-1.5)*.012),float2(.0125,.020))); d=min(d,ell(q-float2(x*1.12,.066-abs(j-1.5)*.015),float2(.0035,.009))); } d+=(n3-.5)*.004; pr=D*smoothstep(.006,-.006,d); pl=R*exp(-pow((d-.013)/.012,2))*(.3+n); wipe=smoothstep(.005,-.004,d); }
  else if(t==4||t==7){ float y=max(abs(q.y)-a.z,0); float r=length(float2(q.x,y))/a.w; float al=saturate((q.y+a.z)/(2*a.z+1e-3)); r+=(n-.5)*(t==7?.35:.55)+(nb-.5)*.25; float dp=t==7?1:lerp(1,.55,al*c.w); pr=D*dp*smoothstep(1.05,t==7?.1:.35,r); float sd=t==7?1:1; pl=R*exp(-pow((r-1.30)/.32,2))*(.2+1.2*n)*sd; pl=max(pl,R*smoothstep(.72,.82,n3)*step(1.15,r)*saturate(1.9-r)); wipe=smoothstep(1.05,.8,r)*.9; }
  else if(t==5){ float r=length(q/float2(a.w,a.z)); r+=(nb-.5)*.30+(n-.5)*.14; pr=D*smoothstep(1.02,.62,r)*(.86+.28*nb); pl=R*exp(-pow((r-1.14)/.13,2))*(.25+1.1*n); wipe=smoothstep(1,.8,r)*.85; }
  else if(t==6){ float l=length(q)/a.z; float an=atan2(q.y,q.x); float ray=n2(float2(an*5.5+c.x*9,c.x))*.6+n2(float2(an*13+c.x*3,2))*.4; float r=l+(nb-.5)*.22+(ray-.5)*.18; pr=D*smoothstep(1.0,.15,r); pl=R*exp(-pow((r-1.05)/.17,2))*(.55+.8*n); pl=max(pl,R*.8*smoothstep(.45,.85,ray)*smoothstep(2.3,1.0,l)*step(.95,l)*(.3+n)); pl=max(pl,R*smoothstep(.70,.80,n3)*smoothstep(2.3,.9,l)*step(.9,l)); pl*=.35+1.3*nb; wipe=smoothstep(1,.7,r); }
  else { float r=length(q)/a.w+(n-.5)*.5; pl=R*smoothstep(1.1,.3,r); }
  float m=pr/max(D,1e-3); return float4(pr,saturate(pl),c.y*saturate(m*1.2+(n-.5)*.4*step(.01,m)),saturate(max(m*(t==1||t==2?.35:.8),pl))); }
 float4 wipe(S i):SV_Target{ float w; float4 s=shape(i,w); return float4(0,w,0,0); }
 float4 press(S i):SV_Target{ float w; return shape(i,w); }
 ENDCG
 Pass { CGPROGRAM
 #pragma vertex vert
 #pragma fragment move
 ENDCG }
 Pass { Blend Zero OneMinusSrcColor
 CGPROGRAM
 #pragma vertex vs
 #pragma fragment wipe
 ENDCG }
 Pass { BlendOp Max Blend One One
 CGPROGRAM
 #pragma vertex vs
 #pragma fragment press
 ENDCG } } }
