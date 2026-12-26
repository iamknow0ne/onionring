python3 Tools/u.py build && python3 Tools/u.py cs 'return Gloam.Ed.Dresser.All();' 150 && python3 Tools/u.py play 3 && sh Tools/studio.sh '"warden","reaver","arcanist","pilgrim0","pilgrim1","pilgrim2","husk"' "0.2f,1.5f,-440.6f" 4.4 && python3 Tools/u.py shot s1 "" 5 &&  sh Tools/studio.sh '"knight0","knight1","archer","caster","gorrund","ysolde","aurenoth"' "0.2f,1.5f,-440.6f" 4.4 && python3 Tools/u.py shot s2 "" 5
cd Captures; ../Tools/.venv/bin/python -c "
import cv2,numpy as np
cv2.imwrite('s.jpg',np.vstack([cv2.imread('s1.jpg')[120:600],cv2.imread('s2.jpg')[120:600]]))"
