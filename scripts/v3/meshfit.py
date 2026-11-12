"""Fit the 3D proxy to each keyframe: yaw (search around a guess) + 2D similarity (scale, shift) that best overlays the
rendered silhouette on the keyframe's Apple Vision mask, scored by IoU over the helmet band (top of the silhouette down
to ~1.15 helmet heights). Writes fit.json. Usage: python meshfit.py glb fitdir 5:235 5B:275 6A:305 ..."""
import sys, json, numpy as np, cv2, subprocess, tempfile, os
from pathlib import Path
glb, fd = sys.argv[1], Path(sys.argv[2]); R = Path(__file__).resolve().parent / 'meshrender.py'; PY = sys.executable
def render(yaw, out):
    subprocess.run([PY, str(R), glb, out, '--yaw', str(yaw), '--dist', '3.6'], check=True, capture_output=True)
    return cv2.imread(f'{out}/y{int(yaw) % 360:03d}-geo.png', 0) if False else cv2.imread(f'{out}/y{int(yaw):03d}-geo.png', 0)
def band(m):
    ys = np.where(m.any(1))[0]; top = ys[0]
    row = m[top + 5:top + 40].any(0); xs = np.where(m[top:top + 60].any(0))[0]
    return top
res = {}
tmp = tempfile.mkdtemp()
for arg in sys.argv[3:]:
    k, g = arg.split(':'); g = float(g)
    km = (cv2.imread(str(fd / f'mask-{k}.png'), 0) > 127).astype(np.uint8); km = cv2.resize(km, (1344, 768), interpolation=cv2.INTER_NEAREST)
    kt = band(km)
    best = None
    for yaw in np.arange(g - 15, g + 16, 3):
        yy = int(round(yaw)) % 360; rm = render(yy, tmp); rm = (rm > 0).astype(np.uint8)
        rt = band(rm)
        for s in np.arange(0.7, 2.6, 0.05):
            # scale about render top-centre, then align tops; search horizontal shift
            h, w = rm.shape; M = np.float32([[s, 0, 0], [0, s, 0]]); sm = cv2.warpAffine(rm, M, (int(w * s) + 2, int(h * s) + 2), flags=cv2.INTER_NEAREST)
            st = int(rt * s)
            # helmet band in the keyframe: from top down 260*s px (approx helmet + collar)
            bh = int(330 * s * 0.75)
            kb = km[kt:kt + bh]
            for dx in range(-700, 701, 10):
                x0 = dx; y0 = kt - st
                can = np.zeros_like(km); 
                ys0, ys1 = max(0, y0), min(768, y0 + sm.shape[0]); xs0, xs1 = max(0, x0), min(1344, x0 + sm.shape[1])
                if ys1 <= ys0 or xs1 <= xs0: continue
                can[ys0:ys1, xs0:xs1] = sm[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
                cb = can[kt:kt + bh]
                inter = (cb & kb).sum(); uni = (cb | kb).sum()
                iou = inter / max(uni, 1)
                if best is None or iou > best[0]: best = (iou, yy, float(s), x0, y0)
    res[k] = dict(iou=round(float(best[0]), 3), yaw=int(best[1]), scale=float(best[2]), dx=int(best[3]), dy=int(best[4]))
    print(k, res[k], flush=True)
json.dump(res, open(fd / 'fit.json', 'w'), indent=1)
