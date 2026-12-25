#!/bin/bash
# playthrough.sh <class> <skill> [speed]: the packaged Mac app plays a whole expedition by itself on throwaway saves -> /tmp/pt_<class>.txt
cd "$(dirname "$0")/.."; pgrep -f "Gloamreach.app/Contents/MacOS" >/dev/null && { echo "the game is already open"; exit 1; }
Builds/Mac/Gloamreach.app/Contents/MacOS/Gloamreach -playthrough $1 $2 ${3:-4} -screen-width 960 -screen-height 540 -screen-fullscreen 0 -logFile /tmp/pt_$1.log >/dev/null 2>&1
{ grep "^EV" /tmp/pt_$1.log; echo "exceptions $(grep -c Exception /tmp/pt_$1.log)"; } > /tmp/pt_$1.txt; rm -f "$HOME/Library/Application Support/hostin/Gloamreach/"*-test.json; cat /tmp/pt_$1.txt
