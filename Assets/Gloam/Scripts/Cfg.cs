using UnityEngine; using UnityEngine.Rendering; using System.IO;
namespace Gloam {
// everything the player can choose, kept apart from progress so a wiped run never touches it
[System.Serializable] public class Cfg { public int v=1; public bool tutDone,introSeen;
  // graphics
  public int preset=2; public bool auto=true; public int target=60; public float resMax=.85f,resMin=.5f; public int upscale=0,shadow=2,gi=1,clouds=2,fog=2,refl=1,ao=2,grass=2,view=2,tex=2,parts=2; public bool contact=true; public float blur=.22f,bloom=1,grain=.4f,vign=1,aberr=.5f,dof=.5f,sharp_=.4f; public int film=1;
  // display
  public int w,h,win=0,vsync=0,cap=120; public float bright=0,contrast=0,fov=52; public bool fps;
  // sound
  public float master=.8f,music=.8f,sfx=1,amb=.9f,ui=.8f; public bool mono,mute=true;
  // controls
  public float mouseX=1,mouseY=1,smooth=0,padX=1,padY=.8f,accel=.4f,dead=.14f,camDist=1; public bool riteCam=true,invX,invY,sprintToggle,guardToggle,crouchToggle=true,autoLock=true,tapDodge=true; public float haptics=1,triggers=1; public bool light=true; public int gyro=1; public float gyroK=1; public bool gyroInv; public string binds="";
  // accessibility
  public float text=1,shake=1,flash=1,hudA=1,aim=.3f,speed=1; public bool captions=true,capBg=true,contrastMode,nums=true,gore=true,compass=true,prompts=true; public int minimap=1,mapFar=1; public int colour=0; public float colourK=1;
  // difficulty
  public int diff=1; public float dealt=1,taken=1,stamina=1,parry=1,storm=1,foes=1; public int revives=1;
  static Cfg c; public static bool test; static string Dir{ get{ return Application.persistentDataPath; } } public static string Save(string n){ return Path.Combine(Dir,test?n+"-test.json":n+".json"); }
  public static Cfg C{ get{ if(c==null) Load(); return c; } }
  public static void Load(){
#if UNITY_EDITOR
    test=File.Exists("Temp/gloam_test");
#endif
    c=null; try{ var f=Save("settings"); if(File.Exists(f)) c=JsonUtility.FromJson<Cfg>(File.ReadAllText(f)); }catch(System.Exception e){ Debug.LogWarning("settings unreadable: "+e.Message); } if(c==null){ c=new Cfg(); c.Preset(Guess()); } }
  public static void Write(){ try{ File.WriteAllText(Save("settings"),JsonUtility.ToJson(c,true)); }catch(System.Exception e){ Debug.LogWarning("settings not saved: "+e.Message); } }
  static int Guess(){ int m=SystemInfo.graphicsMemorySize; return m>9000?2:m>5000?1:0; }
  public static readonly string[] PN={"Low","Medium","High","Ultra","Custom"};
  public void Preset(int p){ preset=p; if(p>3) return; resMax=new[]{.6f,.72f,.85f,1f}[p]; resMin=new[]{.5f,.5f,.5f,.67f}[p]; shadow=p; gi=new[]{0,0,1,2}[p]; clouds=new[]{0,1,2,3}[p]; fog=new[]{0,1,2,3}[p]; refl=new[]{0,1,1,2}[p]; ao=p; grass=p; view=p; tex=p>1?2:p; parts=new[]{0,1,2,2}[p]; contact=p>0; blur=p>0?.22f:0; dof=p>1?.5f:0; }
  public static readonly string[] DN={"Story","Pilgrim","Gloam","Custom"}; public static readonly string[] DT={"For the island and its tale. Foes hit softly and the storm forgives.","The way it was made to be played.","Faster, crueller foes. The Wicklight will not hold you.","Your own balance."};
  public void Diff(int d){ diff=d; if(d>2) return; dealt=new[]{1.45f,1,.92f}[d]; taken=new[]{.5f,1,1.4f}[d]; stamina=new[]{.7f,1,1.05f}[d]; parry=new[]{1.7f,1,.85f}[d]; storm=new[]{.4f,1,1.4f}[d]; foes=new[]{.8f,1,1.25f}[d]; revives=new[]{3,1,0}[d]; }
  // ---- apply
  public static void Apply(){ var q=C; Game.gore=q.gore; AudioListener.volume=Inp.bot?0:1; Audio.Levels(); Inp.Read(q.binds); QualitySettings.vSyncCount=Inp.bot?0:q.vsync; Application.targetFrameRate=q.vsync>0||q.cap>=241?-1:q.cap; QualitySettings.globalTextureMipmapLimit=2-q.tex; QualitySettings.lodBias=new[]{.6f,.8f,1f,1.35f}[q.view]; Grass.Quality=new[]{.3f,.6f,1f,1.35f}[q.grass]; Grass.Far=new[]{.55f,.8f,1f,1.3f}[q.grass]; Fx.Rate=new[]{.4f,.7f,1f}[q.parts]; if(Sky.I) Sky.I.Detail(q); Game.ScaleRes(); Shader.SetGlobalFloat("_GHiCon",q.contrastMode?1:0); }
  // very dense screens: the last upscale to eight million pixels cost as much as drawing the scene did, and nobody can see it. The panel does that step itself
  public static Vector2Int Best{ get{ int w=Display.main.systemWidth,h=Display.main.systemHeight; if(h<=1700) return new Vector2Int(w,h); float k=1662f/h; return new Vector2Int(Mathf.RoundToInt(w*k/2)*2,1662); } }
  public static void Screen_(){ var q=C; if(Application.isEditor) return; var a=Best; int w=q.w>0?q.w:a.x,h=q.h>0?q.h:a.y; Screen.SetResolution(w,h,new[]{FullScreenMode.FullScreenWindow,FullScreenMode.ExclusiveFullScreen,FullScreenMode.Windowed}[Mathf.Clamp(q.win,0,2)]); }
}
}
