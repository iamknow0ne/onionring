#!/bin/bash
# rites.sh <tag> "weapon foe rite cam" ...: several acts, one picture each
cd "$(dirname "$0")/.."; T=$1; shift; i=0; for q in "$@"; do set -- $q; bash Tools/rite.sh $T$i $1 $2 $3 ${5:-1} ${4:-90} | grep -v "^1$" | cut -c1-200; i=$((i+1)); done
