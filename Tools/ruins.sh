# rebuild the ruins: stone maps, meshes, Unity materials and prefabs (STONE=1 leaves out tents, carts, star and other timber or iron things)
cd "$(dirname "$0")/.."; Tools/.venv/bin/python Tools/stonemap.py >/dev/null; /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Tools/bl_ruins.py 2>&1 | grep -E '^@@|Error|error' | cut -c1-120
python3 - <<'Q'
import sys; sys.path.insert(0,'Tools'); import u
u.build(); print(u.cs('Gloam.Ed.Kit.Only=""; return Gloam.Ed.Kit.Mats();',170)); print(u.cs('Gloam.Ed.Kit.Only="^(ruin_|debris_)"; var r=Gloam.Ed.Kit.Prefabs(); Gloam.Ed.Kit.Only=""; return r;',170))
Q
