"""Overlay the fitted 3D render edges on each keyframe (check yaw/scale). Usage: python meshoverlay.py glb fitdir out.jpg [k:yaw ...overrides]"""
import sys, json, numpy as np, cv2, subprocess, tempfile
from pathlib import Path
glb, fd, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]; fit = json.load(open(fd / 'fit.json'))
for o in sys.argv[4:]: k, y = o.split(':'); fit[k]['yaw'] = int(y)
R = Path(__file__).resolve().parent / 'meshrender.py'; tmp = tempfile.mkdtemp(); tiles = []
def place(img, s, dx, dy):
    h, w = img.shape[:2]; M = np.float32([[s, 0, dx], [0, s, dy]]); return cv2.warpAffine(img, M, (1344, 768), flags=cv2.INTER_LINEAR)
for k, f in fit.items():
    subprocess.run([sys.executable, str(R), glb, tmp, '--yaw', str(f['yaw']), '--dist', '3.6'], check=True, capture_output=True)
    g = cv2.imread(f'{tmp}/y{f["yaw"]:03d}-geo.png', 0); g = place(g, f['scale'], f['dx'], f['dy'])
    e = cv2.Canny(g, 30, 90); kf = cv2.imread(str(fd / f'kf-{k}.png')); kf[e > 0] = (0, 255, 255)
    t = cv2.resize(kf, (672, 384)); cv2.putText(t, f'{k} yaw {f["yaw"]}', (8, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2); tiles.append(t)
while len(tiles) % 2: tiles.append(np.zeros_like(tiles[0]))
cv2.imwrite(out, np.vstack([np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]))
