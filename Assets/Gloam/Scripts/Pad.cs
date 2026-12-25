using UnityEngine; using UnityEngine.InputSystem; using UnityEngine.InputSystem.LowLevel; using UnityEngine.InputSystem.Utilities; using UnityEngine.InputSystem.DualShock; using System.Collections.Generic; using System.Runtime.InteropServices;
namespace Gloam {
// trigger resistance, in the DualSense's own terms: ten zones along the pull
public struct Trig { public byte[] b; public string key;
  static Trig N(string k,params byte[] v){ var r=new byte[11]; for(int i=0;i<v.Length&&i<11;i++) r[i]=v[i]; return new Trig{b=r,key=k}; }
  public static readonly Trig Off=N("off",0x05);
  // a steady push back from one point on
  public static Trig Wall(int from,int force){ force=Scale(force); if(force<1) return Off; uint z=0; int a=0; for(int i=Mathf.Clamp(from,0,9);i<10;i++){ z|=(uint)(force-1)<<(3*i); a|=1<<i; } return N("w"+from+force,0x21,(byte)a,(byte)(a>>8),(byte)z,(byte)(z>>8),(byte)(z>>16),(byte)(z>>24)); }
  // resistance that builds the further you pull, like a bow
  public static Trig Draw(int from,int lo,int hi){ lo=Scale(lo);hi=Scale(hi); if(hi<1) return Off; uint z=0; int a=0; for(int i=from;i<10;i++){ int f=Mathf.Clamp(Mathf.RoundToInt(Mathf.Lerp(lo,hi,(i-from)/(9f-from))),1,8); z|=(uint)(f-1)<<(3*i); a|=1<<i; } return N("d"+from+lo+hi,0x21,(byte)a,(byte)(a>>8),(byte)z,(byte)(z>>8),(byte)(z>>16),(byte)(z>>24)); }
  // a click that gives way: start 2..7, end start+1..8
  public static Trig Break(int st,int en,int force){ force=Scale(force); if(force<1) return Off; st=Mathf.Clamp(st,2,7); en=Mathf.Clamp(en,st+1,8); int a=(1<<st)|(1<<en); return N("b"+st+en+force,0x25,(byte)a,(byte)(a>>8),(byte)(force-1)); }
  public static Trig Buzz(int from,int amp,int hz){ amp=Scale(amp); if(amp<1) return Off; uint z=0; int a=0; for(int i=from;i<10;i++){ z|=(uint)(amp-1)<<(3*i); a|=1<<i; } return N("z"+from+amp+hz,0x26,(byte)a,(byte)(a>>8),(byte)z,(byte)(z>>8),(byte)(z>>16),(byte)(z>>24),0,0,(byte)hz); }
  static int Scale(int f){ return Mathf.Clamp(Mathf.RoundToInt(f*Cfg.C.triggers),0,8); } }
public class Pad : MonoBehaviour { public static Pad I; struct Fx1 { public float t,dur,lo,hi,atk; public int kind; } List<Fx1> l=new List<Fx1>(); float lo0,hi0; public Trig L=Trig.Off,R=Trig.Off; Trig Lt,Rt; float LtT,RtT; Color bar=new Color(.2f,.3f,.8f); byte[] last; float next,beat; int seq; Gamepad on; public static string state="no controller"; public static float Low,High; bool wasPad;
  // the controller's own motion sensor, in degrees a second, with its slow drift taken out
  public static Vector2 Gyro; static Vector2 gAcc,gBias; static int gN; static float still; 
  void Awake(){ I=this; InputSystem.onEvent+=Motion; } void OnDestroy(){ InputSystem.onEvent-=Motion; }
  static unsafe void Motion(InputEventPtr e,InputDevice d){ if(Cfg.C.gyro==0||!(d is DualSenseGamepadHID)||!e.IsA<StateEvent>()) return; var s=StateEvent.From(e); int o=IsBT(d)?2:1; if(s->stateSizeInBytes<o+27) return; var p=(byte*)s->state; float gx=(short)(p[o+15]|p[o+16]<<8)*.061f,gy=(short)(p[o+17]|p[o+18]<<8)*.061f; if(Mathf.Abs(gx)>1900||Mathf.Abs(gy)>1900) return; gAcc+=new Vector2(-gy,gx); gN++; }
  static void Turn(float dt){ if(gN>0){ var g=gAcc/gN; gAcc=Vector2.zero; gN=0; if((g-gBias).magnitude<3){ still+=dt; if(still>.4f) gBias=Vector2.Lerp(gBias,g,1-Mathf.Exp(-1.5f*dt)); } else still=0; var q=g-gBias; float m=q.magnitude; Gyro=m<.9f?Vector2.zero:q*Mathf.Clamp01((m-.9f)/2.2f); gIdle=0; } else if((gIdle+=dt)>.1f) Gyro=Vector2.zero; } static float gIdle;
  // kind 0: hit and fade, 1: swell, 2: tick, 3: rumble that wavers
  public static void Play(float low,float high,float dur,int kind=0,float delay=0){ if(I==null||Inp.bot||!Inp.pad||I.l.Count>12) return; I.l.Add(new Fx1{t=-delay,dur=dur,lo=low,hi=high,kind=kind}); }
  public static void Hold(float low,float high){ if(I){ I.lo0=Mathf.Max(I.lo0,low); I.hi0=Mathf.Max(I.hi0,high); } }
  // short-lived trigger kick over the standing setting
  public static void Kick(bool right,Trig t,float dur){ if(!I) return; if(right){ I.Rt=t; I.RtT=dur; } else { I.Lt=t; I.LtT=dur; } }
  public static void Set(Trig left,Trig right){ if(I){ I.L=left; I.R=right; } }
  public static void Light(Color c){ if(I) I.bar=c; }
  void Update(){ float dt=Time.unscaledDeltaTime; Turn(dt); float lo=lo0,hi=hi0; lo0=hi0=0; for(int i=l.Count-1;i>=0;i--){ var f=l[i]; f.t+=dt; if(f.t>=f.dur){ l.RemoveAt(i); continue; } l[i]=f; if(f.t<0) continue; float k=f.t/f.dur; float e=f.kind==0?Mathf.Pow(1-k,1.6f):f.kind==1?k*k:f.kind==2?1:(1-k)*(.55f+.45f*Mathf.Sin(f.t*47)); lo=Mathf.Max(lo,f.lo*e); hi=Mathf.Max(hi,f.hi*e); } float g=Cfg.C.haptics*(Game.I&&Game.I.mode=="pause"?0:1); Low=Mathf.Clamp01(lo*g); High=Mathf.Clamp01(hi*g); if((LtT-=dt)<0) Lt=default(Trig); if((RtT-=dt)<0) Rt=default(Trig);
    var G=Gamepad.current; if(G!=on){ on=G; last=null; state=G==null?"no controller":G.displayName; } if(G==null) return; if((next-=dt)>0) return; next=.012f; var ds=G as DualSenseGamepadHID; if(ds==null){ G.SetMotorSpeeds(Low,High); return; }
#if UNITY_EDITOR || UNITY_STANDALONE
    Send(ds,IsBT(ds));
#endif
  }
  void OnDisable(){ Quiet(); } void OnApplicationQuit(){ Quiet(); } void OnApplicationFocus(bool f){ if(!f) Quiet(); }
  void Quiet(){ l.Clear(); lo0=hi0=Low=High=0; var a=L; var b=R; L=R=Trig.Off; Lt=Rt=default(Trig); LtT=RtT=0; var G=Gamepad.current; var ds=G as DualSenseGamepadHID; last=null; if(ds!=null) Send(ds,IsBT(ds)); else if(G!=null) G.ResetHaptics(); L=a;R=b; last=null; }
  // over Bluetooth the report is longer, numbered and signed
  static bool IsBT(InputDevice d){ int o=OutSize(d); return o>64; }
  [System.Serializable] class Caps { public int outputReportSize,inputReportSize; } static InputDevice cd; static int cs; static int OutSize(InputDevice d){ if(d==cd) return cs; cd=d; try{ cs=JsonUtility.FromJson<Caps>(d.description.capabilities).outputReportSize; }catch{ cs=48; } state=d.displayName+(cs>64?" over Bluetooth":" over USB")+" (report "+cs+")"; return cs; }
  // the 47 bytes both kinds of report share
  public static byte[] Common(float low,float high,Trig L,Trig R,Color c,bool light,int players){ var b=new byte[47]; b[0]=0x01|0x02|0x04|0x08; b[1]=0x04|0x10; b[2]=(byte)(high*255); b[3]=(byte)(low*255); System.Array.Copy(R.b??Trig.Off.b,0,b,10,11); System.Array.Copy(L.b??Trig.Off.b,0,b,21,11); b[38]=0x02; b[41]=0x02; b[42]=0; b[43]=(byte)players; float k=light?1:0; b[44]=(byte)(Mathf.Clamp01(c.r)*255*k); b[45]=(byte)(Mathf.Clamp01(c.g)*255*k); b[46]=(byte)(Mathf.Clamp01(c.b)*255*k); return b; }
  public static uint Crc(byte[] d,int n){ uint c=0xFFFFFFFF; System.Action<byte> A=x=>{ c^=x; for(int k=0;k<8;k++) c=(c&1)!=0?(c>>1)^0xEDB88320:c>>1; }; A(0xA2); for(int i=0;i<n;i++) A(d[i]); return ~c; }
  public static byte[] Report(byte[] common,bool bt,int seq){ if(!bt){ var u=new byte[48]; u[0]=2; System.Array.Copy(common,0,u,1,47); return u; } var r=new byte[78]; r[0]=0x31; r[1]=(byte)((seq&15)<<4); r[2]=0x10; System.Array.Copy(common,0,r,3,47); uint c=Crc(r,74); r[74]=(byte)c;r[75]=(byte)(c>>8);r[76]=(byte)(c>>16);r[77]=(byte)(c>>24); return r; }
  float keep; void Send(DualSenseGamepadHID ds,bool bt){ var com=Common(Low,High,Lt.b!=null?Lt:L,Rt.b!=null?Rt:R,bar,Cfg.C.light,0); keep+=.012f; bool same=last!=null&&keep<1; if(same) for(int i=0;i<47;i++) if(com[i]!=last[i]){ same=false; break; } if(same) return; keep=0; last=com; var rep=Report(com,bt,seq++); Hid(ds,rep); }
  static unsafe void Hid(InputDevice d,byte[] r){ int want=Application.platform==RuntimePlatform.WindowsPlayer||Application.platform==RuntimePlatform.WindowsEditor?OutSize(d):0; if(want>r.Length){ var z=new byte[want]; System.Array.Copy(r,z,r.Length); r=z; } int head=InputDeviceCommand.BaseCommandSize; byte* p=stackalloc byte[head+r.Length]; var c=(InputDeviceCommand*)p; *c=new InputDeviceCommand(new FourCC('H','I','D','O'),head+r.Length); for(int i=0;i<r.Length;i++) p[head+i]=r[i]; d.ExecuteCommand(ref *c); }
}
}
