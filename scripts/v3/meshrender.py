"""Rasterise a textured GLB (painter's algorithm with back-face culling, cv2.fillConvexPoly per triangle) from a
perspective camera orbiting the vertical axis. Outputs shaded geometry, textured colour and depth.
Usage: python meshrender.py in.glb outdir --yaw 0 45 ... [--dist 2.6] [--fov 35] [--height 0.15] [--size 1344x768] [--look 0,0.25,0]
Coordinates: model is z-up from TRELLIS; converted to y-up, centred, scaled so the bounding sphere radius is 1."""
import argparse, numpy as np, trimesh, cv2
from pathlib import Path
ap = argparse.ArgumentParser(); ap.add_argument('glb'); ap.add_argument('outdir'); ap.add_argument('--yaw', type=float, nargs='+', default=[0])
ap.add_argument('--dist', type=float, default=2.6); ap.add_argument('--fov', type=float, default=35); ap.add_argument('--height', type=float, default=0.15)
ap.add_argument('--size', default='1344x768'); ap.add_argument('--look', default='0,0.25,0'); ap.add_argument('--sheet', default='')
a = ap.parse_args(); W, H = map(int, a.size.split('x')); out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
m = trimesh.load(a.glb, force='mesh')
vc = m.visual.to_color().vertex_colors[:, :3].astype(np.float32)
V = m.vertices.astype(np.float64)[:, [0, 2, 1]] * np.array([1, 1, -1]); F = m.faces
c = (V.max(0) + V.min(0)) / 2; V -= c; V /= np.linalg.norm(V, axis=1).max()
look = np.array(list(map(float, a.look.split(','))))
fc = vc[F].mean(1)  # face colour
tiles = []
for yaw in a.yaw:
    t = np.radians(yaw)
    eye = look + np.array([a.dist * np.sin(t), a.height, a.dist * np.cos(t)])
    fwd = look - eye; fwd /= np.linalg.norm(fwd); right = np.cross(fwd, [0, 1, 0]); right /= np.linalg.norm(right); up = np.cross(right, fwd)
    P = V - eye; x, y, z = P @ right, P @ up, P @ fwd
    f = (W / 2) / np.tan(np.radians(a.fov) / 2)
    u = W / 2 + f * x / z; v = H / 2 - f * y / z
    tri = np.stack([u, v], 1)[F]; tz = z[F].mean(1)
    # back-face culling in screen space (CCW after the y flip)
    e1 = tri[:, 1] - tri[:, 0]; e2 = tri[:, 2] - tri[:, 0]; cr = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
    nrm = np.cross(V[F][:, 1] - V[F][:, 0], V[F][:, 2] - V[F][:, 0]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
    vis = (np.einsum('ij,ij->i', nrm, -(V[F].mean(1) - eye)) > 0)
    order = np.argsort(-tz); order = order[tz[order] > 0.05]
    L = np.array([0.5, 0.6, 0.6]); L /= np.linalg.norm(L)
    vd = -(V[F].mean(1) - eye); vd /= np.linalg.norm(vd, axis=1, keepdims=True)
    nrm = nrm * np.sign(np.einsum('ij,ij->i', nrm, vd))[:, None]  # two-sided: flip normals to face the camera
    shade = np.clip(0.25 + 0.75 * np.clip(nrm @ L, 0, 1), 0, 1)
    geo = np.zeros((H, W, 3), np.uint8); col = np.zeros((H, W, 3), np.uint8); dep = np.zeros((H, W), np.uint16)
    zmin, zmax = tz[order].min(), tz[order].max()
    pts = np.round(tri * 4).astype(np.int32)
    for i in order:
        p = pts[i]
        g = int(shade[i] * 230); cv2.fillConvexPoly(geo, p, (g, g, g), lineType=cv2.LINE_8, shift=2)
        cc = fc[i] * (0.35 + 0.65 * shade[i]); cv2.fillConvexPoly(col, p, (int(cc[2]), int(cc[1]), int(cc[0])), shift=2)
        cv2.fillConvexPoly(dep, p, int(65535 * (1 - (tz[i] - zmin) / (zmax - zmin + 1e-9)) * 0.9 + 6000), shift=2)
    tag = f'y{int(yaw):03d}'
    cv2.imwrite(str(out / f'{tag}-geo.png'), geo); cv2.imwrite(str(out / f'{tag}-col.png'), col); cv2.imwrite(str(out / f'{tag}-depth.png'), dep)
    th = cv2.resize(geo, (W // 3, H // 3)); cv2.putText(th, f'{int(yaw)}', (8, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2); tiles.append(th)
    print(tag, 'faces drawn', len(order), flush=True)
if a.sheet:
    rows = [np.hstack(tiles[i:i + 4] + [np.zeros_like(tiles[0])] * (4 - len(tiles[i:i + 4]))) for i in range(0, len(tiles), 4)]
    cv2.imwrite(a.sheet, np.vstack(rows))
