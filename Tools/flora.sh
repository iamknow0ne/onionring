# rebuild every hand-grown plant: textures, meshes, far cards, Unity materials and prefabs
cd "$(dirname "$0")/.."; P=Tools/.venv/bin/python; B="/Applications/Blender.app/Contents/MacOS/Blender -b -P"
$P Tools/treetex.py >/dev/null; $P Tools/undertex.py; for f in ${F:-bl_spruce bl_under}; do $B Tools/$f.py 2>&1 | grep -E '^@@|Error|error' | cut -c1-120; done; $P Tools/cards.py defghij >/dev/null
[ "$1" = nounity ] && exit; python3 - <<'Q'
import sys; sys.path.insert(0,'Tools'); import u
print(u.cs('AssetDatabase.Refresh(); return 1;',170)); u.ready()
print(u.cs('Gloam.Ed.Kit.Only="^(birch|alder|winter_reed|fir_card_[d-j]|fir_tree_01|boulder_01|rock_moss)"; return Gloam.Ed.Kit.Mats();',170))
print(u.cs('Gloam.Ed.Kit.Only="^(fir_[a-j]|grass_[def]|grass_reed|grass_heath)$"; return Gloam.Ed.Kit.Prefabs();',170))
Q
