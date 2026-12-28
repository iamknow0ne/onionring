using UnityEngine; using UnityEngine.UI;
namespace Gloam {
// letterbox, fades, skip hint
public partial class Hud { Image b0,b1,black,skipF; CanvasGroup skipG; float barK,barT,blA,blT,blS=1; Text emb; public bool MapOpen{ get{ return mapG; } }
  void Build4(){ emb=Tx(play,"",24,Ink,TextAnchor.UpperLeft,0,1,0,1,54,-176,400,-146); b0=Img(root,Color.black,0,1,1,1,0,0,0,0); b1=Img(root,Color.black,0,0,1,0,0,0,0,0); var s=R(root,"skip",1,0,1,0,-420,18,-40,58); skipG=s.gameObject.AddComponent<CanvasGroup>(); Tx(s,"Hold to skip",22,Ink,TextAnchor.MiddleRight,0,0,1,1,0,0,-110,0); Img(s,new Color(1,1,1,.18f),1,.5f,1,.5f,-96,-3,0,3); skipF=Img(s,Gold,1,.5f,1,.5f,-96,-3,0,3); Piv(skipF); skipG.alpha=0; black=Img(root,new Color(0,0,0,0),0,0,1,1,0,0,0,0); cap.SetAsLastSibling(); }
  public void Bars(bool on){ barT=on?1:0; if(on){ Tutor_(false); } } void Tutor_(bool b){ }
  public void Black(float a,float t){ blT=a; if(t<=0){ blA=a; blS=99; } else blS=1/t; }
  public void Skip(float k){ skipG.alpha=Mathf.MoveTowards(skipG.alpha,k>=0?1:0,Time.unscaledDeltaTime*5); skipF.rectTransform.localScale=new Vector3(Mathf.Clamp01(k),1,1); }
  void LateUpdate(){ float dt=Time.unscaledDeltaTime; if(menu&&halo&&menu.GetSiblingIndex()>halo.GetSiblingIndex()) menu.SetSiblingIndex(halo.GetSiblingIndex()); Late7(); barK=Mathf.MoveTowards(barK,barT,dt*1.8f); float h=root.rect.height*.115f*Mathf.SmoothStep(0,1,barK); b0.rectTransform.offsetMin=new Vector2(0,-h); b1.rectTransform.offsetMax=new Vector2(0,h); blA=Mathf.MoveTowards(blA,blT,dt*blS); black.color=new Color(0,0,0,blA); if(!Scenes.On&&skipG.alpha>0) skipG.alpha=Mathf.MoveTowards(skipG.alpha,0,dt*5); }
}
}
