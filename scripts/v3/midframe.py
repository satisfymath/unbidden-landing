"""Intermediate orbit frame between keyframes A and B at fraction t, from the 3D proxy textured with the approved
keyframes (projective texturing). Background: A's plate with the astronaut filled from B's (both panned to the target
yaw), remaining gaps inpainted. Usage: python midframe.py glb fitdir A B t out.png [extra sources...]"""
import sys, json, numpy as np, cv2
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from cam import Cam, load, W, H
import ptlib
glb, fd, A, B, t, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4], float(sys.argv[5]), sys.argv[6]; extra = sys.argv[7:]
fit = json.load(open(fd / 'fit.json')); V, F, N, _ = load(glb)
pa, pb = fit[A], fit[B]; dyaw = (pb['yaw'] - pa['yaw'] + 180) % 360 - 180
yaw = pa['yaw'] + t * dyaw; lerp = lambda k: pa[k] + t * (pb[k] - pa[k])
tc = Cam(yaw, lerp('scale'), lerp('dx'), lerp('dy'))
def L(k):
    img = cv2.imread(str(fd / f'kf-{k}.png')).astype(np.float32)
    m = cv2.resize((cv2.imread(str(fd / f'mask-{k}.png'), 0) > 127).astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
    return img, m
srcs = {}
for k in [A, B] + extra:
    img, m = L(k); srcs[k] = dict(cam=Cam(fit[k]['yaw'], fit[k]['scale'], fit[k]['dx'], fit[k]['dy']), img=img, mask=cv2.erode(m, np.ones((5, 5), np.uint8)), yaw=fit[k]['yaw'], rawmask=m)
fg, have, ok, tf = ptlib.project_sources(tc, srcs, V, F, N, yaw, falloff=12.0)
def plate(k):
    s = srcs[k]; d = (yaw - s['yaw'] + 180) % 360 - 180; sh = -np.tan(np.radians(d)) * tc.f * tc.s
    M = np.float32([[1, 0, sh], [0, 1, 0]])
    return cv2.warpAffine(s['img'], M, (W, H), borderMode=cv2.BORDER_REFLECT), cv2.warpAffine(cv2.dilate(s['rawmask'], np.ones((25, 25), np.uint8)), M, (W, H), borderValue=1)
(pa_img, ma), (pb_img, mb) = plate(A), plate(B)
first, second = (pa_img, ma), (pb_img, mb)
if t > 0.5: first, second = second, first
bg = first[0].copy(); hole = first[1] > 0
fill = hole & (second[1] == 0); bg[fill] = second[0][fill]
rest = (hole & ~fill).astype(np.uint8) * 255
bg = cv2.inpaint(bg.clip(0, 255).astype(np.uint8), rest, 9, cv2.INPAINT_TELEA).astype(np.float32)
sil = cv2.GaussianBlur(ok.astype(np.float32), (5, 5), 0)[..., None]
holes = (ok & ~have)
img = bg * (1 - sil) + np.where(have[..., None], fg, bg) * sil
img = cv2.inpaint(img.clip(0, 255).astype(np.uint8), holes.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA)
cv2.imwrite(out, img)
json.dump(dict(A=A, B=B, t=t, yaw=round(yaw, 2), scale=round(lerp('scale'), 4), dx=round(lerp('dx'), 1), dy=round(lerp('dy'), 1), holes=round(float(holes.sum() / max(ok.sum(), 1)), 3)), open(out.replace('.png', '.json'), 'w'))
print(out, 'yaw', round(yaw, 1), 'holes', round(float(holes.sum() / max(ok.sum(), 1)), 3))
