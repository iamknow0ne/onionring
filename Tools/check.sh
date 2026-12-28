# check.sh: compiles the game's scripts without the editor and prints the errors (for when the editor should be left alone)
cd "$(dirname "$0")/.."; S=/Applications/Unity/Hub/Editor/6000.5.1f1/Unity.app/Contents/Resources/Scripting/DotNetSdk
R=$(ls -t Library/Bee/artifacts/*E.dag/Assembly-CSharp.rsp | head -1); mkdir -p /tmp/gcsc
grep -v -E '^"?Assets/Gloam/Scripts/|^[-/](out|refout|analyzer|additionalfile|generatedfilesout)' "$R" > /tmp/gcsc/a.rsp; grep -v ' ' /dev/null; ls Assets/Gloam/Scripts/*.cs >> /tmp/gcsc/a.rsp
nice "$S/dotnet" "$S/sdk/8.0.318/Roslyn/bincore/csc.dll" -noconfig @/tmp/gcsc/a.rsp -out:/tmp/gcsc/a.dll 2>&1 | grep -E "error" | sort -u | head -${1:-25}; echo checked
