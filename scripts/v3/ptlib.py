"""Projective texturing library (see projtex.py). Sources: dict k -> dict(cam=Cam, img=float32 BGR, mask=uint8)."""
import numpy as np, cv2
from cam import Cam, raster, points, W, H
EPS = 0.02
_cache = {}
def src_geom(key, cam, V, F, N):
    if key not in _cache: f = raster(cam, V, F); _cache[key] = (f, points(cam, V, F, N, f))
    return _cache[key]
def sample(img, uv):
    fx = np.clip(uv[:, 0] - 0.5, 0, W - 1.001); fy = np.clip(uv[:, 1] - 0.5, 0, H - 1.001); x0 = fx.astype(int); y0 = fy.astype(int)
    ax = (fx - x0)[:, None]; ay = (fy - y0)[:, None]
    if img.ndim == 2: img = img[..., None]
    return (img[y0, x0] * (1 - ax) + img[y0, x0 + 1] * ax) * (1 - ay) + (img[y0 + 1, x0] * (1 - ax) + img[y0 + 1, x0 + 1] * ax) * ay
def angd(a, b): return abs((a - b + 180) % 360 - 180)
def project_sources(tc, srcs, V, F, N, tyaw, falloff=10.0, tgeom=None):
    tf, TX = tgeom if tgeom is not None else (lambda f: (f, points(tc, V, F, N, f)))(raster(tc, V, F))
    ok = tf >= 0; X = TX[ok]; n = N[tf[ok]]
    acc = np.zeros((ok.sum(), 3)); ws = np.zeros(ok.sum())
    for k, s in srcs.items():
        sc = s['cam']; sf, SX = src_geom((k, sc.s, sc.dx, sc.dy, round(float(np.degrees(np.arctan2(sc.eye[0] - sc.look[0], sc.eye[2] - sc.look[2]))), 3)), sc, V, F, N)
        uv, z = sc.project(X)
        ui = np.clip(np.round(uv[:, 0]).astype(int), 0, W - 1); vi = np.clip(np.round(uv[:, 1]).astype(int), 0, H - 1)
        inb = (uv[:, 0] >= 0) & (uv[:, 0] < W - 1) & (uv[:, 1] >= 0) & (uv[:, 1] < H - 1)
        vis = inb & (np.linalg.norm(SX[vi, ui] - X, axis=1) < EPS) & (s['mask'][vi, ui] > 0)
        col = sample(s['img'], uv)
        vd = sc.eye - X; vd /= np.linalg.norm(vd, axis=1, keepdims=True); facing = np.abs((n * vd).sum(1))
        w = vis * facing ** 2 / (1 + angd(s['yaw'], tyaw) / falloff) ** 4
        acc += col * w[:, None]; ws += w
    fg = np.zeros((H, W, 3)); have = np.zeros((H, W), bool); wmap = np.zeros((H, W))
    fg[ok] = acc / np.maximum(ws, 1e-9)[:, None]; have[ok] = ws > 1e-6; wmap[ok] = ws
    return fg, have, ok, tf
