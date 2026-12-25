using UnityEngine; using System.Collections.Generic;
namespace Gloam {
[System.Serializable] public class ClipInfo { public string name; public AnimationClip clip; public float speed; public Vector2[] win; }
public class ClipLib : ScriptableObject { public ClipInfo[] clips; Dictionary<string,ClipInfo> d; static ClipLib i; public static ClipInfo Get(string n){ if(!i) i=Resources.Load<ClipLib>("clips"); if(i.d==null){ i.d=new Dictionary<string,ClipInfo>(); foreach(var c in i.clips) i.d[c.name]=c; } ClipInfo r; if(!i.d.TryGetValue(n,out r)) Debug.LogError("no clip "+n); return r; } }
}
