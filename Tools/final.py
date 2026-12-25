import cv2,numpy as np
f=['h_aurenoth3','f4','h_gorrund2','k1','f2','l_reaver','w1','t8']
I=[cv2.resize(cv2.imread(f'Captures/{x}.jpg'),(960,540),interpolation=cv2.INTER_AREA) for x in f]
cv2.imwrite('Captures/gloamreach-unity.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,8,2)]),[1,88])
