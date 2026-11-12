"""Quick orbit preview of a textured GLB without Blender: dense point splat (vertices + face samples) with a z-buffer,
texture colour and Lambert shading. Usage: python meshview.py in.glb out.jpg [yaw angles...]"""
import sys, numpy as np, trimesh, cv2
glb, out = sys.argv[1], sys.argv[2]; yaws = [float(a) for a in sys.argv[3:]] or [0, 45, 90, 135, 180, 225, 270, 315]
m = trimesh.load(glb, force='mesh')
col = m.visual.to_color().vertex_colors[:, :3].astype(np.float32) if hasattr(m.visual, 'to_color') else np.full((len(m.vertices), 3), 200.)
F = m.faces; V = m.vertices.astype(np.float32); N = m.vertex_normals.astype(np.float32)
# dense samples: 6 random barycentric points per face
r = np.random.default_rng(0); k = 6
b = r.dirichlet([1, 1, 1], size=(len(F), k)).astype(np.float32)
P = np.concatenate([V, (b[..., None] * V[F][:, None]).sum(2).reshape(-1, 3)])
C = np.concatenate([col, (b[..., None] * col[F][:, None]).sum(2).reshape(-1, 3)])
Nn = np.concatenate([N, (b[..., None] * N[F][:, None]).sum(2).reshape(-1, 3)])
P = P[:, [0, 2, 1]] * np.array([1, -1, 1], np.float32); Nn = Nn[:, [0, 2, 1]] * np.array([1, -1, 1], np.float32)
c = (P.max(0) + P.min(0)) / 2; P = P - c; s = np.abs(P).max(); P /= s
S = 640; tiles = []
for yaw in yaws:
    a = np.radians(yaw); R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]], np.float32)
    q = P @ R.T; n = Nn @ R.T
    x = ((q[:, 0] * 0.9 + 1) * S / 2).astype(int); y = ((q[:, 1] * 0.9 + 1) * S / 2).astype(int); z = q[:, 2]
    ok = (x >= 0) & (x < S) & (y >= 0) & (y < S)
    o = np.argsort(-z[ok])
    xi, yi, ci = x[ok][o], y[ok][o], C[ok][o]
    li = np.clip(0.35 + 0.65 * np.clip((n[ok][o] @ np.array([0.4, 0.5, 0.77], np.float32)), 0, 1), 0, 1)
    img = np.zeros((S, S, 3), np.float32); img[yi, xi] = ci * li[:, None]
    img = cv2.morphologyEx(img, cv2.MORPH_CLOSE, np.ones((3, 3)))
    im = cv2.cvtColor(img.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
    cv2.putText(im, f'{int(yaw)} deg', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2); tiles.append(im)
rows = [np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]
if len(rows) > 1 and rows[-1].shape != rows[0].shape: rows[-1] = np.hstack([rows[-1], np.zeros((S, rows[0].shape[1] - rows[-1].shape[1], 3), np.uint8)])
cv2.imwrite(out, np.vstack(rows)); print('ok', len(P), 'points')
