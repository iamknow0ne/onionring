#!/bin/sh
# headless.sh: this project's editor without a window, so work goes on while the screen is locked (stills come from Eye in Warm.cs)
U=/Applications/Unity/Hub/Editor/6000.5.1f1/Unity.app/Contents/MacOS/Unity; P=$HOME/vibecoding/Gloamreach; pkill -9 -f "MacOS/Unity -projectPath $P -"; pkill -f "MacOS/Unity -batchmode -projectPath $P"; sleep 4; rm -rf "$P/Temp"; rm -f $(grep -l "$P/" $HOME/.unity-mcp/unity-mcp-status-*.json 2>/dev/null)
cp /tmp/gloam_editor.log /tmp/gloam_editor_prev.log 2>/dev/null; cd $P; UNITY_MCP_ALLOW_BATCH=1 nohup $U -batchmode -projectPath $P -accept-apiupdate -logFile /tmp/gloam_editor.log >/dev/null 2>&1 &
cd $P; for i in $(seq 1 50); do sleep 3; python3 Tools/u.py cs 'return "up "+EditorApplication.isCompiling+EditorApplication.isUpdating+Application.isBatchMode;' 5 2>/dev/null | grep "up FalseFalse" && break; done; python3 Tools/u.py cs 'UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/Gloam/Gloam.unity"); return "ready";'
