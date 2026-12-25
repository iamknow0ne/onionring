# Gloamreach

A third-person, souls-style roguelite on a snowbound island. Unity 6000.5.1f1, HDRP 17.5, macOS (Apple silicon).

**Play the browser version (phone or desktop): https://iamknow0ne.github.io/onionring/** (source on the `gh-pages` branch)

![Aurenoth, the last fight](docs/aurenoth.jpg)

## Play the Unity version
Open the project in Unity, open `Assets/Gloam/Gloam.unity`, press Play. The island is built when the game starts (about two seconds).

Three days, three great foes, one last night. Each day the storm closes on an arena; explore, fight, open chests and swear vows before nightfall. A Wicklight brings you back once each day. Progress saves on its own and carries on from the menu.

| | Keyboard and mouse | Gamepad |
|---|---|---|
| Move, look | WASD, mouse | Sticks |
| Light, heavy attack | Left, right click | RB, RT |
| Dodge, sprint | Space, hold Shift | B, hold B |
| Guard (tap to parry) | F | LB |
| Art, ember (heal) | Q, R | LT, X |
| Interact, lock on, map | E, Tab, M | Y, R3, View |

## What is in this repository
Code, shaders, project settings, world data and the scripts that make the art. Large binaries are left out:

| Left out | Why | How to restore it |
|---|---|---|
| `Assets/ThirdParty` and `Art/Char` | Unity Asset Store packs; their licence doesn't allow sharing raw files | Download the packs in Unity's Package Manager, then `Tools/upk.py`, then `Tools/chartex.py` |
| `Art/Tex`, `Art/PropTex`, `Art/Layers`, `Art/Models` | Generated from CC0 sources (Poly Haven) | Steps below |

Asset Store packs used: DoubleL sword animations, Kevin Iglesias Human Animations, Adventure Character, MonsterMutant 7, Zombie, Free medieval weapons, Danvil Rusty Sword, Rocks and Boulders 2, Vefects Free Blood VFX, Unity Particle Pack, Hovl Studio Magic Effects.

## Rebuild the art
```
python3 -m venv Tools/.venv && Tools/.venv/bin/pip install numpy pillow scipy opencv-python-headless numba
python3 Tools/ph_get.py                 # CC0 textures and models
Tools/.venv/bin/python Tools/pack.py    # HDRP mask maps, terrain layers
B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b --factory-startup -P Tools/bl_props.py
$B -b --factory-startup -P Tools/bl_fir.py
$B -b --factory-startup -P Tools/bl_grass.py
$B -b --factory-startup -P Tools/bl_ruins.py
Tools/.venv/bin/python Tools/cards.py && Tools/.venv/bin/python Tools/proptex.py
Tools/.venv/bin/python Tools/world.py   # heightmap, ground maps, placement
python3 Tools/mksg.py                   # shader graphs
```
Characters: run `Chars.Rest(...)`, then `bl_armor.py`, `mailtex.py`, `steeltex.py`, then `Dresser.All` and `Clips.Build`.

Then in Unity run `Kit.Layers`, `Kit.Fx`, `Kit.Mats`, `Kit.Prefabs`, `Kit.Pipeline` and `Kit.Scene` (`Assets/Gloam/Editor/Kit.cs`).

## Automated checks
`Tools/u.py` drives the open editor (build, play, run code, take a still) through [MCP for Unity](https://github.com/CoplayDev/unity-mcp). `Tools/sim.sh warden 460` lets a bot play a whole expedition, `HitTest` measures which strikes land from how far, `KeyTest` presses the real keys, and `Tools/ms.sh` reports frame time.
