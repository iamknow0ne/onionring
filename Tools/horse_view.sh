/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P Tools/horse_view.py -- $PWD/Tools/dl/horse/horse.obj 2>&1 | grep -E "Error|error" ; Tools/.venv/bin/python -c "
import cv2,numpy as np
I=[cv2.imread(f'/tmp/hz{i}.jpg') for i in range(6)]; cv2.imwrite('Captures/horse.jpg',np.vstack([np.hstack(I[i:i+2]) for i in (0,2,4)]))"
