cd "$(dirname "$0")/.."
python3 Tools/u.py cs 'Gloam.Sky.I.enabled=true; foreach(var q in Gloam.Fx.I.GetComponentsInChildren<ParticleSystemRenderer>()) q.enabled=false; return 1;'; python3 Tools/u.py shot y0 "" 1.2
python3 Tools/u.py cs 'Gloam.World.I.GetComponent<Gloam.Grass>().enabled=false; return 1;'; python3 Tools/u.py shot y1 "" 1.2
python3 Tools/u.py cs 'var s=""; foreach(var v in UnityEngine.Object.FindObjectsByType<UnityEngine.Rendering.Volume>()) foreach(var c in v.profile.components){ s+=c.GetType().Name+" "; if(c.GetType().Name=="Fog") c.active=false; } return s;'; python3 Tools/u.py shot y2 "" 1.2
python3 Tools/u.py cs 'foreach(var v in UnityEngine.Object.FindObjectsByType<UnityEngine.Rendering.Volume>()) foreach(var c in v.profile.components) if(c.GetType().Name=="DepthOfField") c.active=false; return 1;'; python3 Tools/u.py shot y3 "" 1.2
