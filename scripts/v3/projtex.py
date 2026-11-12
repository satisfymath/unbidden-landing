"""Projective texturing of the 3D proxy from the approved keyframes, rendered at any camera on the orbit.
Each target pixel -> 3D surface point -> projected into every source keyframe; a source contributes if the point is
visible there (its own surface point at that pixel is within EPS) and inside its astronaut mask. Contributions are
weighted by facing (n . view) and angular proximity. Background: the nearest source frame, panned by the yaw change.
Usage: python projtex.py glb fit.json out.png yaw scale dx dy src1,src2,... [--holes holes.png]"""
import sys, json, numpy as np, cv2
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from cam import Cam, load, raster, points, W, H
glb, fitp, out = sys.argv[1], sys.argv[2], sys.argv[3]; yaw, s, dx, dy = map(float, sys.argv[4:8]); srcs = sys.argv[8].split(',')
fd = Path(fitp).parent; fit = json.load(open(fitp)); EPS = 0.02
V, F, N, vc = load(glb)
tc = Cam(yaw, s, dx, dy); tf = raster(tc, V, F); TX = points(tc, V, F, N, tf); ok = tf >= 0
acc = np.zeros((H, W, 3)); wsum = np.zeros((H, W))
def ang(a, b): d = (a - b + 180) % 360 - 180; return abs(d)
for k in srcs:
    p = fit[k]; sc = Cam(p['yaw'], p['scale'], p['dx'], p['dy'])
    img = cv2.imread(str(fd / f'kf-{k}.png')).astype(np.float32)
    msk = cv2.resize((cv2.imread(str(fd / f'mask-{k}.png'), 0) > 127).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
    msk = cv2.erode(msk, np.ones((5, 5), np.uint8))
    sf = raster(sc, V, F); SX = points(sc, V, F, N, sf)
    X = TX[ok]; uv, z = sc.project(X)
    ui = np.clip(np.round(uv[:, 0]).astype(int), 0, W - 1); vi = np.clip(np.round(uv[:, 1]).astype(int), 0, H - 1)
    inb = (uv[:, 0] >= 0) & (uv[:, 0] < W) & (uv[:, 1] >= 0) & (uv[:, 1] < H)
    vis = inb & (np.linalg.norm(SX[vi, ui] - X, axis=1) < EPS) & (msk[vi, ui] > 0)
    fx = np.clip(uv[:, 0] - 0.5, 0, W - 1.001); fy = np.clip(uv[:, 1] - 0.5, 0, H - 1.001); x0 = fx.astype(int); y0 = fy.astype(int); ax = (fx - x0)[:, None]; ay = (fy - y0)[:, None]
    col = (img[y0, x0] * (1 - ax) + img[y0, x0 + 1] * ax) * (1 - ay) + (img[y0 + 1, x0] * (1 - ax) + img[y0 + 1, x0 + 1] * ax) * ay
    n = N[tf[ok]]; vd = sc.eye - X; vd /= np.linalg.norm(vd, axis=1, keepdims=True)
    facing = np.abs((n * vd).sum(1))
    w = vis * facing ** 2 / (1 + ang(p['yaw'], yaw) / 10.0) ** 2
    a = np.zeros((H, W, 3)); ww = np.zeros((H, W)); a[ok] = col * w[:, None]; ww[ok] = w
    acc += a; wsum += ww
    print(k, 'visible px', int(vis.sum()), flush=True)
fg = acc / np.maximum(wsum, 1e-6)[..., None]; have = wsum > 1e-4
# background: nearest source by yaw, panned horizontally by the yaw change (distant backdrop)
near = min(srcs, key=lambda k: ang(fit[k]['yaw'], yaw)); p = fit[near]
bg = cv2.imread(str(fd / f'kf-{near}.png')).astype(np.float32); d = ((yaw - p['yaw'] + 180) % 360 - 180)
shift = -np.tan(np.radians(d)) * tc.f * s
bg = cv2.warpAffine(bg, np.float32([[1, 0, shift], [0, 1, 0]]), (W, H), borderMode=cv2.BORDER_REFLECT)
holes = (ok & ~have).astype(np.uint8)
sil = cv2.GaussianBlur(ok.astype(np.float32), (5, 5), 0)[..., None]
img = bg * (1 - sil) + np.where(have[..., None], fg, bg) * sil
img = cv2.inpaint(img.clip(0, 255).astype(np.uint8), holes * 255, 5, cv2.INPAINT_TELEA)
cv2.imwrite(out, img); cv2.imwrite(out.replace('.png', '-holes.png'), holes * 255)
print('holes', round(holes.sum() / max(ok.sum(), 1), 3))
