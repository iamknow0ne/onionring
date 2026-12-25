#if UNITY_EDITOR
using UnityEngine; using UnityEngine.InputSystem; using UnityEngine.InputSystem.LowLevel; using UnityEngine.InputSystem.DualShock; using System.Collections; using System.Collections.Generic;
namespace Gloam {
// sends the real reports to a real DualSense and listens to what its own motion sensor and trigger motors say back
public class PadTest : MonoBehaviour { public static string log="";
  static List<byte[]> got=new List<byte[]>(); static string seen="";
  static unsafe void On(InputEventPtr e,InputDevice d){ if(!(d is DualSenseGamepadHID)||!e.IsA<StateEvent>()) return; var s=StateEvent.From(e); int n=(int)s->stateSizeInBytes; var b=new byte[n]; var p=(byte*)s->state; for(int i=0;i<n;i++) b[i]=p[i]; seen=s->stateFormat+" "+n+" id "+b[0].ToString("x2"); got.Add(b); }
  static short S(byte[] b,int i){ return (short)(b[i]|b[i+1]<<8); }
  static string Read(){ if(got.Count<4) return "too few reports "+got.Count+" "+seen; int o=2; if(got[0].Length<60) return got.Count+" short reports "+seen; double m=0,v=0; int n=0; var l=new List<double>(); foreach(var b in got){ double x=S(b,o+21),y=S(b,o+23),z=S(b,o+25); l.Add(System.Math.Sqrt(x*x+y*y+z*z)); } foreach(var x in l) m+=x; m/=l.Count; foreach(var x in l) v+=(x-m)*(x-m); var q=got[got.Count-1]; return got.Count+" reports, shake "+System.Math.Sqrt(v/l.Count).ToString("0")+", R2 state "+q[o+41].ToString("x2")+" L2 state "+q[o+42].ToString("x2")+" effects "+q[o+47].ToString("x2"); }
  IEnumerator Start(){ log=""; InputSystem.onEvent+=On; yield return new WaitForSecondsRealtime(1); 
    var steps=new (string,System.Action)[]{ ("still",()=>{}),("low motor",()=>Pad.Play(1,0,1.2f,2)),("still",()=>{}),("high motor",()=>Pad.Play(0,1,1.2f,2)),("still",()=>{}),("off",()=>{ Pad.Kick(true,Trig.Off,1.15f); Pad.Kick(false,Trig.Off,1.15f); }),("wall",()=>{ Pad.Kick(true,Trig.Wall(0,8),1.15f); Pad.Kick(false,Trig.Wall(0,8),1.15f); }),("break",()=>{ Pad.Kick(true,Trig.Break(2,6,8),1.15f); Pad.Kick(false,Trig.Break(2,6,8),1.15f); }),("buzz",()=>{ Pad.Kick(true,Trig.Buzz(0,8,30),1.15f); Pad.Kick(false,Trig.Buzz(0,8,30),1.15f); }),("off",()=>{ Pad.Kick(true,Trig.Off,1.15f); Pad.Kick(false,Trig.Off,1.15f); }) };
    foreach(var s in steps){ got.Clear(); s.Item2(); float e=Time.realtimeSinceStartup+1.2f; while(Time.realtimeSinceStartup<e) yield return null; log+=s.Item1+": "+Read()+"\n"; }
    InputSystem.onEvent-=On; log+="done "+Pad.state+" | pad mode "+Inp.pad; }
} }
#endif
