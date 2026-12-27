# cycle.sh <C|-> <cmd…>: recompile, play, then run the rest
python3 Tools/u.py stop; python3 Tools/u.py build | tail -5 | cut -c1-400; python3 Tools/u.py play 10; for i in 1 2 3 4 5 6 7 8; do python3 Tools/u.py cs 'return Gloam.Game.I.mode;' 2>/dev/null | grep -q "hub\|run" && break; sleep 3; done; sleep 3; "$@"; echo FIN
