"""Refine keyframe cameras by photometric registration along the chain: project frame A's pixels through the 3D proxy
into frame B's camera and maximise the gradient-NCC with frame B over the astronaut. Coordinate descent on yaw, scale,
dx, dy. Usage: python meshreg.py glb fitdir anchor A:B A:B ...  (B is refined against the already-fixed A)"""
import sys, json, numpy as np, cv2
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from cam import Cam, load, raster, points, W, H
import ptlib
import os
FIXYAW = os.environ.get('FIXYAW') == '1'
glb, fd = sys.argv[1], Path(sys.argv[2]); anchor = sys.argv[3]
fit = json.load(open(fd / 'fit.json')); V, F, N, VC = load(glb); FC = VC[F].mean(1)
def L(k):
    img = cv2.imread(str(fd / f'kf-{k}.png')).astype(np.float32)
    m = cv2.resize((cv2.imread(str(fd / f'mask-{k}.png'), 0) > 127).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
    return img, cv2.erode(m, np.ones((5, 5), np.uint8))
def grad(g): g = cv2.GaussianBlur(g, (0, 0), 1.2); return np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
def mk(p): return Cam(p['yaw'], p['scale'], p['dx'], p['dy'])
fixed = {anchor}
for pair in sys.argv[4:]:
    a, b = pair.split(':'); ib, mb = L(b)
    if a != 'MESH': ia, ma = L(a); src = {a: dict(cam=mk(fit[a]), img=ia, mask=ma, yaw=fit[a]['yaw'])}
    gb = grad(cv2.cvtColor(ib.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32))
    def score(p):
        tc = mk(p)
        if a == 'MESH':
            tf = raster(tc, V, F); have = tf >= 0; fg = np.zeros((H, W, 3)); fg[have] = FC[tf[have]][:, ::-1]
        else: fg, have, ok, _ = ptlib.project_sources(tc, src, V, F, N, p['yaw'], falloff=1e9)
        sel = have & (mb > 0)
        if sel.sum() < 5000: return -1
        g = grad(cv2.cvtColor(fg.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32))
        x = g[sel]; y = gb[sel]; x = x - x.mean(); y = y - y.mean()
        return float((x * y).sum() / (np.sqrt((x * x).sum() * (y * y).sum()) + 1e-9)) * min(1, sel.sum() / 60000)
    p = dict(fit[b]); best = score(p); print(b, 'start', round(best, 4), p, flush=True)
    for rnd, (dyaw, ds, dd) in enumerate([(4, 0.04, 16), (2, 0.02, 8), (1, 0.01, 4)]):
        keys = (('scale', ds), ('dx', dd), ('dy', dd)) if FIXYAW else (('yaw', dyaw), ('scale', ds), ('dx', dd), ('dy', dd), ('yaw', dyaw))
        for key, step in keys:
            improved = True
            while improved:
                improved = False
                for sgn in (1, -1):
                    q = dict(p); q[key] = q[key] + sgn * step
                    sc = score(q)
                    if sc > best + 1e-4: best, p, improved = sc, q, True; break
    fit[b] = dict(p, iou=fit[b].get('iou'), ncc=round(best, 4)); fixed.add(b)
    print(b, 'refined', round(best, 4), {k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items()}, flush=True)
    json.dump(fit, open(fd / 'fit.json', 'w'), indent=1)
