#!/bin/sh
# restart only this project's editor and wait for its bridge
U=/Applications/Unity/Hub/Editor/6000.5.1f1/Unity.app; P=$HOME/vibecoding/Gloamreach; pkill -f "MacOS/Unity -projectPath $P -"; sleep 4; cp /tmp/gloam_editor.log /tmp/gloam_editor_prev.log 2>/dev/null
open -na $U --args -projectPath $P -accept-apiupdate -logFile /tmp/gloam_editor.log; cd $P; for i in $(seq 1 45); do sleep 3; [ $((i%5)) = 0 ] && open -a $U; python3 Tools/u.py cs 'return "up "+EditorApplication.isCompiling+EditorApplication.isUpdating;' 5 2>/dev/null | grep -q "up FalseFalse" && break; done; python3 Tools/u.py cs 'UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Gloam/Gloam.unity"); return "ready";'
