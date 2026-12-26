# two moments from each of the other three great foes, one per class
rm -f Captures/b*.jpg; k=0; for x in "reaver gorrund" "arcanist ysolde" "warden aurenoth"; do set -- $x; python3 Tools/u.py cs 'var g=Gloam.Game.I; g.Hub(); g.meta.cls="'$1'"; g.Begin(); g.TestBoss("'$2'",10); Gloam.Bot.On(.8f); return 1;' | grep -v "^1$"; sleep 11; python3 Tools/u.py shot b${k}a "" .1; sleep 6;  python3 Tools/u.py shot b${k}b "" .1; k=$((k+1)); done
sh Tools/sheet.sh b b0a b0b b1a b1b b2a b2b
