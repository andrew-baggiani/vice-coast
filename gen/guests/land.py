"""478 points on a face, from a picture of it (needs mediapipe 0.10.21, which brings its models along): python land.py in.png out.json"""
import sys, json, numpy as np
from PIL import Image
import mediapipe as mp
with mp.solutions.face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1, refine_landmarks=True, min_detection_confidence=.2) as F:
    for a, b in zip(sys.argv[1::2], sys.argv[2::2]):
        im = np.asarray(Image.open(a).convert('RGB')); r = F.process(im); L = r.multi_face_landmarks; H, W = im.shape[:2]; json.dump([[p.x * W, p.y * H, p.z * W] for p in L[0].landmark] if L else None, open(b, 'w')); print(a.split('/')[-1], len(L[0].landmark) if L else 'no face')
