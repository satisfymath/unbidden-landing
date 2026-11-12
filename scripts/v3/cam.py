"""Shared camera + rasteriser for the 3D proxy. Camera = orbit (yaw about vertical axis, dist, height, fov, look-at)
followed by a 2D placement (scale s, shift dx, dy) into the 1344x768 frame."""
import numpy as np, cv2, trimesh
W, H = 1344, 768
def load(glb):
    m = trimesh.load(glb, force='mesh')
    V = m.vertices.astype(np.float64)[:, [0, 2, 1]] * np.array([1, 1, -1]); F = m.faces.astype(np.int64)
    c = (V.max(0) + V.min(0)) / 2; V -= c; V /= np.linalg.norm(V, axis=1).max()
    vc = m.visual.to_color().vertex_colors[:, :3].astype(np.float32)
    N = np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    return V, F, N, vc
class Cam:
    def __init__(s, yaw, scale=1.0, dx=0.0, dy=0.0, dist=3.6, height=0.15, fov=35, look=(0, 0.25, 0)):
        t = np.radians(yaw); s.look = np.array(look, float)
        s.eye = s.look + np.array([dist * np.sin(t), height, dist * np.cos(t)])
        fwd = s.look - s.eye; s.fwd = fwd / np.linalg.norm(fwd)
        r = np.cross(s.fwd, [0, 1, 0]); s.right = r / np.linalg.norm(r); s.up = np.cross(s.right, s.fwd)
        s.f = (W / 2) / np.tan(np.radians(fov) / 2); s.s, s.dx, s.dy = scale, dx, dy
    def project(s, X):
        P = X - s.eye; x, y, z = P @ s.right, P @ s.up, P @ s.fwd
        u = W / 2 + s.f * x / z; v = H / 2 - s.f * y / z
        return np.stack([s.s * u + s.dx, s.s * v + s.dy], -1), z
    def rays(s):
        px, py = np.meshgrid(np.arange(W) + 0.5, np.arange(H) + 0.5)
        u = (px - s.dx) / s.s; v = (py - s.dy) / s.s
        d = s.fwd[None, None] + ((u - W / 2) / s.f)[..., None] * s.right + (-(v - H / 2) / s.f)[..., None] * s.up
        return d / np.linalg.norm(d, axis=-1, keepdims=True)
def raster(cam, V, F):
    """Face-id buffer (int32, -1 = empty) and per-pixel camera distance via ray/plane intersection."""
    uv, z = cam.project(V); tri = uv[F]; tz = z[F].mean(1)
    order = np.argsort(-tz); order = order[tz[order] > 0.05]
    buf = np.zeros((H, W, 3), np.uint8); pts = np.round(tri * 4).astype(np.int32)
    for i in order:
        k = int(i) + 1; cv2.fillConvexPoly(buf, pts[i], (k & 255, (k >> 8) & 255, (k >> 16) & 255), shift=2)
    fid = buf[..., 0].astype(np.int64) + (buf[..., 1].astype(np.int64) << 8) + (buf[..., 2].astype(np.int64) << 16) - 1
    return fid
def points(cam, V, F, N, fid):
    """3D surface point per pixel (NaN where empty)."""
    d = cam.rays(); X = np.full((H, W, 3), np.nan)
    ok = fid >= 0; f = fid[ok]; n = N[f]; v0 = V[F[f, 0]]; dd = d[ok]
    den = (n * dd).sum(1); t = (n * (v0 - cam.eye)).sum(1) / np.where(np.abs(den) < 1e-9, 1e-9, den)
    X[ok] = cam.eye + dd * t[:, None]; return X
