# build.sh "mac win linux": standalone copies into Builds/
python3 Tools/u.py stop; sleep 2
for w in $1; do N=$(grep -c "^BUILD $w" /tmp/gloam_editor.log); python3 Tools/u.py cs 'return Gloam.Ed.Build.Go("'$w'");'; open -a /Applications/Unity/Hub/Editor/6000.5.1f1/Unity.app; while [ $(grep -c "^BUILD $w" /tmp/gloam_editor.log) -le $N ]; do sleep 5; done; grep "^BUILD $w" /tmp/gloam_editor.log | tail -1; sleep 8; done
