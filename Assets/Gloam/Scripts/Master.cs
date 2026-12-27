using UnityEngine;
namespace Gloam {
// last stage of the sound: the lowest rumble taken out, and a limiter so a crowd of blows never distorts
public class Master : MonoBehaviour { float[] a=new float[2],b=new float[2]; float g=1; float k1=.4f,k2=.02f,rel=.0002f; void Awake(){ float sr=AudioSettings.outputSampleRate; k1=1-Mathf.Exp(-2*Mathf.PI*4200/sr); k2=1-Mathf.Exp(-2*Mathf.PI*38/sr); rel=1-Mathf.Exp(-1f/(sr*.18f)); }
  void OnAudioFilterRead(float[] d,int c){ if(c>2) return; for(int i=0;i<d.Length;i+=c){ float pk=0; for(int j=0;j<c;j++){ float x=d[i+j]; a[j]+=(x-a[j])*k1; b[j]+=(x-b[j])*k2; float y=x+(x-a[j])*.3f-b[j]*.6f; d[i+j]=y; float q=y<0?-y:y; if(q>pk) pk=q; } float want=pk*g>.89f?.89f/pk:1; if(want<g) g=want; else g+=(1-g)*rel; for(int j=0;j<c;j++) d[i+j]*=g; } } }
}
