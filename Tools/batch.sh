#!/bin/bash
# batch.sh "mac,win,linux": standalone copies without the editor window (works while the screen is locked). The project must not be open.
cd "$(dirname "$0")/.."; U=/Applications/Unity/Hub/Editor/6000.5.1f1/Unity.app/Contents/MacOS/Unity
pgrep -f "MacOS/Unity -projectPath $PWD" >/dev/null && { echo "the project is open in the editor"; exit 1; }
$U -batchmode -quit -projectPath "$PWD" -executeMethod Gloam.Ed.Build.Cli -targets "$1" -logFile /tmp/gloam_batch.log; echo "exit $?"; grep "^BUILD\|error CS" /tmp/gloam_batch.log | sort -u
