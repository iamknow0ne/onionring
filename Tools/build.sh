# build.sh "mac win linux": standalone copies into Builds/ (called directly, so it also works while the screen is locked)
cd "$(dirname "$0")/.."; python3 Tools/u.py stop; sleep 2
for w in $(echo $1); do N=$(grep -c "^BUILD $w " /tmp/gloam_editor.log); python3 -c '
import sys; sys.path.insert(0,"Tools"); import u; u.call=u.call1 # never ask twice for the same build
try: u.cs("typeof(Gloam.Ed.Build).GetMethod(\"Run\",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Static).Invoke(null,new object[]{\"%s\",false}); return 1;"%sys.argv[1],900)
except Exception as e: print("bridge",e)' $w; for i in $(seq 1 180); do [ $(grep -c "^BUILD $w " /tmp/gloam_editor.log) -gt $N ] && break; sleep 5; done; grep "^BUILD $w " /tmp/gloam_editor.log | tail -1; sleep 8; done
