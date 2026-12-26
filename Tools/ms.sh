# ms.sh "<label>" '<c#>': run a change, then report the average frame time over 2 s, measured inside the game
[ -n "$2" ] && python3 Tools/u.py cs "$2" >/dev/null; python3 Tools/u.py cs 'Gloam.Bench.Avg(); return 1;' >/dev/null; sleep 2.9; printf "%-28s %s ms\n" "$1" "$(python3 Tools/u.py cs 'return Gloam.Bench.ms.ToString("0.0");')"
