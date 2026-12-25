A='Gloam.Game.I.At(new Vector3('; 
s(){ python3 Tools/u.py shot $1 "Gloam.Sky.I.hour=$4; Gloam.Game.I.At(new Vector3($2),new Vector3($3)); return 1;" ${5:-3.5} | tail -n +2 | cut -c1-200; }
s t1 "0,1.8f,-446" "0,4,-400" 9.5f
s t2 "-262,2,-132" "-262,9,-70" 10f
s t3 "40,3,300" "70,6,330" 11f
s t4 "300,2,110" "292,2,200" 15.5f
s t5 "0,2,-40" "0,60,30" 17.2f
s t6 "-300,1.7f,150" "-318,4,214" 8.2f
s t7 "330,2,-160" "352,3,-92" 16f
s t8 "-60,60,-470" "0,20,-100" 9f
