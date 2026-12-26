# sheet.sh <out> <files...>: join stills two across
O=$1; shift; cd Captures; ../Tools/.venv/bin/python - "$O" "$@" <<'P'
import cv2,numpy as np,sys
I=[cv2.resize(cv2.imread(f+'.jpg'),(840,472)) for f in sys.argv[2:]]; cv2.imwrite(sys.argv[1]+'.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I)-1,2)]),[1,86])
P
