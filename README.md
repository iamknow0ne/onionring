# Gloamreach

A third-person, souls-style roguelite on a snowbound island. Unity 6000.5.1f1, HDRP 17.5, macOS (Apple silicon).

**Play the browser version (phone or desktop): https://iamknow0ne.github.io/onionring/** (source on the `gh-pages` branch)

![The chained star](docs/star.jpg)

| | |
|---|---|
| ![Vael](docs/vael.jpg) | ![Fire in the snow](docs/fire.jpg) |
| ![What a fight leaves in the snow](docs/snow.jpg) | ![A hole in the lake ice](docs/lake.jpg) |
| ![The drowned lake at dusk](docs/lake.jpg) | ![A camp on day two](docs/camp.jpg) |
| ![In the saddle](docs/horse.jpg) | ![The satchel](docs/satchel.jpg) |
| ![Under the mountain](docs/cliffs.jpg) | ![The skill tree](docs/skills.jpg) |

![Seven ways to dress for it](docs/sets.jpg)

## Play the Unity version
Open the project in Unity, open `Assets/Gloam/Gloam.unity`, press Play. The island is built when the game starts (about two seconds). To make standalone copies, run `Gloam.Ed.Build.Go("mac")`, `("win")` or `("linux")` from the editor; they land in `Builds/`. With the editor closed, `Tools/batch.sh mac,win,linux` does the same from the command line.

Three days, three great foes, one last night. Each day the storm closes on an arena; explore, fight, open chests, close rifts and swear vows before nightfall. Progress saves on its own and carries on from the menu. A first run opens with a short film and a lesson at the landing; both can be skipped.

| | Keyboard and mouse | DualSense |
|---|---|---|
| Move, look | WASD, mouse | Sticks |
| Light attack; heavy (hold to charge) | Left; right click | R1; R2 |
| Dodge; sprint | Space; hold Shift | Circle; hold Circle |
| Jump (attack to plunge); crouch | C; Left Ctrl | Cross; L3 |
| Guard (tap to parry) | F | L1 |
| Weapon art | Q | L2 |
| Heal; throw; next throwable | R; G; T | D-pad up; Square; D-pad down |
| Swap weapon; coat it | X; Z | D-pad right; D-pad left |
| Grip: one hand, both hands, one weapon in each hand | V | L1 + D-pad right |
| Spells: cast the three you keep ready | 1, 2, 3 | L1 + Triangle |
| Cast the chosen spell; choose the next | B; N | L1 + Triangle; L1 + D-pad left |
| Interact; lock on; map | E; Tab; M | Triangle; R3; touchpad |
| Horse: call, mount, dismount | H | Hold Triangle |
| From the saddle: jump, and jump again in the air | C | Cross |
| Satchel (equipment, character, skill tree, spells, carried) | I | Create |
| Fine aim while drawing a bow or guarding | Mouse | Turn the controller |

Everything can be remapped in Settings. If you ever get wedged between rocks, pause and choose Return to the road.

## What the island does
- **Fire** spreads through grass and timber, sets off pitch, boils water to steam, melts lake ice and frees the frozen.
- **Frost** slows, then freezes; a heavy blow shatters what is frozen. It puts out fires, closes holes in the ice and lays floes on the sea.
- **Water** puts fires out, and makes the next frost or lightning worse. Rain counts.
- **Snow, ash and mud** keep what is done to them, to the centimetre (`Ground.cs`, `GloamPress.shader`): boots with heel and toe, hooves, claws, the trench of a roll, the cut of a blade that swung too low, the hollow a body leaves, craters with their thrown rim. Walls are real geometry, the sun casts shadows into them, blood soaks in, and wind and snowfall fill them again.
- **Pools and holes in the lake** carry a real wave simulation (`GloamRipple.shader`): legs throw wakes, blades, arrows, limbs and rain make rings, and the banks send them back. Thin ice breaks where you wade, plates float, bodies and timber bob, iron sinks, clothes stay wet to the height the water reached.
- **Lightning** jumps between anything wet, and strikes on its own in a thunderstorm.
- Walls, trees, barrels, carts and the ground itself break.
- **Blades cut where they land.** A swing is traced step by step to the first surface its edge meets. Trees take a notch there, at that angle; the notches deepen until the trunk goes over and leaves a ringed stump. Posts and palisades part along the line of the blow, stone keeps a scratch, and limbs come off across the plane of the blade.
- **Killing at arm's length.** Come up behind someone who hasn't seen you, parry a blow, or break a stance, and light attack starts an act for two: the hand, the blade and the body it goes into are posed together, so the edge meets the neck and the point comes out of the back. There are eighteen, chosen by what you hold, what you face and whether it will die of it. Great foes and beasts have their own. The camera swings round to show it (Settings, Finisher camera).
- **Foes that read the fight.** Trained ones step out of a swing meant for them, drift round behind you while a friend holds your eye, and rush you when you drink. Besides pilgrims, husks, knights, warders, archers, choristers and brutes there are pikemen who keep you at a spear's length, knives who come from the side, and hounds in packs of two to four.
- **Bleeding.** Curved blades, claws, the scythe and paired blades fill a wound that opens all at once.
- Bog, needle floor, birch and spruce stands, reed beds and ash each have their own ground, plants and haze. Crows gather at the castle, the barrow, the village and the standing stones.

Thirty weapons, each with its own swings, art, hit-stop, camera kick, rumble and trigger resistance: swords, greatswords, axes, hammers, a curved blade, paired blades, claws, an estoc, a pike, a halberd, a scythe, a bow, a hatchet that comes back, a staff, a rapier, a falchion, a short sword, a war pick, a glaive, a trident, a censer on a chain, a great cleaver, fists and a lance. Vows, resins, throwables, a trader, rifts, falling stars, stealth and travel between lit Wicklights.

## Your horse, gear and builds
- **Horse.** It comes when called, gallops on its own wind, jumps and jumps again in the air, lands hard enough to throw people, finds its own way between trees, tramples what it runs down, and grazes when you step off. Swing either side from the saddle, or loose arrows and spells ahead. Hurt it badly enough and it throws you.
- **Grips.** Any one-handed weapon can be held in both hands: it hits harder and breaks stances sooner, with its own swings and its own art, and the shield goes on your back. Two one-handed weapons can be held one in each hand, again with their own swings and art.
- **Spells.** Fourteen, found as scrolls or bought, paid for with focus. Blows give focus back. Three are kept ready at a time, and Lore decides how hard they hit. They work from the saddle too.
- **Equipment.** Two weapons, four pieces of armour and three charms. Armour shows on the body. It turns harm, adds poise and has weight: under a third of your limit dodges are quicker, over it you can't run. Finer pieces carry extra effects. Fourteen sets of four each give a bonus at two pieces and another at four. Cloth can be dyed.
- **Character.** Two points a level across Vigour, Endurance, Might, Finesse and Lore. Each weapon answers to some of them, graded S to D.
- **Skill tree.** Eight branches (blade, bulwark, shade, star, steed, knife, word, hands), learned with echoes. Every second level gives one and every great foe gives three. What you learn stays between runs.
- **Seven ways to start.** Warden, Reaver, Arcanist, Hound (bleeding), Gatewarden (stances), Crow (backs) and Penitent (no armour, no mercy). Any of them can become any other.
- **How well it is made.** Weapons and armour come plain, fine, storied, starforged or fabled. Better makes carry more qualities, and thirteen fabled weapons have a rule of their own.
- **Builds.** Thirty-four charms, twenty weapon qualities, fourteen armour qualities, vows, vows that join two others, bargains offered after each great foe, and the sets are made to be put together. Keep three sets of gear and change between them in one press.
- **Tempering.** Break spare gear into shards, and spend them on weapons at a Wicklight.

## How the picture is made
- **Fire** is computed, not painted: `Tools/fire/fire.c` burns gas on a grid, and the frames are packed with their motion so the game can run them at any speed (`Flame.cs`, `Sh/GloamFlame.shader`). Smoke is lit from six sides. Air shimmers over anything large.
The look follows published talks by the people who made the games it admires, chiefly Sucker Punch (*Real-Time Samurai Cinema*, SIGGRAPH 2021) and FromSoftware (CEDEC 2022 and 2025), and Bart Wronski's writing on local tone mapping. It all lives in `GloamLens.cs`, `Sh/GloamLens.*`, `Shade.cs` and `Sky.cs`, and costs about one millisecond on an M4 Max.
- **Local exposure.** A 64 x 36 x 32 bilateral grid, mixed 40/60 with a wide blur, splits the picture into broad light and fine detail; only the broad part is pulled toward middle grey, so a bright sky and a dark wood both keep their detail.
- **Film.** An AgX curve with a printed look: bright colours fade to white instead of changing hue. Fire is burnt in channel by channel, so its core turns yellow.
- **Night sight.** In the dark the eye's rods take over: colour drains toward blue, except near a flame.
- **Painted air.** Haze takes one hue toward the sun and another away from it, and every region has a pair of its own. The sky opens toward the chained star.
- **Sky occlusion.** One small map of the island, built in a sixth of a second at load, knows how much sky each spot can see: cliff feet, the floor of the woods, the foot of a wall.
- **Halation, dither, a camera held by somebody, focus that follows an execution.** Characters carry their own key and rim light at night, which falls on them alone.

## Settings
Graphics (four presets, film or plain picture, or every part by hand, with a resolution scale that holds a target frame rate), display, sound, mouse and controller, remapping, accessibility (text size, colour blindness, high contrast, shake, flashes, captions, aim assist, game speed), difficulty (three presets or your own balance), and a Debug page for testing builds: god mode, no cooldowns, one-blow kills, stopped clock, free camera, travel anywhere, any great foe, day, hour, weather, level, class, weapon, vow, foe or scene.

## What is in this repository
Code, shaders, project settings, world data and the scripts that make the art. Large binaries are left out:

| Left out | Why | How to restore it |
|---|---|---|
| `Assets/ThirdParty` and `Art/Char` | Unity Asset Store packs; their licence doesn't allow sharing raw files | Download the packs in Unity's Package Manager, then `Tools/upk.py`, then `Tools/chartex.py` |
| `Art/Gear`, `Resources/G` | Armour cut to the character from those packs | `Gloam.Ed.Dresser.Gear()` in the editor |
| `Art/Tex`, `Art/PropTex`, `Art/Layers`, `Art/Models` | Generated from CC0 sources (Poly Haven) | Steps below |

Asset Store packs used: DoubleL sword animations, Kevin Iglesias Human Animations, Adventure Character, MonsterMutant 7, Zombie, Free medieval weapons, Danvil Rusty Sword, Rocks and Boulders 2, Vefects Free Blood VFX, Unity Particle Pack, Hovl Studio Magic Effects.

## Rebuild the art
`Gloam.Ed.Icons.All()` redraws the pictures of weapons and items from their models. `Gloam.Ed.Dresser.All()` rebuilds the characters, `Gloam.Ed.Weapons.Ice()` the lake.
```
python3 -m venv Tools/.venv && Tools/.venv/bin/pip install numpy pillow scipy opencv-python-headless numba
python3 Tools/ph_get.py                 # CC0 textures and models
Tools/.venv/bin/python Tools/pack.py    # HDRP mask maps, terrain layers
Tools/.venv/bin/python Tools/groundtex.py # needle floor, peat, ash and winter grass, drawn stroke by stroke
B=/Applications/Blender.app/Contents/MacOS/Blender
$B -b --factory-startup -P Tools/bl_props.py
$B -b --factory-startup -P Tools/bl_fir.py
$B -b --factory-startup -P Tools/bl_grass.py
Tools/.venv/bin/python Tools/stonemap.py # reads the photographed walls: relief, and which stone is which
$B -b --factory-startup -P Tools/bl_ruins.py # ruins shaped by those photographs, and the lumps they fall into
$B -b --factory-startup -P Tools/bl_star.py
$B -b --factory-startup -P Tools/bl_arms.py
Tools/.venv/bin/python Tools/icetex.py
Tools/.venv/bin/python Tools/cards.py && Tools/.venv/bin/python Tools/proptex.py
Tools/.venv/bin/python Tools/world.py   # heightmap, ground maps, placement
Tools/.venv/bin/python Tools/roads.py   # bench the steep roads so they can be walked
Tools/.venv/bin/python Tools/biomes.py  # weathered crags, who grows where, bog pools, shore stones, the chart of the surf
bash Tools/flora.sh                     # spruces, birches, alders, reeds, heather (with Unity open)
cd Tools; .venv/bin/python sfxget.py go; .venv/bin/python sfxreal.py; .venv/bin/python sfxscore.py weather score; .venv/bin/python sfxcheck.py; cd ..   # real recordings, cut and layered; sources in SOUNDS.md
python3 Tools/mksg.py                   # shader graphs
```
Horse: `horse2.py` in Blender, `horsetex.py`, then `Gloam.Ed.Steed.Make()`. Charms: `Tools/.venv/bin/python Tools/charms.py`. Pictures of the armour: `Gloam.Ed.Icons.Gear()`. The inside of what a blade opens (wood rings, flesh, bone): `Tools/.venv/bin/python Tools/cuttex.py`, then `Kit.Cuts()`.

Characters: run `Chars.Rest(...)`, then `bl_armor.py`, `mailtex.py`, `steeltex.py`, then `Dresser.All` and `Clips.Build`.

Then in Unity run `Kit.Layers`, `Kit.Fx`, `Kit.Mats`, `Kit.Prefabs`, `Kit.Surf`, `Kit.Pipeline` and `Kit.Scene` (`Assets/Gloam/Editor/Kit.cs`).

## Automated checks
`Tools/headless.sh` runs the editor without a window, so work goes on while the screen is locked. `Tools/u.py` drives the open editor (build, play, run code, take a still) through [MCP for Unity](https://github.com/CoplayDev/unity-mcp). `Tools/sim.sh warden 460` lets a bot play a whole expedition, `Tools/playthrough.sh warden .6` does it with the packaged app and no editor, `HitTest` measures which strikes land from how far, `KeyTest` presses the real keys, `Tools/tut.sh` follows the lesson, `Tools/hits.sh` tests every weapon, `PadTest` sends real rumble and trigger effects to a DualSense and reads back what its motion sensor and triggers report, `Tools/listen.sh` records the mix and measures it, `Tools/look.sh` and `Tools/cast.sh` picture the same places and characters each time, `Tools/savetest.sh` loads a copy of a real save and saves it again, `Tools/screens.sh` pictures every menu page, `Tools/padhorse.sh` calls the horse from a make-believe controller, `Tools/navcheck.sh` walks every road and `Tools/ms.sh` reports frame time.
