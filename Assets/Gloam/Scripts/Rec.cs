#if UNITY_EDITOR
using UnityEngine; using System.IO; using System.Collections.Generic;
namespace Gloam {
// writes what the listener hears to a file, so the mix can be measured
public class Rec : MonoBehaviour { static List<float> buf; static int ch=2; static object k=new object(); public static void Go(){ buf=new List<float>(48000*2*70); var l=FindAnyObjectByType<AudioListener>(); if(!l.GetComponent<Rec>()) l.gameObject.AddComponent<Rec>(); }
  void OnAudioFilterRead(float[] d,int c){ ch=c; if(buf==null) return; lock(k){ var q=buf; if(q!=null&&q.Count<48000*2*120) q.AddRange(d); } }
  public static string Stop(string f){ float[] d; lock(k){ d=buf.ToArray(); buf=null; } var b=new byte[d.Length*4]; System.Buffer.BlockCopy(d,0,b,0,b.Length); File.WriteAllBytes("Captures/"+f+".f32",b); return d.Length+" samples, "+ch+" ch, "+AudioSettings.outputSampleRate+" Hz"; } }
}
#endif
