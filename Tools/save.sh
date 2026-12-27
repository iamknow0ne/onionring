#!/bin/sh
# commit everything and push: Tools/save.sh "message"
cd "$(dirname "$0")/.." && export DEVELOPER_DIR=/Library/Developer/CommandLineTools && git add -A && { git commit -q -m "$1" || true; } && git push -q origin main 2>&1 | tail -3; git log --oneline | head -1
