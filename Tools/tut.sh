# tut.sh [class]: a scripted newcomer follows the lesson; prints how long each step took
python3 Tools/u.py cs 'Gloam.Inp.bot=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.meta.cls="'${1:-warden}'"; g.Begin(); Gloam.TutTest.Run(); return 1;' >/dev/null
for i in $(seq 1 ${2:-14}); do sleep ${3:-3}; python3 Tools/u.py shot f$i "" .1 >/dev/null; R=$(python3 Tools/u.py cs 'return Gloam.Tutor.Step+" | "+Gloam.TutTest.result;'); case "$R" in *done*) break;; esac; done; echo "$R"
