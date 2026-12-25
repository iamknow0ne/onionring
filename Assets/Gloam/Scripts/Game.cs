using UnityEngine; using UnityEngine.Rendering.HighDefinition;
namespace Gloam {
public class Game : MonoBehaviour { public static Game I; public static Vector3 Focus; public Camera cam; public DiffusionProfileSettings foliage;
  void Start(){ I=this; Application.runInBackground=true; var w=new GameObject("world").AddComponent<World>(); w.Build(); var s=new GameObject("sky").AddComponent<Sky>(); var c=Camera.main; cam=c; s.Build(); new GameObject("trail").AddComponent<Trail>(); w.gameObject.AddComponent<Grass>(); At(new Vector3(0,0,-440),new Vector3(0,3,-380)); foreach(var a in System.Environment.GetCommandLineArgs()) if(a=="-bench"){ At(new Vector3(-240,2.2f,-150),new Vector3(-262,10,-70)); Bench.Run(""); } }
  public void At(Vector3 p,Vector3 look,bool rel=true){ if(rel){ p.y+=World.I.H(p.x,p.z); look.y+=World.I.H(look.x,look.z);} cam.transform.position=p; cam.transform.LookAt(look); Focus=World.I.G(p+cam.transform.forward*5); }
}}
