#!/bin/bash
# bg.sh <log> <command...>: run something long on its own, so a lost connection does not take it down
L=$1; shift; nohup python3 -c "import os,sys; os.setsid(); os.execvp(sys.argv[1],sys.argv[1:])" "$@" > $L 2>&1 < /dev/null &
