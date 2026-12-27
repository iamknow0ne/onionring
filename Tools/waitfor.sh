# waitfor.sh <file> [seconds]: until the file exists and has settled
for i in $(seq 1 ${2:-150}); do [ -s "$1" ] && { sleep 1; ls -la "$1"; exit; }; sleep 1; done; echo "not there: $1"
