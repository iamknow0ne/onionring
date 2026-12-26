#!/bin/bash
# go.sh <out> "x,z|yaw|hour" ...: compile, stop if it fails, then picture the views
cd "$(dirname "$0")/.."; O=$1; shift; python3 Tools/u.py stop >/dev/null; sleep 2; L0=$(wc -l < /tmp/gloam_editor.log); R=$(python3 Tools/u.py build); echo "$R" | grep -v "^1 x" | tail -6 | cut -c1-220; echo "$R" | grep -q "compiled ok" || exit 1
python3 Tools/u.py play 9 >/dev/null; python3 Tools/u.py cs 'AudioListener.volume=0; return 1;' >/dev/null; [ $# -gt 0 ] && bash Tools/views.sh $O "$@" | cut -c1-200; tail -n 3000 /tmp/gloam_editor.log | grep -E "Shader error|Exception|error CS" | sort | uniq -c | head -4 | cut -c1-300
