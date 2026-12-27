# air.sh "<x,z>" <hour> "<C#>": the air alone, without music or bodies
bash Tools/listen2.sh lair 9 $2 "$1" "Gloam.Bot.Off(); Gloam.Cfg.C.music=0; Gloam.Cfg.C.sfx=0; ${3:-}" | grep -v "^ *[0-9]*-\|samples"
