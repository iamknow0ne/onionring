using UnityEngine; using System.Collections; using System.Collections.Generic;
namespace Gloam {
// the first lesson, given at the landing with the clock stopped
public class Tutor : MonoBehaviour { public static bool On; static Tutor I; int n; List<GameObject> made=new List<GameObject>(); Vector3 at; string now="";
  public static void Begin(){ Skip(); var g=new GameObject("tutor"); I=g.AddComponent<Tutor>(); On=true; I.StartCoroutine(I.Go()); }
  public static void Skip(){ if(!I) return; On=false; Cfg.C.tutDone=true; Cfg.Write(); foreach(var o in I.made) if(o){ var a=o.GetComponent<Actor>(); if(a) Actor.all.Remove(a); Destroy(o); } Hud.I.Lesson(null); Destroy(I.gameObject); I=null; }
  public static void Quit(){ if(!I) return; On=false; foreach(var o in I.made) if(o) Destroy(o); if(Hud.I) Hud.I.Lesson(null); Destroy(I.gameObject); I=null; }
  public static string Step{ get{ return I?I.now:""; } }
  void Say(string id,string s,string sm=null){ now=id; n++; Hud.I.Lesson(s,sm); Audio.Ui("vow"); Pad.Play(0,.2f,.05f,2); }
  Enemy Foe(string k,Vector3 p,float hp,float yaw){ var e=Enemy.Spawn(k,p,yaw,1); e.maxHp=e.hp=hp; e.dormant=true; e.lesson=true; e.motesOff=true; made.Add(e.gameObject); return e; }
  static bool Bad(Actor a){ return !a||!a.alive; } WaitForSeconds W(float t){ return new WaitForSeconds(t); }
  IEnumerator Go(){ var p=Player.I; var w=World.I.wicks[0]; at=w+new Vector3(0,0,-11); yield return W(.8f); float acc=0;
    Say("look","Look around with {look}"); float y=Cam.I.yaw; while(acc<70){ acc+=Mathf.Abs(Mathf.DeltaAngle(y,Cam.I.yaw)); y=Cam.I.yaw; yield return null; } yield return W(.3f);
    Say("move","Walk with {move}"); var q=p.transform.position; acc=0; while(acc<5){ var d=p.transform.position-q; d.y=0; acc+=d.magnitude; q=p.transform.position; yield return null; }
    Say("run","Hold {sprint} to run","Running costs nothing until someone is trying to kill you"); acc=0; while(acc<1.1f){ if(p.sprinting) acc+=Time.deltaTime; yield return null; }
    Say("jump","{jump} jumps"); while(p.State!="jump") yield return null; yield return W(.9f);
    var e=Foe("pilgrim",Spot(6),400,180); Fx.Puff(e.transform.position,1.5f,10,Vector3.up);
    Say("lock","Face it and lock on with {lock}","Flick the view aside to change who you watch"); while(p.Lock==null){ Ensure(ref e,400); yield return null; }
    Say("light","{light} strikes. Land three"); int hits=0; float h=e.hp; while(hits<3){ if(Ensure(ref e,400)) h=e.hp; if(e.hp<h-.1f){ hits++; h=e.hp; } yield return null; }
    Say("heavy","Hold {heavy} and let go when the weapon flashes",p.D.bow?null:"A full wind-up nearly doubles the blow"); bool ok=false; h=e.hp; while(!ok){ if(Ensure(ref e,400)) h=e.hp; if(e.hp<h-.1f){ if(p.Charge>.9f||p.D.ranged) ok=true; h=e.hp; } yield return null; } yield return W(.6f);
    e.dormant=false; e.atkMul=.25f; e.Alert(); Say("dodge","It will swing now. Dodge through it with {dodge}","Move toward the blow, not away. Late is better than early"); int rolls=0; string st=""; while(rolls<2){ if(Ensure(ref e,400)){ e.dormant=false; e.atkMul=.25f; e.Alert(); } p.hp=Mathf.Max(p.hp,p.maxHp*.5f); if(p.State!=st){ st=p.State; if((st=="roll"||st=="back")&&(e.transform.position-p.transform.position).magnitude<6) rolls++; } yield return null; }
    if(!p.D.bow){ Say("guard","Hold {guard} to block. Tap it just before the blow to parry","A parry leaves them open. Blocking opens you to answer with a heavy strike"); float g0=p.guardN; while(p.guardN<g0+1){ if(Ensure(ref e,400)){ e.dormant=false; e.atkMul=.25f; e.Alert(); } p.hp=Mathf.Max(p.hp,p.maxHp*.5f); yield return null; } }
    Say("break","Keep at it until its stance breaks, then {light} to finish it","The thin bar under its health is how close it is"); e.maxPost=60; e.post=30; float nag=0; bool fin=false; while(!Bad(e)){ if(e.broken>0) fin=true; nag+=Time.deltaTime; e.hp=fin?Mathf.Min(e.hp,40):Mathf.Max(e.hp,60); if(nag>14) e.maxPost=22; p.hp=Mathf.Max(p.hp,p.maxHp*.4f); yield return null; } yield return W(1);
    p.hp=Mathf.Min(p.hp,p.maxHp*.45f); if(p.flasks<1) p.flasks=1; Say("heal","{flask} drinks an ember and mends you","You carry a few. Wicklights refill them"); while(p.State!="heal") yield return null; yield return W(1.2f);
    { var b=Spot(9); var br=new GameObject("lesson"); made.Add(br); Break.Pitch(b,br.transform); Break.Pitch(b+new Vector3(1.4f,0,.6f),br.transform); var l=new List<Enemy>{Foe("pilgrim",b+new Vector3(-1.4f,0,.3f),50,180),Foe("husk",b+new Vector3(.6f,0,-1.5f),50,170)}; if(p.Has("firepot")<3) p.Give("firepot",3); p.item="firepot"; Hud.I.Slot(); Say("throw","Those barrels hold pitch. Throw fire with {item}","{next} changes what you throw"); float t=0; while(l.Exists(x=>!Bad(x))){ if(p.Has("firepot")<1) p.Give("firepot",2); t+=Time.deltaTime; if(t>4&&br.transform.childCount==0) foreach(var x in l) if(!Bad(x)) x.Harm(9999,p,"fire"); yield return null; } }
    Say("elem","Water puts fire out and carries lightning. Frost bites harder on the wet. Fire frees the frozen","The island follows the same rules: grass burns, ice breaks, pitch waits for a spark"); yield return W(6.5f);
    if(!p.D.bow&&p.D.id!="staff"){ var b=Spot(8); e=Foe("knight",b,60,Cam.I.yaw); e.dormant=true; Say("sneak","Crouch with {crouch}, come up behind it, and {light}","An unaware back takes far more harm"); float t=0; while(!Bad(e)){ t+=Time.deltaTime; if(p.crouched||t>12) e.hp=Mathf.Min(e.hp,60); yield return null; } yield return W(1); }
    Say("rest","Rest at the Wicklight with {use}","It mends you, saves your place, and lets you travel to others you have lit"); var wi=Game.I.inter.Find(i=>i.kind=="wick"); float r0=Game.I.rests; while(Game.I.rests<=r0) yield return null; while(Menu.Open) yield return null;
    Say("map","{map} opens the map","The mark is where tonight's great foe will stand. The storm closes on it by nightfall, so be inside the ring"); float tt=0; while(!Hud.I.MapOpen&&tt<14){ tt+=Time.deltaTime; yield return null; } yield return W(2.5f); Say("go","Open chests, close rifts, swear vows. Be ready by dark"); yield return W(6); Skip(); }
  Vector3 Spot(float d){ var p=Player.I.transform.position; for(int i=0;i<16;i++){ float a=(Cam.I.yaw+(i%2==0?1:-1)*i*11)*Mathf.Deg2Rad; var q=World.I.G(p+new Vector3(Mathf.Sin(a),0,Mathf.Cos(a))*d); if(q.y>2&&!Physics.CheckSphere(q+Vector3.up*1.1f,.8f,(1<<L.Prop)|1)&&Mathf.Abs(q.y-p.y)<2.5f) return q; } return World.I.G(at); }
  bool Ensure(ref Enemy e,float hp){ if(!Bad(e)){ if(e.hp<hp*.3f) e.hp=hp; e.frozen=0; return false; } e=Foe("pilgrim",Spot(6),hp,180); return true; }
  void OnDestroy(){ if(I==this){ I=null; On=false; } }
}
}
