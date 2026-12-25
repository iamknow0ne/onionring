# padhorse.sh: a make-believe controller holds Triangle; does the horse come? (throwaway save)
cd "$(dirname "$0")/.."; U='var P=UnityEngine.InputSystem.Gamepad.current;'
C(){ python3 Tools/u.py cs "$1"; }
C 'AudioListener.volume=0; Gloam.Cfg.test=true; Gloam.Inp.bot=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.Begin(); Gloam.Dbg.god=Gloam.Dbg.blind=true; g.Warp(new Vector3(-90,0,-150)); return 1;' >/dev/null; sleep 3
Q(){ C 'var d=UnityEngine.InputSystem.InputSystem.GetDevice<UnityEngine.InputSystem.Gamepad>("fake")??(UnityEngine.InputSystem.InputSystem.AddDevice<UnityEngine.InputSystem.Gamepad>("fake")); d.MakeCurrent(); var s=new UnityEngine.InputSystem.LowLevel.GamepadState(); '"$1"' UnityEngine.InputSystem.InputSystem.QueueStateEvent(d,s); Gloam.Inp.bot=false; return "horse out "+(bool)Gloam.Horse.I+" riding "+(bool)Gloam.Player.I.mount;'; }
N='s=s.WithButton(UnityEngine.InputSystem.LowLevel.GamepadButton.North);'
Q "$N"; sleep 1; Q ""; sleep 3; Q "$N"; sleep 1; Q ""; sleep 2; Q ""
C 'UnityEngine.InputSystem.InputSystem.RemoveDevice(UnityEngine.InputSystem.InputSystem.GetDevice<UnityEngine.InputSystem.Gamepad>("fake")); Gloam.Inp.bot=true; return "removed";'
